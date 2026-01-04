# Research Handoff: Power Grid Resilience Analysis

**From**: Phase 0 EDA (Thread T-019b85fc-3fe9-7470-b016-3e21ccf304c5)  
**Date**: 2026-01-03  
**Status**: EDA COMPLETE → Ready for Research Forks

---

## EDA Summary (Key Inputs for Research)

### Dataset
- **292,829** outage incidents (2015-2021)
- **709** substations, **1,040** transmission lines
- **98.63%** substation linkage rate

### Critical Findings
| Finding | Value | Implication |
|---------|-------|-------------|
| SAIDI | 1,203 min/yr | 10× above 120 min target |
| SAIFI | 1.87 | 1.6× above 1.2 target |
| Top cause | Lightning (13.6%) | Surge protection priority |
| Storm CMI | 68% of total | Storm hardening ROI high |
| Long outages | 29% > 4 hours | Restoration optimization needed |
| Trend | +50 outages/month | Accelerating deterioration |
| Distribution | Overdispersed | Use Negative Binomial, not Poisson |

### Top 5 Critical Substations
| Rank | Substation | Risk Score | Primary Driver |
|------|------------|------------|----------------|
| 1 | SARA | 0.740 | Frequency + Duration |
| 2 | WESTERN AVE | 0.711 | Deterioration |
| 3 | THIRTY EIGHTH | 0.695 | Tree-related |
| 4 | MERIDIAN | 0.691 | Multi-factor |
| 5 | MIDWAY | 0.686 | Volume |

### Temporal Patterns
- **Peak hour**: 9 AM (morning load surge)
- **Peak day**: Tuesday
- **Peak month**: May (storm season)
- **Anomaly**: October 2020 ice storm (3,852 outages/day)

---

## Research Forks

### Fork 1: Survival Analysis & Time-to-Event Modeling
**Focus**: When will the next outage occur?

**Approach**:
- Kaplan-Meier survival curves by substation/equipment type
- Cox Proportional Hazards model with covariates (age, voltage, cause history)
- Competing risks model (multiple failure modes)
- Recurrent event analysis (Andersen-Gill model)

**Key Questions**:
1. What factors accelerate time-to-next-outage?
2. Can we identify substations entering "wear-out" phase?
3. Does equipment age follow bathtub curve?

**Data Inputs**:
- `outputs/data/cleaned_data.parquet` (incident records)
- `outputs/models/risk_scores_all_substations.csv` (baseline risk)
- Substation installation dates from `Substation.csv`

**Expected Outputs**:
- Survival probability curves by substation tier
- Hazard ratios for risk factors
- Predicted time-to-failure distributions

---

### Fork 2: Spatial-Temporal Point Process Modeling
**Focus**: Where and when will outages cluster?

**Approach**:
- Inhomogeneous Poisson Process (IPP) with spatial intensity
- Log-Gaussian Cox Process for overdispersion
- Hawkes Process for self-exciting cascade effects
- INLA (Integrated Nested Laplace Approximation) for Bayesian spatial modeling

**Key Questions**:
1. Do outages exhibit spatial contagion?
2. Are there latent spatial risk factors (geology, tree cover)?
3. Can we predict hotspot migration over time?

**Data Inputs**:
- Incident coordinates from substation (X, Y)
- Transmission line network from `Lines.csv`
- Temporal covariates (hour, day, month, storm flag)

**Expected Outputs**:
- Intensity surface maps
- Hotspot prediction for next 30/60/90 days
- Cascade probability matrices

---

### Fork 3: Causal Inference & Intervention Analysis
**Focus**: What interventions reduce outages?

**Approach**:
- Difference-in-Differences (DiD) for policy impacts
- Regression Discontinuity Design (RDD) for threshold effects
- Propensity Score Matching for equipment upgrades
- Instrumental Variables for confounded treatments

**Key Questions**:
1. Did PMU installation reduce outage rates?
2. What is the causal effect of vegetation management?
3. How do grid enhancement programs (Ark/OK) impact reliability?

**Data Inputs**:
- PMU flag from substations
- `Ark Grid Mod or OK Grid Enhancement Circuits` field
- Before/after intervention timestamps

**Expected Outputs**:
- Causal effect estimates with confidence intervals
- ROI calculations for intervention types
- Policy recommendations with evidence strength

---

### Fork 4: Deep Learning for Outage Prediction
**Focus**: Can neural networks improve forecast accuracy?

**Approach**:
- LSTM/GRU for sequential outage prediction
- Transformer with temporal attention
- Graph Neural Networks (GNN) for network topology
- Ensemble: combine ML with statistical baselines

**Key Questions**:
1. Does deep learning beat ARIMA/NB regression?
2. Can GNN capture network cascade effects?
3. What features are most predictive (attention analysis)?

**Data Inputs**:
- Time series: daily/weekly outage counts by substation
- Graph structure: substation-feeder connectivity
- Feature vectors: weather, cause history, equipment type

**Expected Outputs**:
- 30/60/90-day outage forecasts
- Model comparison (RMSE, MAE, calibration)
- Feature importance rankings

---

### Fork 5: Reliability-Centered Maintenance Optimization
**Focus**: How should we prioritize maintenance resources?

**Approach**:
- Multi-objective optimization (minimize SAIDI, cost, risk)
- Markov Decision Process for sequential decisions
- Stochastic programming under uncertainty
- Reinforcement Learning for adaptive policies

**Key Questions**:
1. What is the optimal maintenance schedule for top-20 substations?
2. How should crews be allocated during storm season?
3. What is the cost-benefit of predictive vs. reactive maintenance?

**Data Inputs**:
- Risk scores from `outputs/models/risk_scores_all_substations.csv`
- MTTR by equipment type
- Estimated repair costs (if available, or use proxies)

**Expected Outputs**:
- Prioritized maintenance queue
- Resource allocation recommendations
- Expected SAIDI reduction under different budgets

---

## Shared Infrastructure

### Directory Structure for Each Fork
```
research/
├── fork-N-{name}/
│   ├── .beads/           # Task management
│   ├── data/             # Fork-specific processed data
│   ├── models/           # Trained models
│   ├── outputs/          # Results, figures
│   ├── history/          # Phase reports
│   └── config.py         # Fork-specific parameters
```

### Common Data Paths (from EDA)
```python
# In your fork's config.py, import from parent:
import sys
sys.path.insert(0, '/Users/anhle/Resilience/EDA')
from config import *

# Key files available:
# - CLEANED_DATA: outputs/data/cleaned_data.parquet
# - RISK_SCORES: outputs/models/risk_scores_all_substations.csv
# - RELIABILITY_RESULTS: outputs/data/reliability_indices.csv
```

### Workflow Guidelines
1. **Create .beads/** for your research track with bd-XX tasks
2. **Use research-memo skill** for 8-step documentation
3. **Reference EDA findings** in outputs/reports/
4. **Update AGENTS.md** if adding new patterns
5. **Track progress** in your fork's STATUS.md

---

## Thread Assignment Template

When starting a new fork thread, provide:

```markdown
# Fork N: {Name}

**Thread**: T-{new-thread-id}
**Parent**: T-019b85fc-3fe9-7470-b016-3e21ccf304c5 (EDA)
**Handoff**: T-019b874b-b867-70ca-a7bd-fe99e9067e1c

## Objective
{One-sentence goal}

## Approach
{Key methods from fork description}

## Success Criteria
{Quantitative targets}

## Beads
- bd-01: {First task}
- bd-02: {Second task}
...
```

---

## Recommended Fork Priorities

| Fork | Priority | Rationale | Estimated Effort |
|------|----------|-----------|------------------|
| 1: Survival Analysis | HIGH | Directly actionable for maintenance scheduling | 2-3 days |
| 3: Causal Inference | HIGH | Evidence for investment decisions | 3-4 days |
| 5: Optimization | MEDIUM | Requires results from 1 & 3 | 2-3 days |
| 2: Point Process | MEDIUM | Advanced spatial modeling | 3-4 days |
| 4: Deep Learning | LOW | Experimental, needs more data | 4-5 days |

---

## Contact Points

- **EDA Thread**: T-019b85fc-3fe9-7470-b016-3e21ccf304c5
- **Handoff Thread**: T-019b874b-b867-70ca-a7bd-fe99e9067e1c
- **Key Files**: See `EDA/outputs/` and `EDA/config.py`

---

*Generated by orchestrator-ds skill after Phase 0 EDA completion.*
