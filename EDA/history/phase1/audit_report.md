# Data Audit Report: Power Grid Resilience Analysis

**Generated**: 2026-01-03 17:28:25  
**Phase**: 1 - Data Audit & Quality Assessment  
**Bead**: bd-01

---

## Executive Summary

| Metric | Value | Status |
|--------|-------|--------|
| Overall Quality Score | 88.8% | ✓ GOOD |
| Substation Linkage Rate | 98.63% | ✓ GOOD |
| Datetime Parse Success | 100.0% | ✓ GOOD |

---

## 1. Dataset Dimensions

### Incidents (Outages)
- **File**: `Customize_incidents_ALL EXCLUSIONS_MASTER.xlsx`
- **Rows**: 292,829
- **Columns**: 54

### Substations
- **File**: `Substation.csv`
- **Rows**: 709
- **Columns**: 28

### Transmission Lines
- **File**: `Lines.csv`
- **Rows**: 1,040
- **Columns**: 16

---

## 2. Missing Value Analysis

### 2.1 Incidents Dataset

| Column | Data Type | Missing Count | Missing % | Status |
|--------|-----------|---------------|-----------|--------|
| Job Display ID | object | 0 | 0.0% | ✓ |
| CAD_ID | object | 87,890 | 30.01% | ✗ |
| Job Region | object | 0 | 0.0% | ✓ |
| Job Area (DISTRICT) | object | 0 | 0.0% | ✓ |
| Job Substation | object | 0 | 0.0% | ✓ |
| # ID substation | object | 0 | 0.0% | ✓ |
| # NAME Substation | object | 2 | 0.0% | ✓ |
| Job Feeder | object | 445 | 0.15% | ✓ |
| Feeder ID | int64 | 0 | 0.0% | ✓ |
| Job OFF Time | datetime64[ns] | 0 | 0.0% | ✓ |
| Job ON Time | datetime64[ns] | 0 | 0.0% | ✓ |
| Job Duration Mins | float64 | 0 | 0.0% | ✓ |
| Custs Affected | int64 | 0 | 0.0% | ✓ |
| Call Qty | float64 | 67 | 0.02% | ✓ |
| CMI | float64 | 12,020 | 4.1% | ✓ |
| Cause ID | object | 28,144 | 9.61% | ⚠ |
| Cause Desc | object | 1,004 | 0.34% | ✓ |
| Equip ID | object | 28,101 | 9.6% | ⚠ |
| Equip Desc | object | 959 | 0.33% | ✓ |
| Job City | object | 144,643 | 49.4% | ✗ |
| Device Address | object | 144,645 | 49.4% | ✗ |
| CMI Category | object | 144,643 | 49.4% | ✗ |
| Exclude CMI? | object | 144,643 | 49.4% | ✗ |
| Job QA? | object | 144,643 | 49.4% | ✗ |
| Event Exclusion? | object | 144,643 | 49.4% | ✗ |
| Total System Premises | float64 | 144,643 | 49.4% | ✗ |
| Total Region Premises | float64 | 144,643 | 49.4% | ✗ |
| Total Area Premises | float64 | 144,643 | 49.4% | ✗ |
| Total Subst Premises | float64 | 144,643 | 49.4% | ✗ |
| Total Feeder Premises | float64 | 144,643 | 49.4% | ✗ |
| Job SAIDI | float64 | 144,643 | 49.4% | ✗ |
| Job SAIFI | float64 | 144,643 | 49.4% | ✗ |
| Job CAIDI | float64 | 144,643 | 49.4% | ✗ |
| Job ASAI | float64 | 144,643 | 49.4% | ✗ |
| Call Code | float64 | 144,643 | 49.4% | ✗ |
| Extent | object | 144,643 | 49.4% | ✗ |
| STRCTUR_NO/Job Device ID | object | 1,270 | 0.43% | ✓ |
| Device Type | object | 144,643 | 49.4% | ✗ |
| Dev Subtype | object | 144,643 | 49.4% | ✗ |
| Lead Crew | object | 195,873 | 66.89% | ✗ |
| Lead Crew Phone | object | 221,863 | 75.77% | ✗ |
| Region SAIDI | object | 180,143 | 61.52% | ✗ |
| Area SAIDI | float64 | 180,163 | 61.52% | ✗ |
| Subst SAIDI | float64 | 180,272 | 61.56% | ✗ |
| Feeder SAIDI | float64 | 180,373 | 61.6% | ✗ |
| AM Notes | object | 292,235 | 99.8% | ✗ |
| OGE Causes | object | 0 | 0.0% | ✓ |
| Major Storm Event  Y (Yes) or N (No) | object | 0 | 0.0% | ✓ |
| Distribution, Substation, Transmission | object | 0 | 0.0% | ✓ |
| Transmission Voltage (69kV, 138kV, 161kv | object | 0 | 0.0% | ✓ |
| Month/Day/Year | datetime64[ns] | 0 | 0.0% | ✓ |
| Year | int64 | 0 | 0.0% | ✓ |
| Equipment Desc that should be excluded f | object | 292,720 | 99.96% | ✗ |
| Ark Grid Mod or OK Grid Enhancement Circ | object | 163,322 | 55.77% | ✗ |

**Summary**: 23/54 columns have <5% missing values.

### 2.2 Substations Dataset

| Column | Data Type | Missing Count | Missing % | Status |
|--------|-----------|---------------|-----------|--------|
| X | float64 | 0 | 0.0% | ✓ |
| Y | float64 | 0 | 0.0% | ✓ |
| Z | int64 | 0 | 0.0% | ✓ |
| Name | object | 0 | 0.0% | ✓ |
| ADDRESSLIN | object | 684 | 96.47% | ✗ |
| ADDRESSL_1 | object | 698 | 98.45% | ✗ |
| ADDRESSL_2 | object | 700 | 98.73% | ✗ |
| ASBUILTSTA | object | 27 | 3.81% | ✓ |
| DRIVINGDIR | object | 289 | 40.76% | ✗ |
| FID | int64 | 0 | 0.0% | ✓ |
| Field_1 | object | 27 | 3.81% | ✓ |
| INSTALLATI | object | 553 | 78.0% | ✗ |
| LABELTEXT | object | 0 | 0.0% | ✓ |
| MAINTAINED | object | 30 | 4.23% | ✓ |
| OWNER | float64 | 27 | 3.81% | ✓ |
| PLANTCLASS | object | 0 | 0.0% | ✓ |
| PLANTSTATU | object | 0 | 0.0% | ✓ |
| PMU | float64 | 588 | 82.93% | ✗ |
| POINT_X | float64 | 0 | 0.0% | ✓ |
| POINT_Y | float64 | 0 | 0.0% | ✓ |
| STATIONNAM | float64 | 126 | 17.77% | ⚠ |
| STATIONNUM | float64 | 126 | 17.77% | ⚠ |
| SUBTYPECD | int64 | 0 | 0.0% | ✓ |
| SYMBOLROTA | float64 | 0 | 0.0% | ✓ |
| TOWN | object | 686 | 96.76% | ✗ |
| Voltage | float64 | 0 | 0.0% | ✓ |
| WORKFLOWST | int64 | 0 | 0.0% | ✓ |
| WORKFUNCTI | int64 | 0 | 0.0% | ✓ |

**Summary**: 19/28 columns have <5% missing values.

### 2.3 Transmission Lines Dataset

| Column | Data Type | Missing Count | Missing % | Status |
|--------|-----------|---------------|-----------|--------|
| X | float64 | 0 | 0.0% | ✓ |
| Y | float64 | 0 | 0.0% | ✓ |
| Z | int64 | 0 | 0.0% | ✓ |
| Name | object | 16 | 1.54% | ✓ |
| ALT_LINENA | object | 465 | 44.71% | ✗ |
| Const_Volt | int64 | 0 | 0.0% | ✓ |
| FID | int64 | 0 | 0.0% | ✓ |
| Field_1 | object | 16 | 1.54% | ✓ |
| LINENAME | object | 16 | 1.54% | ✓ |
| LINE_OPS1 | object | 0 | 0.0% | ✓ |
| LINE_OPS2 | object | 48 | 4.62% | ✓ |
| MAINTAINED | object | 0 | 0.0% | ✓ |
| OP_Volt | int64 | 0 | 0.0% | ✓ |
| SECTION_ID | int64 | 0 | 0.0% | ✓ |
| SHAPE_LEN | float64 | 0 | 0.0% | ✓ |
| STATUS | int64 | 0 | 0.0% | ✓ |

---

## 3. Key Linkage Validation

### Job Substation → STATIONNAM Match

| Metric | Value |
|--------|-------|
| Total Incidents | 292,829 |
| Incidents with Station Code | 292,829 |
| Successfully Matched | 288,830 |
| **Match Rate** | **98.63%** |
| Unique Incident Station Codes | 361 |
| Unique Substation Codes | 579 |
| Matched Codes | 335 |
| Unmatched Codes | 26 |

**Status**: ✓ PASS (≥90%)

**Unmatched Code Examples**: 8169, 8168, 8523, 3117, 5111

---

## 4. Datetime Column Validation

### Job OFF Time
| Metric | Value |
|--------|-------|
| Parse Success Rate | 100.0% |
| Original Nulls | 0 |
| Conversion Failures | 0 |
| Date Range | 2015-01-01 01:04:40 to 2021-12-31 23:59:30 |

### Job ON Time
| Metric | Value |
|--------|-------|
| Parse Success Rate | 100.0% |
| Original Nulls | 0 |
| Conversion Failures | 0 |
| Date Range | 2015-01-01 03:01:14 to 2022-01-01 18:56:55 |

### Duration Validation (Calculated vs Reported)
| Metric | Value |
|--------|-------|
| Records with Both Values | 292,829 |
| Exact Matches | 151,848 |
| Within 1 Minute | 287,617 (98.22%) |
| Within 5 Minutes | 287,667 |

---

## 5. Data Quality Score Breakdown

| Criterion | Weight | Score |
|-----------|--------|-------|
| Critical Column Completeness | High | Weighted by column |
| Substation Linkage | High | 98.63% |
| Datetime Parsing | Medium | 100.0% |
| Overall Completeness | Low | Dataset averages |

**OVERALL QUALITY SCORE: 88.8%**

---

## 6. Recommendations

### Immediate Actions
1. ✓ Linkage rate meets 90% target
2. ✓ Datetime parsing successful

### Data Quality Issues to Address
- Column `CAD_ID` has 30.01% missing values
- Column `Job City` has 49.4% missing values
- Column `Device Address` has 49.4% missing values
- Column `CMI Category` has 49.4% missing values
- Column `Exclude CMI?` has 49.4% missing values
- Column `Job QA?` has 49.4% missing values
- Column `Event Exclusion?` has 49.4% missing values
- Column `Total System Premises` has 49.4% missing values
- Column `Total Region Premises` has 49.4% missing values
- Column `Total Area Premises` has 49.4% missing values
- Column `Total Subst Premises` has 49.4% missing values
- Column `Total Feeder Premises` has 49.4% missing values
- Column `Job SAIDI` has 49.4% missing values
- Column `Job SAIFI` has 49.4% missing values
- Column `Job CAIDI` has 49.4% missing values
- Column `Job ASAI` has 49.4% missing values
- Column `Call Code` has 49.4% missing values
- Column `Extent` has 49.4% missing values
- Column `Device Type` has 49.4% missing values
- Column `Dev Subtype` has 49.4% missing values
- Column `Lead Crew` has 66.89% missing values
- Column `Lead Crew Phone` has 75.77% missing values
- Column `Region SAIDI` has 61.52% missing values
- Column `Area SAIDI` has 61.52% missing values
- Column `Subst SAIDI` has 61.56% missing values
- Column `Feeder SAIDI` has 61.6% missing values
- Column `AM Notes` has 99.8% missing values
- Column `Equipment Desc that should be excluded from reported indices` has 99.96% missing values
- Column `Ark Grid Mod or OK Grid Enhancement Circuits` has 55.77% missing values

---

## 7. GO/NO-GO Assessment

| Check | Result | Status |
|-------|--------|--------|
| All files load successfully | Yes | ✓ PASS |
| Missing values documented | Yes | ✓ PASS |
| Linkage rate ≥90% | 98.63% | ✓ PASS |
| Datetime parsed | 100.0% success | ✓ PASS |

**VERDICT**: ✓ GO - Proceed to subsequent beads

---

*Generated by bd-01 Data Audit Script*
