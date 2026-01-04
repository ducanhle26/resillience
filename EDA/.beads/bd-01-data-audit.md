# [EXPLORE] bd-01: Data Audit & Quality Assessment

**Status**: DONE  
**Priority**: 1 (Blocker)  
**Completed**: 2026-01-03  
**Actual Time**: 30 min

## Context

First bead in the pipeline. Must complete before any analysis begins.

## Task Description

Audit all three datasets to establish data quality baseline:
1. Load and inspect Incidents Excel, Substations CSV, Lines CSV
2. Document schema, dimensions, data types
3. Identify missing values, outliers, anomalies
4. Validate key linkage: Job Substation → STATIONNAM

**Input:**
- `data/Customize_incidents_ALL EXCLUSIONS_MASTER.xlsx`
- `data/Substation.csv` + `data/Customize_Substation.csv`
- `data/Lines.csv`

**Output:**
- `history/phase1/audit_report.md`
- `outputs/data/cleaned_data.parquet` (if preprocessing needed)

## Method

```python
import pandas as pd
from config import INCIDENTS_FILE, SUBSTATION_FILE, LINES_FILE

incidents = pd.read_excel(INCIDENTS_FILE)
substations = pd.read_csv(SUBSTATION_FILE)
lines = pd.read_csv(LINES_FILE)

# Dimensions, dtypes, missing values
# Key linkage validation
# Date parsing for Job OFF/ON Time
```

## Acceptance Criteria

- [ ] All files load successfully
- [ ] Missing value percentages documented per column
- [ ] Job Substation → STATIONNAM match rate calculated
- [ ] Date columns parsed to datetime
- [ ] Audit report saved to history/phase1/

## Dependencies

- Blocks: ALL other beads
- Blocked by: None
