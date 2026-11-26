package com.example.zantifraud.feature.model;

public final class TransferFeatureKeys {
    public static final String TRANSFER_OUT_COUNT_24H = "transfer-out-count-24h";
    public static final String TRANSFER_OUT_AMOUNT_24H = "transfer-out-amount-24h";
    public static final String TRANSFER_OUT_COUNT_7D = "transfer-out-count-7d";
    public static final String TRANSFER_OUT_AMOUNT_7D = "transfer-out-amount-7d";
    // These distinct-account counts include the current transfer's relationship.
    public static final String TRANSFER_OUT_TARGET_COUNT_24H = "transfer-out-target-count-24h";
    public static final String TRANSFER_IN_SOURCE_COUNT_24H = "transfer-in-source-count-24h";

    private TransferFeatureKeys() {
    }
}
