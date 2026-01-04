# Power Grid Resilience & Reliability Analysis

## Dataset Context
Analyze OGE (Oklahoma Gas & Electric) power grid data:
- **Incidents**: Outage events with timestamps, durations, causes, equipment, and reliability indices
- **Substations**: 709 substation sites with geospatial coordinates, voltage, installation dates
- **Lines**: 1,040 transmission line segments with voltage ratings and coordinates
- **Link**: Job Substation connects outage incidents to substation infrastructure

## Data Files
| File | Records | Key Fields |
|------|---------|------------|
| `Customize_incidents_ALL EXCLUSIONS_MASTER.xlsx` | Outages | Job Display ID, Job OFF/ON Time, Duration, Custs Affected, CMI, Cause, Equipment, SAIDI/SAIFI/CAIDI/ASAI |
| `Substation.csv` | 709 | X, Y, Name, Voltage, PLANTCLASS, PLANTSTATU, INSTALLATI, PMU |
| `Lines.csv` | 1,040 | X, Y, Name, OP_Volt, Const_Volt, SECTION_ID, SHAPE_LEN |

## Analysis Objectives

### 1. ADVANCED TEMPORAL ANALYSIS
- **Time Series Decomposition**: Apply STL decomposition to identify:
  - Long-term trends in outage frequency
  - Seasonal patterns (monthly, weekly, daily cycles)
  - Irregular/random components
- **Outage Duration Analysis**:
  - Distribution of Job Duration Mins
  - Identify prolonged outages (> 4 hours)
  - Compare restoration times by cause/equipment
- **Anomaly Detection**: Use statistical methods (Z-score, IQR, Isolation Forest) to identify unusual outage spikes
- **Inter-Arrival Time Analysis**: 
  - Calculate time between consecutive outages per substation/feeder
  - Test if follows exponential distribution (Poisson process)
- **Change Point Detection**: Apply PELT or binary segmentation to find regime shifts in outage rates
- **Rolling Statistics**: 
  - 7-day, 30-day, 90-day moving averages
  - Identify accelerating or decelerating trends
- **Cyclical Patterns**:
  - Hour-of-day analysis (load-related patterns)
  - Day-of-week effects
  - Monthly/seasonal variations
  - Major Storm Event correlation

### 2. OUTAGE CAUSALITY & PATTERN MINING
- **Cause Analysis**:
  - Frequency distribution and Pareto analysis (Cause Desc, OGE Causes)
  - Cause evolution over time
  - Association rule mining between causes
- **Equipment Failure Patterns**:
  - Equipment type (Equip Desc) failure rates
  - Device Type and Dev Subtype reliability comparison
  - Equipment age correlation (if derivable)
- **CMI Impact Analysis**:
  - Customer Minutes of Interruption distribution
  - High-CMI event characteristics
  - CMI Category analysis
- **Sequential Pattern Mining**:
  - Does cause A frequently lead to cause B?
  - Build transition probability matrices
  - Identify cascade patterns across feeders
- **Reliability Metrics**:
  - MTBF per substation/feeder
  - MTTR (mean restoration time) from Duration
  - Failure rate (λ) calculations
  - Reliability trends by region/area

### 3. SPATIAL & NETWORK ANALYSIS
- **Geographic Clustering**:
  - Apply DBSCAN or K-means on substation coordinates
  - Identify geographic zones with high outage density
  - Calculate outage rates per cluster
- **Regional Analysis**:
  - Compare Job Region performance
  - District (Job Area) reliability comparison
  - Urban vs rural patterns (Job City analysis)
- **Spatial Heatmaps**:
  - Kernel density estimation (KDE) of outages
  - CMI hotspot identification
- **Voltage Level Analysis**:
  - Outage rates by substation voltage class
  - Transmission (69kV, 138kV, 161kV) impact analysis
  - Distribution vs Substation vs Transmission comparison
- **Network Topology**:
  - Build substation-feeder connectivity network
  - Identify critical nodes (high centrality)
  - Community detection in outage patterns
  - Transmission line vulnerability assessment

### 4. PREDICTIVE & RISK MODELING
- **Risk Scoring System**:
  - Develop composite risk score for each substation/feeder based on:
    - Historical outage frequency
    - Average CMI per outage
    - Trend direction (increasing/decreasing)
    - Cause severity
    - Time since last outage
    - Infrastructure age (INSTALLATI date)
  - Rank substations by risk level
- **Probability Models**:
  - Poisson/Negative Binomial regression for outage counts
  - Predict expected outages by substation/time/cause
- **Survival Analysis**:
  - Kaplan-Meier survival curves for time-to-next-outage
  - Cox proportional hazards model
  - Identify factors affecting outage rates
- **Classification Models**:
  - Predict outage cause from substation/time/weather features
  - Identify which feeders will experience outages next month
- **Time Series Forecasting**:
  - ARIMA/SARIMA models for outage count prediction
  - Forecast next 30-90 days of outage activity
  - SAIDI/SAIFI trend forecasting

### 5. RELIABILITY INDICES ANALYSIS
- **SAIDI Analysis**:
  - System/Region/Area/Substation/Feeder SAIDI trends
  - SAIDI contribution by cause category
  - Worst performing units identification
- **SAIFI Analysis**:
  - Interruption frequency patterns
  - Repeat offender identification
- **CAIDI Analysis**:
  - Average restoration time trends
  - Factors affecting restoration speed
- **ASAI Analysis**:
  - Service availability by substation
  - Targets and compliance assessment
- **Exclusion Impact**:
  - CMI Category exclusion analysis
  - Major Storm Event impact quantification
  - Grid Enhancement (Ark/OK) circuit performance

### 6. INFRASTRUCTURE & MAINTENANCE INSIGHTS
- **Substation Age Analysis**:
  - Calculate substation age from INSTALLATI dates
  - Correlate age with outage frequency (bathtub curve)
  - Identify aging infrastructure needing replacement
- **PMU Coverage**:
  - Analyze substations with PMU installed
  - Compare reliability with/without PMU monitoring
- **Plant Classification Analysis**:
  - Distribution (D) vs Transmission (T) substation performance
  - PLANTCLASS reliability comparison
- **Maintenance Organization**:
  - Compare reliability by MAINTAINED organization
  - Identify best practices
- **Transmission Line Analysis**:
  - Operating voltage vs outage impact
  - Line section length correlation
  - Critical transmission corridors

### 7. STATISTICAL VALIDATION & HYPOTHESIS TESTING
- **Distribution Testing**:
  - Test if outages follow Poisson, Negative Binomial distributions
  - Goodness-of-fit tests (Chi-square, Kolmogorov-Smirnov)
  - QQ-plots for validation
- **Hypothesis Tests**:
  - Are outage rates significantly different across voltage levels?
  - Do certain equipment types have statistically higher failure rates?
  - Has outage frequency changed over time? (Mann-Kendall trend test)
  - Are geographic clusters statistically significant?
- **Correlation Analysis**:
  - Correlations between CMI, duration, customers affected
  - Partial correlations controlling for confounders
  - SAIDI/SAIFI/CAIDI correlation matrices
- **Causality Testing**:
  - Granger causality: do outages in substation A predict substation B?
  - Cross-correlation for lagged relationships
- **Confidence Intervals**:
  - Bootstrap confidence intervals for reliability indices
  - Uncertainty quantification in predictions

### 8. ADVANCED VISUALIZATIONS
Create professional, publication-quality visualizations:
- **Temporal**:
  - Multi-panel time series with trend decomposition
  - Calendar heatmaps showing outage patterns
  - SAIDI/SAIFI time series with rolling averages
  - Major Storm Event overlay plots
- **Spatial**:
  - Interactive geospatial maps with outage overlays
  - Choropleth maps by region/area
  - Transmission line network visualization
  - Substation criticality maps
- **Statistical**:
  - Correlation matrices with hierarchical clustering
  - Survival curves by substation/equipment type
  - Distribution fit plots
  - Pareto charts for causes
- **Comparative**:
  - Violin/box plots for duration/CMI distributions
  - Sankey diagrams for cause flows
  - Radar charts for substation risk profiles
  - Reliability index comparisons

## Technical Requirements
```python
# Core
pandas, numpy

# Statistics
statsmodels, scipy

# Machine Learning
scikit-learn

# Network Analysis
networkx

# Time Series
ruptures  # change point detection

# Survival Analysis
lifelines

# Association Rules
mlxtend

# Visualization
seaborn, matplotlib, plotly
```

## Deliverables

### 1. Executive Summary Report
- **Top 10 Critical Insights**: Data-driven findings with business impact
- **High-Priority Substations/Feeders**: Units requiring immediate attention
- **Key Risk Factors**: Statistical evidence for major reliability drivers
- **Trends & Patterns**: Summary of temporal and spatial patterns

### 2. Technical Analysis Report
- Detailed methodology for each analysis
- Statistical test results with p-values and effect sizes
- Model performance metrics and validation
- Assumptions and limitations

### 3. Predictive Models & Scoring
- Risk scores for all 709 substations (ranked list)
- Risk scores for all feeders
- Probability of outage by substation for next 30/60/90 days
- Forecasts with confidence intervals

### 4. Root Cause Analysis
- Statistical breakdown of outage causes
- Equipment failure patterns
- Causal relationships with evidence
- Recommendations for each major cause category

### 5. Reliability Index Dashboard
- SAIDI/SAIFI/CAIDI/ASAI trends and targets
- Regional and area performance comparison
- Worst performer identification
- Improvement tracking

### 6. Visualization Package
- Minimum 15-20 high-quality visualizations
- Dashboard-ready plots (PNG/PDF at 300 DPI)
- Interactive HTML plots
- Geographic maps showing spatial patterns

### 7. Actionable Recommendations
- Prioritized list of substations for preventive maintenance
- Equipment replacement priorities
- Vegetation management targeting
- Resource allocation guidance

## Success Criteria
The analysis should enable grid operators to:
1. Predict which substations/feeders are most likely to experience outages
2. Understand root causes with statistical confidence
3. Prioritize maintenance and monitoring resources
4. Track and improve reliability indices (SAIDI/SAIFI/CAIDI/ASAI)
5. Make data-driven decisions on infrastructure investments
6. Reduce Customer Minutes of Interruption (CMI)
