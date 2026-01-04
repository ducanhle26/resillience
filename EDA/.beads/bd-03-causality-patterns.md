# [MODEL] bd-03: Outage Causality & Pattern Mining

**Status**: TODO  
**Priority**: 2  
**Estimated Time**: 75 min

## Context

Root cause analysis and pattern mining per Resilience_EDA.md Section 2.

## Task Description

1. **Cause Analysis**: Pareto analysis of Cause Desc, OGE Causes; evolution over time
2. **Equipment Failures**: Failure rates by Equip Desc, Device Type, Dev Subtype
3. **CMI Impact**: Distribution, high-CMI event characteristics, CMI Category
4. **Sequential Pattern Mining**: Cause A → Cause B transitions, cascade patterns
5. **Association Rules**: mlxtend apriori/fpgrowth on cause-equipment-location
6. **Reliability Metrics**: MTBF, MTTR per substation/feeder

**Input:**
- Cleaned incidents data from bd-01

**Output:**
- `outputs/data/causality_results.csv`
- `outputs/figures/static/pareto_causes.png`
- `outputs/figures/static/transition_matrix.png`

## Method

```python
from mlxtend.frequent_patterns import apriori, association_rules
# Transition probability matrix
# MTBF = total_time / failure_count
# MTTR = mean(duration_mins)
```

## Acceptance Criteria

- [ ] Top 10 causes identified with Pareto chart
- [ ] Equipment failure rates ranked
- [ ] Association rules generated (min_support=0.01, min_confidence=0.5)
- [ ] MTBF/MTTR calculated per substation

## Dependencies

- Blocks: bd-06, bd-07
- Blocked by: bd-01
