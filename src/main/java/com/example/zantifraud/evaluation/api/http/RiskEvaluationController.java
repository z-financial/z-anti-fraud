package com.example.zantifraud.evaluation.api.http;

import com.example.zantifraud.evaluation.api.http.request.RiskEvaluationRequest;
import com.example.zantifraud.evaluation.api.http.response.RiskEvaluationResponse;
import com.example.zantifraud.evaluation.model.RecommendedAction;
import com.example.zantifraud.evaluation.model.RiskEvaluationStatus;
import com.example.zantifraud.evaluation.service.RiskEvaluationCoordinator;
import io.micrometer.core.instrument.Counter;
import io.micrometer.core.instrument.MeterRegistry;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.EnumMap;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/risk-evaluations")
public class RiskEvaluationController {
    private static final String RESULT_METRIC = "risk.evaluation.results";
    private final RiskEvaluationCoordinator coordinator;
    private final Map<RecommendedAction, Counter> recommendationCounters;
    private final Counter unavailableCounter;

    public RiskEvaluationController(RiskEvaluationCoordinator coordinator, MeterRegistry registry) {
        this.coordinator = coordinator;
        this.recommendationCounters = new EnumMap<>(RecommendedAction.class);
        for (RecommendedAction action : RecommendedAction.values()) {
            recommendationCounters.put(action, registry.counter(RESULT_METRIC, "result", action.name()));
        }
        this.unavailableCounter = registry.counter(RESULT_METRIC, "result", RiskEvaluationStatus.UNAVAILABLE.name());
    }

    @PostMapping(consumes = MediaType.APPLICATION_JSON_VALUE, produces = MediaType.APPLICATION_JSON_VALUE)
    public ResponseEntity<RiskEvaluationResponse> evaluate(@RequestBody RiskEvaluationRequest request) {
        RiskEvaluationResponse response = coordinator.evaluate(request);
        if (response.status() == RiskEvaluationStatus.UNAVAILABLE) {
            unavailableCounter.increment();
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(response);
        }
        recommendationCounters.get(response.recommendedAction()).increment();
        return ResponseEntity.ok(response);
    }
}
