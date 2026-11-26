package com.example.zantifraud.feature.persistence.clickhouse.model;

/** Sender-account history before the current event, with exact counterparty membership. */
public record TransferHistoryTotals(
        long count24h, long amount24h, long count7d, long amount7d,
        long targetCount24h, long sourceCount24h,
        boolean currentTargetSeen, boolean selfSourceSeen
) {
    public TransferHistoryTotals {
        if (count24h < 0 || amount24h < 0 || count7d < 0 || amount7d < 0
                || targetCount24h < 0 || sourceCount24h < 0) {
            throw new IllegalArgumentException("Transfer history totals must be nonnegative");
        }
    }
}
