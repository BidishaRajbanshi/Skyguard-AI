# Rubric Scope Gap - Graph-Network Requirements vs SkyGuard AI

## 1. Summary

The supplied rubric describes a **network-analysis** project (degree
distribution, centrality, community detection, resilience). SkyGuard AI is an
**ML-based single-station weather-sensor anomaly detector**. The graph items
are not automatically satisfied and are not fabricated here.

## 2. Requirements already met

- Data loading, validation, rule-based detection, synthetic injection,
  Isolation Forest, evaluation, dashboard, documentation, tests.

## 3. Partially met

- None of the graph items; nothing in the pipeline computes a graph.

## 4. Not met

- Degree distribution, centrality metrics, network construction/visualization,
  community detection, network resilience evaluation.

## 5. Do not apply directly

The project has a single AWS station and three time series. There is no graph,
no adjacency, and no multi-node structure, so degree/centrality/community/
resilience are undefined for the current data. Ordinary descriptive statistics
(temp mean, correlations) are NOT network metrics and must not be labelled as
such.

## 6. Requires instructor clarification

Whether the instructor expects the AWS problem to be reframed as a network
problem, or whether the graph rubric items apply to a different course project.
Decision needed before any graph work is undertaken.

## 7. Proposed (not implemented) graph extension

Only if the instructor confirms academic necessity:

- Nodes: time windows (e.g. hourly or daily buckets) or individual sensors.
- Edges: correlation between sensor series over a rolling window, or
  co-occurrence of flags.
- Edge weights: Pearson correlation coefficient between temp/rhum/pres within
  the window, or count of co-flagged hours.
- Analysis: degree distribution of the correlation graph, centrality of
  high-influence windows, community detection on thresholded correlation
  graphs, resilience by removing high-centrality nodes and measuring
  connectivity change.
- Evaluation: compare communities/resilience metrics against known fault
  windows.

## 8. Are three variables sufficient?

No. With only temp, rhum, pres at one station, any "network" would have three
nodes and at most three edges - too small for meaningful degree distributions,
community detection, or resilience analysis. A defensible extension would need
multiple stations or many derived features, which changes the project scope
and is not currently available. Therefore the extension is proposed, not
implemented.
