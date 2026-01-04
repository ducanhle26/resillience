#!/usr/bin/env python3
"""
Data Audit Script for Power Grid Resilience Analysis
bd-01: Data Audit & Quality Assessment

Audits all three datasets to establish data quality baseline.
"""

import sys
sys.path.insert(0, '/Users/anhle/Resilience/EDA')

import pandas as pd
import numpy as np
from datetime import datetime
from config import (
    INCIDENTS_FILE, SUBSTATION_FILE, SUBSTATION_CUSTOM_FILE, 
    LINES_FILE, DATA_DIR, OUTPUT_DIR
)
import os
import re

def load_datasets():
    """Load all three datasets."""
    print("Loading datasets...")
    
    incidents = pd.read_excel(INCIDENTS_FILE, 
                              sheet_name='2015-2021 Incidents wStorm&Caus',
                              header=1)
    print(f"  Incidents: {incidents.shape[0]:,} rows × {incidents.shape[1]} columns")
    
    substations = pd.read_csv(SUBSTATION_FILE)
    print(f"  Substations: {substations.shape[0]:,} rows × {substations.shape[1]} columns")
    
    lines = pd.read_csv(LINES_FILE)
    print(f"  Lines: {lines.shape[0]:,} rows × {lines.shape[1]} columns")
    
    return incidents, substations, lines

def analyze_missing_values(df, name):
    """Analyze missing values for a dataframe."""
    total = len(df)
    missing_stats = []
    
    for col in df.columns:
        missing = df[col].isna().sum()
        pct = (missing / total) * 100
        dtype = str(df[col].dtype)
        missing_stats.append({
            'Column': col,
            'Data Type': dtype,
            'Missing Count': missing,
            'Missing %': round(pct, 2),
            'Non-Null Count': total - missing
        })
    
    return pd.DataFrame(missing_stats)

def get_numeric_stats(df):
    """Get summary statistics for numeric columns."""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) == 0:
        return None
    return df[numeric_cols].describe().T

def parse_job_substation(job_substation_series):
    """Parse Job Substation column (format: 'code:name')."""
    parsed = []
    for val in job_substation_series:
        if pd.isna(val):
            parsed.append({'station_code': None, 'station_name': None})
        else:
            val_str = str(val).strip()
            if ':' in val_str:
                parts = val_str.split(':', 1)
                parsed.append({
                    'station_code': parts[0].strip(),
                    'station_name': parts[1].strip() if len(parts) > 1 else None
                })
            else:
                parsed.append({'station_code': val_str, 'station_name': None})
    return pd.DataFrame(parsed)

def validate_substation_linkage(incidents, substations):
    """Validate Job Substation → STATIONNAM linkage."""
    parsed = parse_job_substation(incidents['Job Substation'])
    
    # Convert STATIONNAM to int strings (remove .0 from float representation)
    substation_codes = set()
    for val in substations['STATIONNAM'].dropna():
        try:
            substation_codes.add(str(int(float(val))))
        except (ValueError, TypeError):
            substation_codes.add(str(val).strip())
    
    incident_codes = set(parsed['station_code'].dropna().astype(str).str.strip())
    
    matched_codes = incident_codes.intersection(substation_codes)
    unmatched_codes = incident_codes - substation_codes
    
    total_incidents = len(incidents)
    incidents_with_valid_code = parsed['station_code'].notna().sum()
    
    matched_incident_count = 0
    for idx, code in enumerate(parsed['station_code']):
        if pd.notna(code) and str(code).strip() in substation_codes:
            matched_incident_count += 1
    
    match_rate = (matched_incident_count / incidents_with_valid_code * 100) if incidents_with_valid_code > 0 else 0
    
    return {
        'total_incidents': total_incidents,
        'incidents_with_station_code': incidents_with_valid_code,
        'matched_incidents': matched_incident_count,
        'match_rate': round(match_rate, 2),
        'unique_incident_codes': len(incident_codes),
        'unique_substation_codes': len(substation_codes),
        'matched_codes': len(matched_codes),
        'unmatched_codes': len(unmatched_codes),
        'unmatched_examples': list(unmatched_codes)[:10]
    }

def validate_datetime_columns(incidents):
    """Parse and validate datetime columns."""
    results = {}
    
    for col in ['Job OFF Time', 'Job ON Time']:
        if col in incidents.columns:
            original_null = incidents[col].isna().sum()
            parsed = pd.to_datetime(incidents[col], errors='coerce')
            parsed_null = parsed.isna().sum()
            conversion_failures = parsed_null - original_null
            
            results[col] = {
                'original_nulls': original_null,
                'parsed_nulls': parsed_null,
                'conversion_failures': conversion_failures,
                'success_rate': round((len(incidents) - parsed_null) / len(incidents) * 100, 2),
                'min': str(parsed.min()) if parsed.notna().any() else None,
                'max': str(parsed.max()) if parsed.notna().any() else None
            }
    
    if 'Job OFF Time' in incidents.columns and 'Job ON Time' in incidents.columns:
        off_time = pd.to_datetime(incidents['Job OFF Time'], errors='coerce')
        on_time = pd.to_datetime(incidents['Job ON Time'], errors='coerce')
        calculated_duration = (on_time - off_time).dt.total_seconds() / 60
        
        if 'Job Duration Mins' in incidents.columns:
            reported_duration = incidents['Job Duration Mins']
            valid_mask = calculated_duration.notna() & reported_duration.notna()
            diff = (calculated_duration - reported_duration).abs()
            
            results['duration_validation'] = {
                'records_with_both': valid_mask.sum(),
                'exact_matches': (diff[valid_mask] < 0.01).sum(),
                'within_1_min': (diff[valid_mask] <= 1).sum(),
                'within_5_min': (diff[valid_mask] <= 5).sum(),
                'match_rate_1min': round((diff[valid_mask] <= 1).sum() / valid_mask.sum() * 100, 2) if valid_mask.sum() > 0 else 0
            }
    
    return results

def calculate_quality_score(incidents_missing, substations_missing, lines_missing, linkage_results, datetime_results):
    """Calculate overall data quality score (0-100%)."""
    scores = []
    weights = []
    
    critical_incident_cols = ['Job Substation', 'Job OFF Time', 'Job ON Time', 'Job Duration Mins', 
                              'Custs Affected', 'Cause Desc', 'Job SAIDI', 'Job SAIFI']
    
    for col in critical_incident_cols:
        row = incidents_missing[incidents_missing['Column'] == col]
        if not row.empty:
            completeness = 100 - row['Missing %'].values[0]
            scores.append(completeness)
            weights.append(2)
    
    avg_incidents_missing = incidents_missing['Missing %'].mean()
    scores.append(100 - avg_incidents_missing)
    weights.append(1)
    
    avg_substations_missing = substations_missing['Missing %'].mean()
    scores.append(100 - avg_substations_missing)
    weights.append(0.5)
    
    avg_lines_missing = lines_missing['Missing %'].mean()
    scores.append(100 - avg_lines_missing)
    weights.append(0.5)
    
    linkage_score = linkage_results['match_rate']
    scores.append(linkage_score)
    weights.append(3)
    
    if 'Job OFF Time' in datetime_results:
        scores.append(datetime_results['Job OFF Time']['success_rate'])
        weights.append(1)
    
    weighted_score = sum(s * w for s, w in zip(scores, weights)) / sum(weights)
    return round(weighted_score, 1)

def generate_audit_report(incidents, substations, lines, 
                          incidents_missing, substations_missing, lines_missing,
                          linkage_results, datetime_results, quality_score):
    """Generate markdown audit report."""
    
    report = f"""# Data Audit Report: Power Grid Resilience Analysis

**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Phase**: 1 - Data Audit & Quality Assessment  
**Bead**: bd-01

---

## Executive Summary

| Metric | Value | Status |
|--------|-------|--------|
| Overall Quality Score | {quality_score}% | {'✓ GOOD' if quality_score >= 85 else '⚠ NEEDS ATTENTION' if quality_score >= 70 else '✗ POOR'} |
| Substation Linkage Rate | {linkage_results['match_rate']}% | {'✓ GOOD' if linkage_results['match_rate'] >= 90 else '⚠ MEDIUM' if linkage_results['match_rate'] >= 80 else '✗ FAIL'} |
| Datetime Parse Success | {datetime_results.get('Job OFF Time', {}).get('success_rate', 0)}% | {'✓ GOOD' if datetime_results.get('Job OFF Time', {}).get('success_rate', 0) >= 95 else '⚠ MEDIUM'} |

---

## 1. Dataset Dimensions

### Incidents (Outages)
- **File**: `Customize_incidents_ALL EXCLUSIONS_MASTER.xlsx`
- **Rows**: {incidents.shape[0]:,}
- **Columns**: {incidents.shape[1]}

### Substations
- **File**: `Substation.csv`
- **Rows**: {substations.shape[0]:,}
- **Columns**: {substations.shape[1]}

### Transmission Lines
- **File**: `Lines.csv`
- **Rows**: {lines.shape[0]:,}
- **Columns**: {lines.shape[1]}

---

## 2. Missing Value Analysis

### 2.1 Incidents Dataset

| Column | Data Type | Missing Count | Missing % | Status |
|--------|-----------|---------------|-----------|--------|
"""
    
    for _, row in incidents_missing.iterrows():
        status = '✓' if row['Missing %'] < 5 else '⚠' if row['Missing %'] < 20 else '✗'
        report += f"| {row['Column'][:40]} | {row['Data Type']} | {row['Missing Count']:,} | {row['Missing %']}% | {status} |\n"
    
    report += f"""
**Summary**: {(incidents_missing['Missing %'] < 5).sum()}/{len(incidents_missing)} columns have <5% missing values.

### 2.2 Substations Dataset

| Column | Data Type | Missing Count | Missing % | Status |
|--------|-----------|---------------|-----------|--------|
"""
    
    for _, row in substations_missing.iterrows():
        status = '✓' if row['Missing %'] < 5 else '⚠' if row['Missing %'] < 20 else '✗'
        report += f"| {row['Column'][:40]} | {row['Data Type']} | {row['Missing Count']:,} | {row['Missing %']}% | {status} |\n"
    
    report += f"""
**Summary**: {(substations_missing['Missing %'] < 5).sum()}/{len(substations_missing)} columns have <5% missing values.

### 2.3 Transmission Lines Dataset

| Column | Data Type | Missing Count | Missing % | Status |
|--------|-----------|---------------|-----------|--------|
"""
    
    for _, row in lines_missing.iterrows():
        status = '✓' if row['Missing %'] < 5 else '⚠' if row['Missing %'] < 20 else '✗'
        report += f"| {row['Column'][:40]} | {row['Data Type']} | {row['Missing Count']:,} | {row['Missing %']}% | {status} |\n"
    
    report += f"""
---

## 3. Key Linkage Validation

### Job Substation → STATIONNAM Match

| Metric | Value |
|--------|-------|
| Total Incidents | {linkage_results['total_incidents']:,} |
| Incidents with Station Code | {linkage_results['incidents_with_station_code']:,} |
| Successfully Matched | {linkage_results['matched_incidents']:,} |
| **Match Rate** | **{linkage_results['match_rate']}%** |
| Unique Incident Station Codes | {linkage_results['unique_incident_codes']} |
| Unique Substation Codes | {linkage_results['unique_substation_codes']} |
| Matched Codes | {linkage_results['matched_codes']} |
| Unmatched Codes | {linkage_results['unmatched_codes']} |

**Status**: {'✓ PASS (≥90%)' if linkage_results['match_rate'] >= 90 else '⚠ BELOW TARGET (<90%)'}

"""
    
    if linkage_results['unmatched_examples']:
        report += f"**Unmatched Code Examples**: {', '.join(linkage_results['unmatched_examples'][:5])}\n\n"
    
    report += f"""---

## 4. Datetime Column Validation

### Job OFF Time
| Metric | Value |
|--------|-------|
| Parse Success Rate | {datetime_results.get('Job OFF Time', {}).get('success_rate', 'N/A')}% |
| Original Nulls | {datetime_results.get('Job OFF Time', {}).get('original_nulls', 'N/A'):,} |
| Conversion Failures | {datetime_results.get('Job OFF Time', {}).get('conversion_failures', 'N/A'):,} |
| Date Range | {datetime_results.get('Job OFF Time', {}).get('min', 'N/A')} to {datetime_results.get('Job OFF Time', {}).get('max', 'N/A')} |

### Job ON Time
| Metric | Value |
|--------|-------|
| Parse Success Rate | {datetime_results.get('Job ON Time', {}).get('success_rate', 'N/A')}% |
| Original Nulls | {datetime_results.get('Job ON Time', {}).get('original_nulls', 'N/A'):,} |
| Conversion Failures | {datetime_results.get('Job ON Time', {}).get('conversion_failures', 'N/A'):,} |
| Date Range | {datetime_results.get('Job ON Time', {}).get('min', 'N/A')} to {datetime_results.get('Job ON Time', {}).get('max', 'N/A')} |

### Duration Validation (Calculated vs Reported)
"""
    
    if 'duration_validation' in datetime_results:
        dv = datetime_results['duration_validation']
        report += f"""| Metric | Value |
|--------|-------|
| Records with Both Values | {dv['records_with_both']:,} |
| Exact Matches | {dv['exact_matches']:,} |
| Within 1 Minute | {dv['within_1_min']:,} ({dv['match_rate_1min']}%) |
| Within 5 Minutes | {dv['within_5_min']:,} |
"""
    
    report += f"""
---

## 5. Data Quality Score Breakdown

| Criterion | Weight | Score |
|-----------|--------|-------|
| Critical Column Completeness | High | Weighted by column |
| Substation Linkage | High | {linkage_results['match_rate']}% |
| Datetime Parsing | Medium | {datetime_results.get('Job OFF Time', {}).get('success_rate', 0)}% |
| Overall Completeness | Low | Dataset averages |

**OVERALL QUALITY SCORE: {quality_score}%**

---

## 6. Recommendations

### Immediate Actions
1. {'✓ Linkage rate meets 90% target' if linkage_results['match_rate'] >= 90 else '⚠ Investigate unmatched station codes: ' + str(linkage_results['unmatched_codes']) + ' codes not found in Substation.csv'}
2. {'✓ Datetime parsing successful' if datetime_results.get('Job OFF Time', {}).get('success_rate', 0) >= 95 else '⚠ Review datetime parsing failures'}

### Data Quality Issues to Address
"""
    
    high_missing = incidents_missing[incidents_missing['Missing %'] > 20]
    if len(high_missing) > 0:
        for _, row in high_missing.iterrows():
            report += f"- Column `{row['Column']}` has {row['Missing %']}% missing values\n"
    else:
        report += "- No critical missing value issues identified\n"
    
    report += f"""
---

## 7. GO/NO-GO Assessment

| Check | Result | Status |
|-------|--------|--------|
| All files load successfully | Yes | ✓ PASS |
| Missing values documented | Yes | ✓ PASS |
| Linkage rate ≥90% | {linkage_results['match_rate']}% | {'✓ PASS' if linkage_results['match_rate'] >= 90 else '⚠ BELOW TARGET'} |
| Datetime parsed | {datetime_results.get('Job OFF Time', {}).get('success_rate', 0)}% success | {'✓ PASS' if datetime_results.get('Job OFF Time', {}).get('success_rate', 0) >= 95 else '⚠ CHECK'} |

**VERDICT**: {'✓ GO - Proceed to subsequent beads' if quality_score >= 80 and linkage_results['match_rate'] >= 85 else '⚠ PROCEED WITH CAUTION' if quality_score >= 70 else '✗ NO-GO - Address data quality issues first'}

---

*Generated by bd-01 Data Audit Script*
"""
    
    return report

def save_quality_summary(incidents_missing, substations_missing, lines_missing,
                         linkage_results, datetime_results, quality_score, output_path):
    """Save data quality summary to CSV."""
    summary_rows = []
    
    for _, row in incidents_missing.iterrows():
        summary_rows.append({
            'Dataset': 'Incidents',
            'Column': row['Column'],
            'Data Type': row['Data Type'],
            'Missing Count': row['Missing Count'],
            'Missing Pct': row['Missing %'],
            'Non-Null Count': row['Non-Null Count']
        })
    
    for _, row in substations_missing.iterrows():
        summary_rows.append({
            'Dataset': 'Substations',
            'Column': row['Column'],
            'Data Type': row['Data Type'],
            'Missing Count': row['Missing Count'],
            'Missing Pct': row['Missing %'],
            'Non-Null Count': row['Non-Null Count']
        })
    
    for _, row in lines_missing.iterrows():
        summary_rows.append({
            'Dataset': 'Lines',
            'Column': row['Column'],
            'Data Type': row['Data Type'],
            'Missing Count': row['Missing Count'],
            'Missing Pct': row['Missing %'],
            'Non-Null Count': row['Non-Null Count']
        })
    
    df = pd.DataFrame(summary_rows)
    df.to_csv(output_path, index=False)
    print(f"Saved quality summary to: {output_path}")
    return df

def main():
    print("=" * 60)
    print("Data Audit - bd-01: Power Grid Resilience Analysis")
    print("=" * 60)
    print()
    
    incidents, substations, lines = load_datasets()
    print()
    
    print("Analyzing missing values...")
    incidents_missing = analyze_missing_values(incidents, 'Incidents')
    substations_missing = analyze_missing_values(substations, 'Substations')
    lines_missing = analyze_missing_values(lines, 'Lines')
    print(f"  Incidents: {len(incidents_missing)} columns analyzed")
    print(f"  Substations: {len(substations_missing)} columns analyzed")
    print(f"  Lines: {len(lines_missing)} columns analyzed")
    print()
    
    print("Validating substation linkage...")
    linkage_results = validate_substation_linkage(incidents, substations)
    print(f"  Match rate: {linkage_results['match_rate']}%")
    print(f"  Matched: {linkage_results['matched_incidents']:,} / {linkage_results['incidents_with_station_code']:,}")
    print()
    
    print("Validating datetime columns...")
    datetime_results = validate_datetime_columns(incidents)
    for col, results in datetime_results.items():
        if isinstance(results, dict) and 'success_rate' in results:
            print(f"  {col}: {results['success_rate']}% parsed successfully")
    print()
    
    print("Calculating quality score...")
    quality_score = calculate_quality_score(
        incidents_missing, substations_missing, lines_missing,
        linkage_results, datetime_results
    )
    print(f"  Overall Quality Score: {quality_score}%")
    print()
    
    print("Generating audit report...")
    report = generate_audit_report(
        incidents, substations, lines,
        incidents_missing, substations_missing, lines_missing,
        linkage_results, datetime_results, quality_score
    )
    
    report_path = '/Users/anhle/Resilience/EDA/history/phase1/audit_report.md'
    with open(report_path, 'w') as f:
        f.write(report)
    print(f"  Saved report to: {report_path}")
    
    quality_csv_path = os.path.join(OUTPUT_DIR, 'data', 'data_quality_summary.csv')
    save_quality_summary(
        incidents_missing, substations_missing, lines_missing,
        linkage_results, datetime_results, quality_score, quality_csv_path
    )
    
    print()
    print("=" * 60)
    print("AUDIT COMPLETE")
    print("=" * 60)
    print(f"Quality Score: {quality_score}%")
    print(f"Linkage Match Rate: {linkage_results['match_rate']}%")
    print(f"Verdict: {'GO' if quality_score >= 80 and linkage_results['match_rate'] >= 85 else 'PROCEED WITH CAUTION' if quality_score >= 70 else 'NO-GO'}")
    
    return {
        'quality_score': quality_score,
        'linkage_rate': linkage_results['match_rate'],
        'datetime_success': datetime_results.get('Job OFF Time', {}).get('success_rate', 0),
        'incidents_rows': len(incidents),
        'substations_rows': len(substations),
        'lines_rows': len(lines)
    }

if __name__ == '__main__':
    results = main()
