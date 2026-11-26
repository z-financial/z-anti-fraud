package com.example.zantifraud.evaluation.rule;

import com.example.zantifraud.event.model.EventModel;
import com.example.zantifraud.event.model.EventType;
import com.example.zantifraud.event.model.Transfer;
import com.example.zantifraud.feature.model.FeatureSnapshot;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Objects;

import static com.example.zantifraud.feature.model.TransferFeatureKeys.*;

/** Evaluates every configured transfer rule independently using strict greater-than limits. */
@Component
public class RuleEngine {
    public static final String RULE_SET_VERSION = "rules-v3";

    private final long amount24hLimit;
    private final long count24hLimit;
    private final long singleAmountLimit;
    private final long amount7dLimit;
    private final long count7dLimit;
    private final long targetCount24hLimit;
    private final long sourceCount24hLimit;

    public RuleEngine(
            @Value("${risk.rules.transfer-out-amount-24h-limit}") Long amount24hLimit,
            @Value("${risk.rules.transfer-out-count-24h-limit}") Long count24hLimit,
            @Value("${risk.rules.transfer-single-amount-limit}") Long singleAmountLimit,
            @Value("${risk.rules.transfer-out-amount-7d-limit}") Long amount7dLimit,
            @Value("${risk.rules.transfer-out-count-7d-limit}") Long count7dLimit,
            @Value("${risk.rules.transfer-out-target-count-24h-limit}") Long targetCount24hLimit,
            @Value("${risk.rules.transfer-in-source-count-24h-limit}") Long sourceCount24hLimit) {
        this.amount24hLimit = positiveLimit(amount24hLimit, "24-hour outgoing amount");
        this.count24hLimit = positiveLimit(count24hLimit, "24-hour outgoing count");
        this.singleAmountLimit = positiveLimit(singleAmountLimit, "single-transfer amount");
        this.amount7dLimit = positiveLimit(amount7dLimit, "7-day outgoing amount");
        this.count7dLimit = positiveLimit(count7dLimit, "7-day outgoing count");
        this.targetCount24hLimit = positiveLimit(targetCount24hLimit, "24-hour outgoing target count");
        this.sourceCount24hLimit = positiveLimit(sourceCount24hLimit, "24-hour incoming source count");
    }

    public RuleEvaluation evaluate(EventModel event, FeatureSnapshot features) {
        Objects.requireNonNull(event, "event is required");
        Objects.requireNonNull(features, "features are required");
        if (event.eventType() != EventType.TRANSFER) {
            return new RuleEvaluation(List.of());
        }
        if (!(event.data() instanceof Transfer transfer)) {
            throw new IllegalArgumentException("A transfer payload is required");
        }
        return new RuleEvaluation(List.of(
                rollingRule(features, TRANSFER_OUT_AMOUNT_24H, amount24hLimit, transfer.amount(),
                        "TRANSFER_OUT_AMOUNT_24H_LIMIT_EXCEEDED", "TRANSFER_OUT_HISTORY_UNAVAILABLE"),
                rollingRule(features, TRANSFER_OUT_COUNT_24H, count24hLimit, 1,
                        "TRANSFER_OUT_COUNT_24H_LIMIT_EXCEEDED", "TRANSFER_OUT_COUNT_HISTORY_UNAVAILABLE"),
                outcome("transfer-single-amount-limit", transfer.amount() > singleAmountLimit,
                        "TRANSFER_SINGLE_AMOUNT_LIMIT_EXCEEDED"),
                rollingRule(features, TRANSFER_OUT_AMOUNT_7D, amount7dLimit, transfer.amount(),
                        "TRANSFER_OUT_AMOUNT_7D_LIMIT_EXCEEDED", "TRANSFER_OUT_AMOUNT_7D_HISTORY_UNAVAILABLE"),
                rollingRule(features, TRANSFER_OUT_COUNT_7D, count7dLimit, 1,
                        "TRANSFER_OUT_COUNT_7D_LIMIT_EXCEEDED", "TRANSFER_OUT_COUNT_7D_HISTORY_UNAVAILABLE"),
                rollingRule(features, TRANSFER_OUT_TARGET_COUNT_24H, targetCount24hLimit, 0,
                        "TRANSFER_OUT_TARGET_COUNT_24H_LIMIT_EXCEEDED", "TRANSFER_OUT_TARGET_HISTORY_UNAVAILABLE"),
                rollingRule(features, TRANSFER_IN_SOURCE_COUNT_24H, sourceCount24hLimit, 0,
                        "TRANSFER_IN_SOURCE_COUNT_24H_LIMIT_EXCEEDED", "TRANSFER_IN_SOURCE_HISTORY_UNAVAILABLE")));
    }

    private RuleOutcome rollingRule(FeatureSnapshot features, String key, long limit, long increment,
                                    String violationCode, String unavailableCode) {
        String ruleId = key + "-limit";
        Object value = features.values().get(key);
        if (!(value instanceof Long history) || history < 0 || features.unavailableFeatures().contains(key)) {
            return new RuleOutcome(ruleId, RuleOutcomeStatus.UNAVAILABLE, unavailableCode);
        }
        // Subtraction avoids overflowing when history or the current amount approaches Long.MAX_VALUE.
        return outcome(ruleId, history > limit - increment, violationCode);
    }

    private RuleOutcome outcome(String ruleId, boolean matched, String code) {
        if (matched) {
            return new RuleOutcome(ruleId, RuleOutcomeStatus.MATCHED, code);
        }
        return new RuleOutcome(ruleId, RuleOutcomeStatus.NOT_MATCHED, null);
    }

    private static long positiveLimit(Long limit, String name) {
        Objects.requireNonNull(limit, name + " limit is required");
        if (limit <= 0) {
            throw new IllegalArgumentException("The " + name + " limit must be positive");
        }
        return limit;
    }
}
