# [EVAL] bd-05: Reliability Indices Analysis

**Status**: TODO  
**Priority**: 2  
**Estimated Time**: 60 min

## Context

Compute and analyze SAIDI/SAIFI/CAIDI/ASAI per Resilience_EDA.md Section 5.

## Task Description

1. **SAIDI Analysis**: Aggregate at System/Region/Area/Substation/Feeder levels
2. **SAIFI Analysis**: Interruption frequency, repeat offenders
3. **CAIDI Analysis**: Restoration time trends, factors affecting speed
4. **ASAI Analysis**: Service availability by substation, target compliance
5. **Exclusion Impact**: CMI Category exclusions, Major Storm Events
6. **Grid Enhancement**: Ark Grid Mod / OK Grid Enhancement circuit performance

**Input:**
- Incidents with Job SAIDI, SAIFI, CAIDI, ASAI columns

**Output:**
- `outputs/data/reliability_indices.csv`
- `outputs/figures/static/saidi_trend.png`
- `outputs/figures/static/reliability_comparison.png`

## Method

```python
# SAIDI = sum(CMI) / Total_Customers
# SAIFI = sum(Customers_Interrupted) / Total_Customers
# CAIDI = SAIDI / SAIFI
# ASAI = 1 - (SAIDI / (8760*60))
```

## Acceptance Criteria

- [ ] Reliability indices calculated at all aggregation levels
- [ ] Worst performers identified (bottom 10%)
- [ ] Trends visualized with target lines
- [ ] Exclusion impact quantified

## Dependencies

- Blocks: bd-07, bd-08
- Blocked by: bd-01
