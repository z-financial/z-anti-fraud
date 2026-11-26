package com.example.zantifraud.feature.service;

import com.example.zantifraud.event.model.FeatureEvent;
import com.example.zantifraud.event.model.InternalEventType;
import com.example.zantifraud.event.model.TransferLeg;
import com.example.zantifraud.feature.model.FeatureSnapshot;
import com.example.zantifraud.feature.persistence.clickhouse.AccountAssetMovementRepository;
import com.example.zantifraud.feature.persistence.clickhouse.model.TransferHistoryTotals;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.sql.SQLException;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

import static com.example.zantifraud.feature.model.TransferFeatureKeys.TRANSFER_OUT_AMOUNT_24H;
import static com.example.zantifraud.feature.model.TransferFeatureKeys.TRANSFER_OUT_COUNT_24H;
import static com.example.zantifraud.feature.model.TransferFeatureKeys.TRANSFER_OUT_COUNT_7D;
import static com.example.zantifraud.feature.model.TransferFeatureKeys.TRANSFER_OUT_AMOUNT_7D;
import static com.example.zantifraud.feature.model.TransferFeatureKeys.TRANSFER_OUT_TARGET_COUNT_24H;
import static com.example.zantifraud.feature.model.TransferFeatureKeys.TRANSFER_IN_SOURCE_COUNT_24H;

@Service
public class ClickHouseFeatureService implements FeatureService {
    private static final Set<String> TRANSFER_FEATURES = Set.of(
            TRANSFER_OUT_COUNT_24H, TRANSFER_OUT_AMOUNT_24H, TRANSFER_OUT_COUNT_7D,
            TRANSFER_OUT_AMOUNT_7D, TRANSFER_OUT_TARGET_COUNT_24H, TRANSFER_IN_SOURCE_COUNT_24H);
    private static final Logger log = LoggerFactory.getLogger(ClickHouseFeatureService.class);

    private final AccountAssetMovementRepository movements;

    public ClickHouseFeatureService(AccountAssetMovementRepository movements) {
        this.movements = movements;
    }

    /** Persistence remains a placeholder until the ingestion path is implemented. */
    @Override
    public void persistEvents(List<FeatureEvent> events) {
        Objects.requireNonNull(events, "events are required");
        events.forEach(event -> Objects.requireNonNull(event, "event is required"));
    }

    /** All features describe the sender, including its historical incoming counterparties. */
    @Override
    public FeatureSnapshot queryFeatures(List<FeatureEvent> events) {
        Objects.requireNonNull(events, "events are required");
        FeatureEvent outgoing = null;
        for (FeatureEvent event : events) {
            Objects.requireNonNull(event, "event is required");
            if (event.eventType() == InternalEventType.TRANSFER_OUT) {
                if (outgoing != null) {
                    throw new IllegalArgumentException("V1 supports only one outgoing leg per feature snapshot");
                }
                outgoing = event;
            }
        }
        if (outgoing == null) {
            return new FeatureSnapshot(Map.of(), Set.of());
        }
        if (!(outgoing.data() instanceof TransferLeg transfer)) {
            throw new IllegalArgumentException("A submitted transfer payload is required");
        }
        Instant end = outgoing.eventTime().value().toInstant().truncatedTo(ChronoUnit.MILLIS);
        try {
            TransferHistoryTotals totals = movements.queryTransferHistory(
                    transfer.accountId(), transfer.counterpartyAccountId(), end, outgoing.sourceEventId());
            // Include the current recipient once in the sender's 24-hour distinct outgoing targets.
            long targets = totals.targetCount24h() + (totals.currentTargetSeen() ? 0 : 1);
            // Incoming sources belong to the sender account. Only a self-transfer can add a new source here.
            boolean newSelfSource = transfer.accountId().equals(transfer.counterpartyAccountId())
                    && !totals.selfSourceSeen();
            long sources = totals.sourceCount24h() + (newSelfSource ? 1 : 0);
            return new FeatureSnapshot(Map.of(
                    TRANSFER_OUT_COUNT_24H, totals.count24h(),
                    TRANSFER_OUT_AMOUNT_24H, totals.amount24h(),
                    TRANSFER_OUT_COUNT_7D, totals.count7d(),
                    TRANSFER_OUT_AMOUNT_7D, totals.amount7d(),
                    TRANSFER_OUT_TARGET_COUNT_24H, targets,
                    TRANSFER_IN_SOURCE_COUNT_24H, sources), Set.of());
        } catch (SQLException exception) {
            // No account IDs, credentials, SQL parameters, or driver messages in logs.
            log.warn("ClickHouse transfer history unavailable (SQL state: {})", exception.getSQLState());
            return new FeatureSnapshot(Map.of(), TRANSFER_FEATURES);
        }
    }
}
