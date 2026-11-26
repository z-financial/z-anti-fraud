package com.example.zantifraud.feature.persistence.clickhouse;

import com.example.zantifraud.feature.persistence.clickhouse.config.ClickHouseProperties;
import com.example.zantifraud.feature.persistence.clickhouse.model.TransferHistoryTotals;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.stereotype.Repository;

import javax.sql.DataSource;
import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;

@Repository
public class AccountAssetMovementRepository {
    // FINAL deduplicates retries before aggregating. Both current legs are excluded for self-transfers.
    static final String TRANSFER_HISTORY_SQL = """
            WITH fromUnixTimestamp64Milli(?, 'UTC') AS window_end,
                 window_end - INTERVAL 24 HOUR AS day_start,
                 event_time >= day_start AS in_day,
                 event_type = 'money_movement.transfer.out' AS outgoing,
                 event_type = 'money_movement.transfer.in' AS incoming
            SELECT uniqExactIf(operation_id, outgoing AND in_day) AS count_24h,
                   sumIf(toInt128(amount), outgoing AND in_day) AS amount_24h,
                   uniqExactIf(operation_id, outgoing) AS count_7d,
                   sumIf(toInt128(amount), outgoing) AS amount_7d,
                   uniqExactIf(counterparty_account_id, outgoing AND in_day) AS target_count_24h,
                   uniqExactIf(counterparty_account_id, incoming AND in_day) AS source_count_24h,
                   countIf(outgoing AND in_day AND counterparty_account_id = ?) > 0 AS current_target_seen,
                   countIf(incoming AND in_day AND counterparty_account_id = account_id) > 0 AS self_source_seen
            FROM account_asset_movements FINAL
            WHERE account_id = ?
              AND event_type IN ('money_movement.transfer.out', 'money_movement.transfer.in')
              AND event_time >= window_end - INTERVAL 7 DAY
              AND event_time < window_end
              AND source_event_id != ?
            """;

    private final DataSource dataSource;
    private final int queryTimeoutSeconds;

    public AccountAssetMovementRepository(@Qualifier("clickHouseDataSource") DataSource dataSource,
                                          ClickHouseProperties settings) {
        this.dataSource = dataSource;
        this.queryTimeoutSeconds = settings.queryTimeoutSeconds();
    }

    public TransferHistoryTotals queryTransferHistory(String accountId, String targetAccountId, Instant end,
                                                      String excludedSourceEventId)
            throws SQLException {
        try (Connection connection = dataSource.getConnection();
             PreparedStatement statement = connection.prepareStatement(TRANSFER_HISTORY_SQL)) {
            statement.setQueryTimeout(queryTimeoutSeconds);
            statement.setLong(1, end.toEpochMilli());
            statement.setString(2, targetAccountId);
            statement.setString(3, accountId);
            statement.setString(4, excludedSourceEventId);
            try (ResultSet result = statement.executeQuery()) {
                if (!result.next()) {
                    throw new SQLException("Transfer history query returned no aggregate row");
                }
                try {
                    return new TransferHistoryTotals(
                            exactLong(result, "count_24h"), exactLong(result, "amount_24h"),
                            exactLong(result, "count_7d"), exactLong(result, "amount_7d"),
                            exactLong(result, "target_count_24h"), exactLong(result, "source_count_24h"),
                            result.getBoolean("current_target_seen"), result.getBoolean("self_source_seen"));
                } catch (ArithmeticException | IllegalArgumentException exception) {
                    throw new SQLException("Transfer history cannot be represented exactly", exception);
                }
            }
        }
    }

    private static long exactLong(ResultSet result, String column) throws SQLException {
        BigDecimal value = result.getBigDecimal(column);
        if (value == null) {
            throw new SQLException("Transfer history query returned a null aggregate");
        }
        return value.longValueExact();
    }
}
