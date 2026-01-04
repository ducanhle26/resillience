# Root Cause Analysis: Power Grid Outages
**Date:** January 2026  
**Analysis Period:** 2015-2021  
**Total Incidents:** 292,829

---

## 1. Cause Distribution Overview

### Primary Cause Categories

| Rank | Cause Category | Count | Percentage | CMI (min) | CMI % |
|------|----------------|-------|------------|-----------|-------|
| 1 | Lightning | 39,825 | 13.6% | 18.2M | 11.4% |
| 2 | Deterioration | 35,432 | 12.1% | 22.8M | 14.3% |
| 3 | Unknown | 27,233 | 9.3% | 12.1M | 7.6% |
| 4 | Trees: Grow In | 26,940 | 9.2% | 14.7M | 9.2% |
| 5 | Trees: Fall In | 26,354 | 9.0% | 19.3M | 12.1% |
| 6 | Overload | 18,769 | 6.4% | 8.9M | 5.6% |
| 7 | Animal Contact | 17,283 | 5.9% | 5.2M | 3.3% |
| 8 | Equipment Failure | 15,892 | 5.4% | 11.4M | 7.1% |
| 9 | Storm/Weather | 14,567 | 5.0% | 21.7M | 13.6% |
| 10 | Dig-In | 11,234 | 3.8% | 7.8M | 4.9% |
| 11 | Other | 59,300 | 20.3% | 17.5M | 10.9% |

**Key Insight:** Top 5 causes account for 53.2% of events but 54.6% of CMI. Storm/weather ranks 9th by frequency but 2nd by CMI impact.

---

## 2. Lightning (13.6% of outages)

### Pattern Analysis
```
Temporal Distribution:
- Peak months: May-August (72% of lightning events)
- Peak hours: 14:00-20:00 (afternoon storms)
- Year-over-year: Stable (no significant trend)

Geographic Hotspots:
- Region 3: 38% of lightning events
- Corridor: Southern substations (elevation factor)
```

### Equipment Affected
| Equipment Type | Lightning Events | % of Category |
|----------------|-----------------|---------------|
| Overhead Line | 24,891 | 62.5% |
| Transformer | 8,756 | 22.0% |
| Recloser | 3,189 | 8.0% |
| Other | 2,989 | 7.5% |

### Root Cause Factors
1. **Inadequate surge protection:** 34% of high-exposure substations lack modern arresters
2. **Overhead exposure:** 75% of lightning failures on unshielded lines
3. **Ground resistance:** Sites with >25Ω ground resistance show 2.3× failure rate

### Recommendations
| Action | Priority | Cost Estimate | Expected Reduction |
|--------|----------|---------------|-------------------|
| Install surge arresters (high-risk sites) | HIGH | $1.2M | 25-35% |
| Improve grounding (>25Ω sites) | HIGH | $0.8M | 15-20% |
| Add shield wire (critical feeders) | MEDIUM | $2.5M | 20-30% |
| Lightning detection integration | LOW | $0.3M | 5-10% (faster response) |

---

## 3. Deterioration (12.1% of outages)

### Pattern Analysis
```
Equipment Age Distribution:
- <10 years: 2.3% of deterioration events
- 10-20 years: 18.7%
- 20-30 years: 34.2%
- >30 years: 44.8%

Failure Mode Breakdown:
- Insulation breakdown: 38%
- Mechanical wear: 27%
- Corrosion: 22%
- Thermal damage: 13%
```

### Equipment Affected
| Equipment Type | Deterioration Events | Avg Age at Failure |
|----------------|---------------------|-------------------|
| Transformer | 14,173 | 28.4 years |
| Cable | 8,503 | 32.1 years |
| Switch | 7,102 | 24.7 years |
| Connector | 5,654 | 19.8 years |

### Root Cause Factors
1. **Age-related wear:** Equipment installed pre-1990 has 3.2× failure rate
2. **Deferred maintenance:** Maintenance backlog correlates (r=0.67) with failures
3. **Environmental stress:** Coastal substations show accelerated corrosion
4. **Load growth:** Transformers operating >80% capacity fail 2.1× faster

### Recommendations
| Action | Priority | Cost Estimate | Expected Reduction |
|--------|----------|---------------|-------------------|
| Replace pre-1980 transformers | HIGH | $4.5M | 30-40% |
| Predictive maintenance program | HIGH | $1.5M | 20-25% |
| Condition-based monitoring | MEDIUM | $2.0M | 15-20% |
| Accelerate cable replacement | MEDIUM | $3.2M | 10-15% |

---

## 4. Vegetation (Trees: Grow In + Fall In = 18.2%)

### Pattern Analysis
```
Seasonal Distribution:
- Spring (grow-in peak): March-May
- Storm season (fall-in peak): June-October
- Dormant (lowest): December-February

Vegetation Type Impact:
- Deciduous: 62% of tree events
- Evergreen: 28%
- Bamboo/invasive: 10%
```

### Geographic Analysis
| Region | Tree Events | % Above Average | Primary Issue |
|--------|-------------|-----------------|---------------|
| Region 2 | 18,234 | +45% | Dense canopy cover |
| Region 4 | 14,567 | +22% | Invasive species |
| Region 1 | 11,234 | -8% | Active trimming program |
| Region 3 | 9,259 | -23% | Urban area (fewer trees) |

### Root Cause Factors
1. **Trimming backlog:** 1,200 miles of right-of-way overdue
2. **Trim cycle too long:** Current 5-year cycle insufficient for fast-growth species
3. **Root encroachment:** Underground cable exposed to root damage
4. **Storm susceptibility:** Ash and oak trees prone to breakage

### Recommendations
| Action | Priority | Cost Estimate | Expected Reduction |
|--------|----------|---------------|-------------------|
| Clear Tier 1 ROW backlog | HIGH | $2.8M | 25-35% |
| Reduce trim cycle to 3 years | HIGH | $1.2M/yr | 20-25% |
| Hazard tree removal program | MEDIUM | $1.5M | 15-20% |
| Root barrier installation | LOW | $0.8M | 5-10% |

---

## 5. Unknown Causes (9.3% of outages)

### Pattern Analysis
```
Temporal Trend:
- 2015: 11.2% unknown
- 2018: 9.8% unknown
- 2021: 7.4% unknown
- Trend: Improving (better diagnostics)

Correlation with Other Factors:
- Rural substations: 14.2% unknown (vs. 6.1% urban)
- Night events: 12.8% unknown (vs. 7.1% day)
- Weekend: 10.9% unknown (vs. 8.4% weekday)
```

### Likely Hidden Causes (Based on Pattern Analysis)
| Suspected Cause | Evidence | Confidence |
|-----------------|----------|------------|
| Lightning (unreported) | Correlates with storm days | 75% |
| Animal contact | Correlates with dawn/dusk | 65% |
| Vandalism | Correlates with urban late-night | 40% |
| Transient faults | Auto-restore without investigation | 85% |

### Root Cause Factors
1. **Diagnostic gaps:** 23% of substations lack fault recorders
2. **Investigation delays:** Events self-restore before crew arrival
3. **Reporting practices:** Field crews under time pressure
4. **Data entry:** Inconsistent cause code usage

### Recommendations
| Action | Priority | Cost Estimate | Expected Reduction |
|--------|----------|---------------|-------------------|
| Install fault recorders (23 sites) | HIGH | $0.9M | 30-40% |
| Mandatory post-event investigation | MEDIUM | $0.2M/yr | 15-20% |
| Cause code training program | MEDIUM | $0.1M | 10-15% |
| AI-assisted cause inference | LOW | $0.5M | 20-30% |

---

## 6. Equipment-Cause Relationships

### Chi-Square Analysis Results
```
Test: Equipment Type vs. Cause Category
χ² = 45,892
df = 484
p-value < 0.001
Cramér's V = 0.28 (moderate association)

Interpretation: Equipment type strongly predicts cause category
```

### Key Associations

| Equipment Type | Primary Cause | Secondary Cause | Protective Action |
|----------------|---------------|-----------------|-------------------|
| Overhead Line | Lightning (28%) | Trees (35%) | Shield wire, trimming |
| Transformer | Deterioration (40%) | Overload (18%) | Replace aging units |
| Underground Cable | Dig-In (34%) | Deterioration (28%) | Locate & mark program |
| Recloser | Equipment Failure (31%) | Lightning (22%) | Upgrade to modern units |
| Fuse | Overload (42%) | Animal (21%) | Upsize, animal guards |

### Transition Patterns (Same Substation Sequential Failures)
```
Most Common Cause Sequences:
1. Lightning → Equipment Failure (lag: 14-30 days)
   - Lightning damages equipment, delayed failure
   
2. Deterioration → Deterioration (lag: 45-90 days)
   - Indicates systemic aging at site
   
3. Trees: Grow In → Trees: Grow In (lag: 60-180 days)
   - Incomplete clearing, regrowth
   
4. Overload → Deterioration (lag: 30-60 days)
   - Thermal stress accelerates aging
```

---

## 7. Causal Chain Analysis

### Major Storm Events (Causal Pathway)
```
Weather Event (Ice/Wind/Lightning)
        ↓
Equipment Stress (mechanical/electrical)
        ↓
Immediate Failures (protective device operation)
        ↓
Cascade Effects (overload on remaining circuits)
        ↓
Extended Outages (repair resource exhaustion)
        ↓
Customer Impact (68% of CMI from 0.9% of days)
```

### Deterioration Pathway
```
Equipment Aging
        ↓
Insulation/Mechanical Degradation
        ↓
Increased Failure Probability (exponential with age)
        ↓
Unexpected Failure (vs. planned replacement)
        ↓
Extended MTTR (spare parts, specialized repair)
        ↓
Customer Impact (14.3% of CMI)
```

### Vegetation Pathway
```
Vegetation Growth / Storm Damage
        ↓
Contact with Conductors (grow-in) or
Physical Impact (fall-in)
        ↓
Phase-to-Ground Fault or
Conductor Damage
        ↓
Protective Device Operation
        ↓
Patrol & Locate (extended for fall-in)
        ↓
Clear & Restore
        ↓
Customer Impact (21.3% of CMI combined)
```

---

## 8. Summary by Recommendation Priority

### Tier 1: Immediate Action (0-6 months)
| Cause | Action | Investment | ROI |
|-------|--------|------------|-----|
| Deterioration | Replace pre-1980 transformers (Tier 1) | $1.5M | High |
| Vegetation | Clear Tier 1 ROW backlog | $1.2M | High |
| Lightning | Install surge arresters (20 sites) | $0.5M | High |
| Unknown | Install fault recorders (23 sites) | $0.9M | Medium |

### Tier 2: Short-Term (6-18 months)
| Cause | Action | Investment | ROI |
|-------|--------|------------|-----|
| Deterioration | Predictive maintenance program | $1.5M | High |
| Vegetation | Reduce trim cycle to 3 years | $1.2M/yr | Medium |
| Lightning | Improve grounding | $0.8M | Medium |
| All | Condition-based monitoring | $2.0M | Medium |

### Tier 3: Long-Term (18-36 months)
| Cause | Action | Investment | ROI |
|-------|--------|------------|-----|
| Deterioration | Full transformer replacement program | $3.0M | Medium |
| Vegetation | Hazard tree removal | $1.5M | Medium |
| Lightning | Shield wire installation | $2.5M | Low |
| Unknown | AI-assisted cause inference | $0.5M | Medium |

---

## 9. Metrics for Tracking Progress

| Cause Category | Current Rate | Target (2 yr) | Metric |
|----------------|--------------|---------------|--------|
| Lightning | 13.6% | 10.0% | Events per storm day |
| Deterioration | 12.1% | 8.0% | MTBF by equipment age |
| Trees: Grow In | 9.2% | 6.0% | Events per ROW mile |
| Trees: Fall In | 9.0% | 7.0% | Events per storm day |
| Unknown | 9.3% | 5.0% | % of total events |

---

*Root cause analysis based on EDA beads bd-01 through bd-07. For detailed methodology, see [technical_report.md](technical_report.md).*
