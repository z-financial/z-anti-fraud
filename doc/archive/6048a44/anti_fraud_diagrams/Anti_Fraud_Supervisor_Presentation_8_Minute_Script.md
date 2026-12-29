# Supervisor presentation · Eight-minute speaking script

For Slides 1–9 of [the review presentation](Anti_Fraud_Supervisor_Presentation_Review.md). Appendix slides are excluded.

About 800 spoken words. At roughly 110 words per minute, this leaves time for pointing, pauses and slide changes within eight minutes. Bracketed directions are not spoken. Slide 3 has 75 seconds for discussing the research sub-questions. Rehearse once with a timer; the slide boundaries are checkpoints.

## Slide 1 · Research question · 0:00–0:45

[Point briefly to the money mule illustration.]

Today I will explain the architecture research, the first prototype, and its results.

Anti-fraud involves identifying suspicious activity and reducing fraud losses. Examples include account takeover and money laundering.

In this illustration, one account receives money from many different senders and then tries to transfer it onward. This could indicate money mule activity, although it requires investigation.

My research asks how a dedicated anti-fraud architecture can support effective detection while remaining efficient. The next slide clarifies the research contribution.

## Slide 2 · Research scope and approach · 0:45–1:40

[Point left for the architecture, then right for the experimental approach.]

The contribution is a configurable architecture for building anti-fraud services.

Organisations provide their rules, models, scoring policies and review outcomes. The architecture connects these components, coordinates evaluation, and supports future updates.

Rules and models vary between companies and over time. My objective is to make them easier to integrate and change, while keeping evaluation efficient.

On the right is the research method. I will build and test working prototypes of successive architecture versions, then use the results to evaluate and refine the architecture.

The example rules and models help test architectural decisions. The evidence will include configuration effort, integration effort, latency, throughput and support for continuous evolution.

## Slide 3 · Research sub-questions and evaluation · 1:40–2:55

[Follow each row from question to experiment to evidence.]

This slide connects each research sub-question to an architectural experiment.

For evaluation latency, I compare architectural designs using the same policies and workload. I measure end-to-end p50, p95 and p99 latency, and time spent in each component. I also check that decisions remain consistent.

RQ2 asks: we have a new rule or model; how easily can we introduce it? I measure code and configuration effort, time to activation, and disruption to the running service.

RQ3 asks how the architecture can use reviewed case outcomes to help rules and models evolve. For example, a transaction allowed earlier may later be confirmed as fraud. I link that outcome to the original evaluation and rule or model version, then use it to test a proposed change. I measure linkage, feedback delay and detection quality on separate test data.

For multiple strategies, I test how rules, models and potential GNNs with graph storage work together. I measure latency, failure handling, output consistency and detection quality.

These components help evaluate architectural decisions.

## Slide 4 · Overall architecture · 2:55–3:45

[Trace the three flows: evaluate, process events, learn.]

The target architecture has three connected flows.

The first is synchronous evaluation. A business service submits an event and receives a risk recommendation. The business service makes the final execution decision.

The second is background event processing. Incoming activity updates the historical information used by later evaluations.

The third is feedback. Reviewed cases provide outcomes that can help assess detection behaviour and guide changes to rules or models.

This is the target design. Demo one currently implements the synchronous path.

## Slide 5 · Demo timeline and status · 3:45–4:20

[Summarise the stages; do not read every date.]

The project develops through three demos.

Demo one establishes the working baseline, which I will show today.

Demo two starts with configurable routing, features and rules. Its later stage adds asynchronous ingestion and a baseline machine-learning model.

Demo three investigates review feedback and combined detection, with final evaluation planned for April. Graph analysis is optional.

Later versions will be compared with this baseline.

## Slide 6 · Where Demo 1 fits · 4:20–4:45

[Point to the highlighted synchronous path.]

Demo one focuses on this highlighted evaluation path.

It takes a current transfer, retrieves relevant account history, applies risk rules, and returns a recommendation.

This gives us a working baseline for later configuration, model integration and feedback experiments.

## Slide 7 · Demo 1 architecture · 4:45–5:35

[Follow the diagram from the API to the recommendation.]

The API receives a transfer. The adapter prepares the event, and the coordinator runs the evaluation steps.

The Feature Service queries ClickHouse and calculates the historical measurements needed by the rules.

The Rule Engine checks the transfer and those features, then reports which rules matched.

The Decision Engine turns those findings into an allow or block recommendation. When it cannot provide a recommendation, it reports unavailable.

Scripts currently seed history for reproducible evaluation.

## Slide 8 · Money mule example · 5:35–6:50

[Point to the history, then follow the four evaluation stages.]

This example shows how the components work together.

During the previous twenty-four hours, Account A received money from twenty-one different sender accounts. That activity is already recorded in ClickHouse.

Account A now requests an outgoing transfer to Account B. We evaluate this new outgoing transfer using A's history.

The Feature Service counts distinct incoming senders and returns twenty-one. Repeated payments from the same sender count as one source account.

The example rule allows at most twenty incoming source accounts. Twenty-one exceeds that limit, so the Rule Engine reports a match.

The Decision Engine recommends block, and the API returns the recommendation with the matched-rule reason.

This illustrates a warning sign and the evaluation pipeline. The business service still decides whether to execute the transfer.

## Slide 9 · Test results · 6:50–8:00

[Point to the totals, then the three numbered examples.]

These are saved results from ten thousand measured requests against one million historical movement rows, running locally at concurrency one.

All ten thousand evaluations returned HTTP two hundred. There were seven thousand, two hundred and eleven allow recommendations and two thousand, seven hundred and eighty-nine block recommendations, with no failed requests or timeouts.

The three rows are actual CSV examples. The first has no rule alerts. The second exceeds the single-transfer amount limit. The third has a small current amount, but triggers historical limits.

These are policy outcomes on synthetic data. They establish a local execution baseline.

Next, I will compare V2.0 against this baseline, measuring whether policy changes become easier while preserving behaviour and keeping latency acceptable.

[Stop at this slide. Open appendix material only if asked.]
