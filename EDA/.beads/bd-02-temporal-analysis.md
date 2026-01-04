# [MODEL] bd-02: Advanced Temporal Analysis

**Status**: TODO  
**Priority**: 2  
**Estimated Time**: 90 min

## Context

Analyze time-based patterns in outage data per Resilience_EDA.md Section 1.

## Task Description

1. **Time Series Decomposition**: STL on outage frequency (daily/weekly/monthly)
2. **Duration Analysis**: Distribution of Job Duration Mins, prolonged outages (>4h)
3. **Anomaly Detection**: Z-score, IQR, Isolation Forest for unusual spikes
4. **Inter-Arrival Times**: Per substation/feeder, test exponential distribution
5. **Change Point Detection**: PELT/binary segmentation for regime shifts
6. **Rolling Statistics**: 7/30/90-day moving averages
7. **Cyclical Patterns**: Hour-of-day, day-of-week, monthly, Major Storm correlation

**Input:**
- Cleaned incidents data from bd-01

**Output:**
- `outputs/data/temporal_results.csv`
- `outputs/figures/static/temporal_*.png`
- `outputs/figures/interactive/temporal_*.html`

## Method

```python
from statsmodels.tsa.seasonal import STL
from sklearn.ensemble import IsolationForest
import ruptures as rpt
```

## Acceptance Criteria

- [ ] STL decomposition plots saved (trend, seasonal, residual)
- [ ] Change points identified with statistical significance
- [ ] Anomaly timestamps flagged and documented
- [ ] Rolling statistics computed and visualized

## Dependencies

- Blocks: bd-06 (predictive models)
- Blocked by: bd-01
