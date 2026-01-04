#!/usr/bin/env python3
"""
Reliability Indices Analysis Script for Power Grid Resilience
bd-05: SAIDI, SAIFI, CAIDI, ASAI Calculation at Multiple Levels

Agent: RedStone | Track 3 (SPATIAL + RELIABILITY)
"""

import sys
sys.path.insert(0, '/Users/anhle/Resilience/EDA')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

from config import (
    INCIDENTS_FILE, OUTPUT_DIR, FIGURE_DIR, RELIABILITY_RESULTS,
    INCIDENT_COLS, RELIABILITY_TARGETS, FIGURE_DPI, DEFAULT_FIGSIZE, PLOT_SETTINGS
)
import os

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('viridis')


MINUTES_PER_YEAR = 8760 * 60


def load_data():
    """Load incidents data."""
    print("Loading incidents data...")
    
    incidents = pd.read_excel(INCIDENTS_FILE,
                              sheet_name='2015-2021 Incidents wStorm&Caus',
                              header=1)
    print(f"  Incidents: {incidents.shape[0]:,} rows × {incidents.shape[1]} columns")
    
    incidents['Job OFF Time'] = pd.to_datetime(incidents['Job OFF Time'], errors='coerce')
    incidents['Job ON Time'] = pd.to_datetime(incidents['Job ON Time'], errors='coerce')
    incidents['Year'] = incidents['Job OFF Time'].dt.year
    
    return incidents


def analyze_reliability_data_quality(incidents):
    """Analyze quality of reliability-related columns."""
    print("\nAnalyzing reliability data quality...")
    
    reliability_cols = {
        'cmi': 'CMI',
        'customers': 'Custs Affected',
        'duration': 'Job Duration Mins',
        'saidi': 'Job SAIDI',
        'saifi': 'Job SAIFI',
        'caidi': 'Job CAIDI',
        'asai': 'Job ASAI',
        'system_premises': 'Total System Premises',
        'region_premises': 'Total Region Premises',
        'area_premises': 'Total Area Premises',
        'substation_premises': 'Total Subst Premises',
        'feeder_premises': 'Total Feeder Premises'
    }
    
    quality_stats = {}
    for key, col in reliability_cols.items():
        if col in incidents.columns:
            total = len(incidents)
            non_null = incidents[col].notna().sum()
            quality_stats[key] = {
                'column': col,
                'total': total,
                'non_null': non_null,
                'null_pct': (total - non_null) / total * 100
            }
            print(f"  {key}: {non_null:,}/{total:,} ({(non_null/total)*100:.1f}% complete)")
    
    return quality_stats


def calculate_system_level_indices(incidents):
    """Calculate system-level reliability indices."""
    print("\nCalculating system-level reliability indices...")
    
    cmi_col = 'CMI'
    customers_col = 'Custs Affected'
    premises_col = 'Total System Premises'
    duration_col = 'Job Duration Mins'
    
    valid_incidents = incidents.dropna(subset=[cmi_col, customers_col])
    
    total_cmi = valid_incidents[cmi_col].sum()
    total_customers_affected = valid_incidents[customers_col].sum()
    total_interruptions = len(valid_incidents)
    
    if premises_col in incidents.columns:
        total_premises = incidents[premises_col].dropna().iloc[0] if incidents[premises_col].notna().any() else None
    else:
        total_premises = None
    
    if total_premises and total_premises > 0:
        saidi = total_cmi / total_premises
        saifi = total_customers_affected / total_premises
    else:
        avg_customers = valid_incidents[customers_col].mean()
        estimated_premises = total_customers_affected / 7 * 365
        total_premises = estimated_premises
        saidi = total_cmi / total_premises if total_premises > 0 else None
        saifi = total_customers_affected / total_premises if total_premises > 0 else None
    
    caidi = saidi / saifi if saifi and saifi > 0 else None
    
    asai = 1 - (saidi / MINUTES_PER_YEAR) if saidi else None
    
    years_in_data = incidents['Year'].nunique()
    saidi_annual = saidi / years_in_data if saidi and years_in_data > 0 else saidi
    saifi_annual = saifi / years_in_data if saifi and years_in_data > 0 else saifi
    
    results = {
        'level': 'system',
        'name': 'SYSTEM',
        'total_cmi': total_cmi,
        'total_customers_affected': total_customers_affected,
        'total_interruptions': total_interruptions,
        'total_premises': total_premises,
        'years_in_data': years_in_data,
        'saidi_total': saidi,
        'saidi_annual': saidi_annual,
        'saifi_total': saifi,
        'saifi_annual': saifi_annual,
        'caidi': caidi,
        'asai': asai,
        'saidi_target': RELIABILITY_TARGETS['saidi_annual'],
        'saifi_target': RELIABILITY_TARGETS['saifi_annual'],
        'asai_target': RELIABILITY_TARGETS['asai_min'],
        'saidi_status': 'PASS' if saidi_annual and saidi_annual < RELIABILITY_TARGETS['saidi_annual'] else 'FAIL',
        'saifi_status': 'PASS' if saifi_annual and saifi_annual < RELIABILITY_TARGETS['saifi_annual'] else 'FAIL',
        'asai_status': 'PASS' if asai and asai > RELIABILITY_TARGETS['asai_min'] else 'FAIL'
    }
    
    print(f"  Total CMI: {total_cmi:,.0f}")
    print(f"  Total Customers Affected: {total_customers_affected:,.0f}")
    print(f"  SAIDI (annual): {saidi_annual:.2f} min (target: <{RELIABILITY_TARGETS['saidi_annual']})")
    print(f"  SAIFI (annual): {saifi_annual:.4f} (target: <{RELIABILITY_TARGETS['saifi_annual']})")
    print(f"  CAIDI: {caidi:.2f} min" if caidi else "  CAIDI: N/A")
    print(f"  ASAI: {asai:.6f} (target: >{RELIABILITY_TARGETS['asai_min']})" if asai else "  ASAI: N/A")
    
    return results


def calculate_aggregated_indices(incidents, group_col, level_name, premises_col=None):
    """Calculate reliability indices at aggregated level (region, area, substation, feeder)."""
    print(f"\nCalculating {level_name}-level reliability indices...")
    
    cmi_col = 'CMI'
    customers_col = 'Custs Affected'
    
    valid_incidents = incidents.dropna(subset=[group_col, cmi_col, customers_col])
    
    years_in_data = incidents['Year'].nunique()
    
    agg_stats = valid_incidents.groupby(group_col).agg({
        cmi_col: 'sum',
        customers_col: 'sum',
        'Job Display ID': 'count',
        'Job Duration Mins': ['sum', 'mean']
    })
    agg_stats.columns = ['total_cmi', 'total_customers_affected', 'total_interruptions',
                         'total_duration', 'avg_duration']
    agg_stats = agg_stats.reset_index()
    agg_stats = agg_stats.rename(columns={group_col: 'name'})
    
    if premises_col and premises_col in incidents.columns:
        premises_by_group = incidents.dropna(subset=[group_col, premises_col]).groupby(group_col)[premises_col].first()
        agg_stats = agg_stats.merge(
            premises_by_group.reset_index().rename(columns={group_col: 'name', premises_col: 'total_premises'}),
            on='name', how='left'
        )
    else:
        agg_stats['total_premises'] = agg_stats['total_customers_affected'] / 7 * 365
    
    agg_stats['saidi_total'] = agg_stats['total_cmi'] / agg_stats['total_premises']
    agg_stats['saidi_annual'] = agg_stats['saidi_total'] / years_in_data
    agg_stats['saifi_total'] = agg_stats['total_customers_affected'] / agg_stats['total_premises']
    agg_stats['saifi_annual'] = agg_stats['saifi_total'] / years_in_data
    agg_stats['caidi'] = agg_stats['saidi_total'] / agg_stats['saifi_total']
    agg_stats['asai'] = 1 - (agg_stats['saidi_annual'] / MINUTES_PER_YEAR)
    
    agg_stats['level'] = level_name
    agg_stats['years_in_data'] = years_in_data
    
    agg_stats['saidi_target'] = RELIABILITY_TARGETS['saidi_annual']
    agg_stats['saifi_target'] = RELIABILITY_TARGETS['saifi_annual']
    agg_stats['asai_target'] = RELIABILITY_TARGETS['asai_min']
    
    agg_stats['saidi_status'] = agg_stats['saidi_annual'].apply(
        lambda x: 'PASS' if pd.notna(x) and x < RELIABILITY_TARGETS['saidi_annual'] else 'FAIL'
    )
    agg_stats['saifi_status'] = agg_stats['saifi_annual'].apply(
        lambda x: 'PASS' if pd.notna(x) and x < RELIABILITY_TARGETS['saifi_annual'] else 'FAIL'
    )
    agg_stats['asai_status'] = agg_stats['asai'].apply(
        lambda x: 'PASS' if pd.notna(x) and x > RELIABILITY_TARGETS['asai_min'] else 'FAIL'
    )
    
    print(f"  {level_name.title()}s analyzed: {len(agg_stats)}")
    print(f"  SAIDI PASS rate: {(agg_stats['saidi_status'] == 'PASS').sum()}/{len(agg_stats)} ({(agg_stats['saidi_status'] == 'PASS').mean()*100:.1f}%)")
    
    return agg_stats


def identify_worst_performers(reliability_df, metric='saidi_annual', bottom_pct=0.10):
    """Identify bottom 10% performers by given metric."""
    print(f"\nIdentifying worst performers (bottom {int(bottom_pct*100)}% by {metric})...")
    
    valid_df = reliability_df.dropna(subset=[metric])
    
    n_worst = max(1, int(len(valid_df) * bottom_pct))
    worst = valid_df.nlargest(n_worst, metric)
    
    print(f"  Bottom {n_worst} performers identified")
    if len(worst) > 0:
        print(f"  Worst: {worst.iloc[0]['name']} ({metric}={worst.iloc[0][metric]:.2f})")
    
    return worst


def analyze_exclusions(incidents):
    """Analyze impact of CMI Category exclusions and Major Storm Events."""
    print("\nAnalyzing exclusion impacts...")
    
    cmi_col = 'CMI'
    cmi_category_col = 'CMI Category'
    storm_col = 'Major Storm Event  Y (Yes) or N (No)'
    exclude_col = 'Exclude CMI?'
    
    results = {}
    
    total_cmi = incidents[cmi_col].sum()
    total_incidents = len(incidents)
    
    if cmi_category_col in incidents.columns:
        category_stats = incidents.groupby(cmi_category_col).agg({
            cmi_col: 'sum',
            'Job Display ID': 'count'
        })
        category_stats.columns = ['total_cmi', 'incident_count']
        category_stats['cmi_pct'] = category_stats['total_cmi'] / total_cmi * 100
        category_stats['incident_pct'] = category_stats['incident_count'] / total_incidents * 100
        results['by_category'] = category_stats
        print(f"  CMI Categories:")
        for cat, row in category_stats.iterrows():
            print(f"    {cat}: {row['total_cmi']:,.0f} CMI ({row['cmi_pct']:.1f}%), {row['incident_count']:,} incidents")
    
    if storm_col in incidents.columns:
        storm_stats = incidents.groupby(storm_col).agg({
            cmi_col: 'sum',
            'Job Display ID': 'count'
        })
        storm_stats.columns = ['total_cmi', 'incident_count']
        storm_stats['cmi_pct'] = storm_stats['total_cmi'] / total_cmi * 100
        results['by_storm'] = storm_stats
        print(f"  Major Storm Events:")
        for storm, row in storm_stats.iterrows():
            print(f"    {storm}: {row['total_cmi']:,.0f} CMI ({row['cmi_pct']:.1f}%), {row['incident_count']:,} incidents")
    
    if exclude_col in incidents.columns:
        exclude_stats = incidents.groupby(exclude_col).agg({
            cmi_col: 'sum',
            'Job Display ID': 'count'
        })
        exclude_stats.columns = ['total_cmi', 'incident_count']
        exclude_stats['cmi_pct'] = exclude_stats['total_cmi'] / total_cmi * 100
        results['by_exclusion'] = exclude_stats
        print(f"  CMI Exclusion Flag:")
        for excl, row in exclude_stats.iterrows():
            print(f"    {excl}: {row['total_cmi']:,.0f} CMI ({row['cmi_pct']:.1f}%), {row['incident_count']:,} incidents")
    
    return results


def calculate_annual_trends(incidents):
    """Calculate reliability trends by year."""
    print("\nCalculating annual reliability trends...")
    
    cmi_col = 'CMI'
    customers_col = 'Custs Affected'
    premises_col = 'Total System Premises'
    
    annual_stats = incidents.groupby('Year').agg({
        cmi_col: 'sum',
        customers_col: 'sum',
        'Job Display ID': 'count',
        'Job Duration Mins': 'mean'
    })
    annual_stats.columns = ['total_cmi', 'total_customers_affected', 'total_interruptions', 'avg_duration']
    
    if premises_col in incidents.columns:
        premises_by_year = incidents.groupby('Year')[premises_col].first()
        annual_stats = annual_stats.join(premises_by_year.rename('total_premises'))
    else:
        annual_stats['total_premises'] = annual_stats['total_customers_affected'] / 7 * 365
    
    annual_stats['saidi'] = annual_stats['total_cmi'] / annual_stats['total_premises']
    annual_stats['saifi'] = annual_stats['total_customers_affected'] / annual_stats['total_premises']
    annual_stats['caidi'] = annual_stats['saidi'] / annual_stats['saifi']
    annual_stats['asai'] = 1 - (annual_stats['saidi'] / MINUTES_PER_YEAR)
    
    annual_stats = annual_stats.reset_index()
    
    print(f"  Years: {annual_stats['Year'].min()} - {annual_stats['Year'].max()}")
    print(f"  SAIDI range: {annual_stats['saidi'].min():.2f} - {annual_stats['saidi'].max():.2f}")
    print(f"  SAIFI range: {annual_stats['saifi'].min():.4f} - {annual_stats['saifi'].max():.4f}")
    
    return annual_stats


def plot_saidi_by_region(region_stats, output_path):
    """Plot SAIDI by region."""
    print("\nPlotting SAIDI by region...")
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    top_regions = region_stats.nlargest(15, 'saidi_annual')
    
    ax = axes[0]
    colors = ['red' if s == 'FAIL' else 'green' for s in top_regions['saidi_status']]
    ax.barh(range(len(top_regions)), top_regions['saidi_annual'], color=colors, alpha=0.7)
    ax.axvline(x=RELIABILITY_TARGETS['saidi_annual'], color='red', linestyle='--', label=f"Target: {RELIABILITY_TARGETS['saidi_annual']} min")
    ax.set_yticks(range(len(top_regions)))
    ax.set_yticklabels(top_regions['name'], fontsize=9)
    ax.set_xlabel('SAIDI (minutes per year)', fontsize=PLOT_SETTINGS['label_size'])
    ax.set_title('SAIDI by Region (Top 15)', fontsize=PLOT_SETTINGS['title_size'])
    ax.legend(loc='lower right')
    ax.invert_yaxis()
    
    ax = axes[1]
    top_saifi = region_stats.nlargest(15, 'saifi_annual')
    colors = ['red' if s == 'FAIL' else 'green' for s in top_saifi['saifi_status']]
    ax.barh(range(len(top_saifi)), top_saifi['saifi_annual'], color=colors, alpha=0.7)
    ax.axvline(x=RELIABILITY_TARGETS['saifi_annual'], color='red', linestyle='--', label=f"Target: {RELIABILITY_TARGETS['saifi_annual']}")
    ax.set_yticks(range(len(top_saifi)))
    ax.set_yticklabels(top_saifi['name'], fontsize=9)
    ax.set_xlabel('SAIFI (interruptions per year)', fontsize=PLOT_SETTINGS['label_size'])
    ax.set_title('SAIFI by Region (Top 15)', fontsize=PLOT_SETTINGS['title_size'])
    ax.legend(loc='lower right')
    ax.invert_yaxis()
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  Saved: {output_path}")


def plot_worst_performers(substation_stats, output_path):
    """Plot worst performing substations."""
    print("\nPlotting worst performers...")
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    worst_saidi = substation_stats.nlargest(10, 'saidi_annual')
    ax = axes[0, 0]
    ax.barh(range(len(worst_saidi)), worst_saidi['saidi_annual'], color='firebrick')
    ax.axvline(x=RELIABILITY_TARGETS['saidi_annual'], color='black', linestyle='--', alpha=0.5)
    ax.set_yticks(range(len(worst_saidi)))
    labels = [str(n)[:30] + '...' if len(str(n)) > 30 else str(n) for n in worst_saidi['name']]
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel('SAIDI (minutes)')
    ax.set_title('Bottom 10 Substations by SAIDI')
    ax.invert_yaxis()
    
    worst_saifi = substation_stats.nlargest(10, 'saifi_annual')
    ax = axes[0, 1]
    ax.barh(range(len(worst_saifi)), worst_saifi['saifi_annual'], color='darkorange')
    ax.axvline(x=RELIABILITY_TARGETS['saifi_annual'], color='black', linestyle='--', alpha=0.5)
    ax.set_yticks(range(len(worst_saifi)))
    labels = [str(n)[:30] + '...' if len(str(n)) > 30 else str(n) for n in worst_saifi['name']]
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel('SAIFI (interruptions)')
    ax.set_title('Bottom 10 Substations by SAIFI')
    ax.invert_yaxis()
    
    worst_caidi = substation_stats.dropna(subset=['caidi']).nlargest(10, 'caidi')
    ax = axes[1, 0]
    ax.barh(range(len(worst_caidi)), worst_caidi['caidi'], color='purple')
    ax.axvline(x=RELIABILITY_TARGETS['caidi_max'], color='black', linestyle='--', alpha=0.5)
    ax.set_yticks(range(len(worst_caidi)))
    labels = [str(n)[:30] + '...' if len(str(n)) > 30 else str(n) for n in worst_caidi['name']]
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel('CAIDI (minutes)')
    ax.set_title('Bottom 10 Substations by CAIDI')
    ax.invert_yaxis()
    
    worst_cmi = substation_stats.nlargest(10, 'total_cmi')
    ax = axes[1, 1]
    ax.barh(range(len(worst_cmi)), worst_cmi['total_cmi'] / 1e6, color='teal')
    ax.set_yticks(range(len(worst_cmi)))
    labels = [str(n)[:30] + '...' if len(str(n)) > 30 else str(n) for n in worst_cmi['name']]
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel('Total CMI (millions)')
    ax.set_title('Bottom 10 Substations by Total CMI')
    ax.invert_yaxis()
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  Saved: {output_path}")


def plot_reliability_trends(annual_stats, output_path):
    """Plot reliability trends over time."""
    print("\nPlotting reliability trends...")
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    ax = axes[0, 0]
    ax.plot(annual_stats['Year'], annual_stats['saidi'], 'o-', color='steelblue', linewidth=2, markersize=8)
    ax.axhline(y=RELIABILITY_TARGETS['saidi_annual'], color='red', linestyle='--', label=f"Target: {RELIABILITY_TARGETS['saidi_annual']} min")
    ax.set_xlabel('Year')
    ax.set_ylabel('SAIDI (minutes)')
    ax.set_title('Annual SAIDI Trend')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    ax = axes[0, 1]
    ax.plot(annual_stats['Year'], annual_stats['saifi'], 'o-', color='coral', linewidth=2, markersize=8)
    ax.axhline(y=RELIABILITY_TARGETS['saifi_annual'], color='red', linestyle='--', label=f"Target: {RELIABILITY_TARGETS['saifi_annual']}")
    ax.set_xlabel('Year')
    ax.set_ylabel('SAIFI (interruptions)')
    ax.set_title('Annual SAIFI Trend')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    ax = axes[1, 0]
    ax.plot(annual_stats['Year'], annual_stats['caidi'], 'o-', color='seagreen', linewidth=2, markersize=8)
    ax.axhline(y=RELIABILITY_TARGETS['caidi_max'], color='red', linestyle='--', label=f"Target Max: {RELIABILITY_TARGETS['caidi_max']} min")
    ax.set_xlabel('Year')
    ax.set_ylabel('CAIDI (minutes)')
    ax.set_title('Annual CAIDI Trend')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    ax = axes[1, 1]
    ax.plot(annual_stats['Year'], annual_stats['total_interruptions'], 'o-', color='purple', linewidth=2, markersize=8)
    ax.set_xlabel('Year')
    ax.set_ylabel('Total Interruptions')
    ax.set_title('Annual Interruption Count')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  Saved: {output_path}")


def main():
    print("=" * 60)
    print("Reliability Indices Analysis - bd-05")
    print("Agent: RedStone | Track 3 (SPATIAL + RELIABILITY)")
    print("=" * 60)
    print()
    
    os.makedirs(os.path.join(FIGURE_DIR, 'static'), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, 'data'), exist_ok=True)
    
    incidents = load_data()
    
    quality_stats = analyze_reliability_data_quality(incidents)
    
    system_results = calculate_system_level_indices(incidents)
    
    region_stats = calculate_aggregated_indices(
        incidents, 'Job Region', 'region', 'Total Region Premises'
    )
    
    area_stats = calculate_aggregated_indices(
        incidents, 'Job Area (DISTRICT)', 'area', 'Total Area Premises'
    )
    
    substation_stats = calculate_aggregated_indices(
        incidents, 'Job Substation', 'substation', 'Total Subst Premises'
    )
    
    feeder_stats = calculate_aggregated_indices(
        incidents, 'Job Feeder', 'feeder', 'Total Feeder Premises'
    )
    
    worst_saidi = identify_worst_performers(substation_stats, 'saidi_annual')
    worst_saifi = identify_worst_performers(substation_stats, 'saifi_annual')
    worst_caidi = identify_worst_performers(substation_stats, 'caidi')
    
    exclusion_results = analyze_exclusions(incidents)
    
    annual_trends = calculate_annual_trends(incidents)
    
    print("\n" + "=" * 60)
    print("Generating Visualizations")
    print("=" * 60)
    
    plot_saidi_by_region(
        region_stats,
        os.path.join(FIGURE_DIR, 'static', 'saidi_by_region.png')
    )
    
    plot_worst_performers(
        substation_stats,
        os.path.join(FIGURE_DIR, 'static', 'worst_performers.png')
    )
    
    plot_reliability_trends(
        annual_trends,
        os.path.join(FIGURE_DIR, 'static', 'reliability_trends.png')
    )
    
    print("\n" + "=" * 60)
    print("Saving Results")
    print("=" * 60)
    
    system_df = pd.DataFrame([system_results])
    
    all_results = pd.concat([
        system_df,
        region_stats,
        area_stats,
        substation_stats,
        feeder_stats
    ], ignore_index=True)
    
    all_results.to_csv(RELIABILITY_RESULTS, index=False)
    print(f"  Saved: {RELIABILITY_RESULTS}")
    
    worst_performers_df = pd.concat([
        worst_saidi.assign(worst_by='saidi'),
        worst_saifi.assign(worst_by='saifi'),
        worst_caidi.assign(worst_by='caidi')
    ])
    worst_performers_df.to_csv(os.path.join(OUTPUT_DIR, 'data', 'worst_performers.csv'), index=False)
    print(f"  Saved: worst_performers.csv")
    
    annual_trends.to_csv(os.path.join(OUTPUT_DIR, 'data', 'annual_reliability_trends.csv'), index=False)
    print(f"  Saved: annual_reliability_trends.csv")
    
    print("\n" + "=" * 60)
    print("RELIABILITY ANALYSIS COMPLETE - bd-05")
    print("=" * 60)
    
    print(f"\n=== SYSTEM-LEVEL RELIABILITY INDICES ===")
    print(f"  SAIDI (annual): {system_results['saidi_annual']:.2f} min")
    print(f"    Target: <{RELIABILITY_TARGETS['saidi_annual']} min | Status: {system_results['saidi_status']}")
    print(f"  SAIFI (annual): {system_results['saifi_annual']:.4f}")
    print(f"    Target: <{RELIABILITY_TARGETS['saifi_annual']} | Status: {system_results['saifi_status']}")
    print(f"  CAIDI: {system_results['caidi']:.2f} min")
    print(f"  ASAI: {system_results['asai']:.6f}")
    print(f"    Target: >{RELIABILITY_TARGETS['asai_min']} | Status: {system_results['asai_status']}")
    
    print(f"\n=== TOP 5 WORST SUBSTATIONS BY SAIDI ===")
    for i, (_, row) in enumerate(worst_saidi.head(5).iterrows(), 1):
        print(f"  {i}. {row['name']}")
        print(f"     SAIDI: {row['saidi_annual']:.2f} min | CMI: {row['total_cmi']:,.0f}")
    
    print(f"\n=== AGGREGATION SUMMARY ===")
    print(f"  Regions: {len(region_stats)} | SAIDI PASS: {(region_stats['saidi_status'] == 'PASS').sum()}")
    print(f"  Areas: {len(area_stats)} | SAIDI PASS: {(area_stats['saidi_status'] == 'PASS').sum()}")
    print(f"  Substations: {len(substation_stats)} | SAIDI PASS: {(substation_stats['saidi_status'] == 'PASS').sum()}")
    print(f"  Feeders: {len(feeder_stats)} | SAIDI PASS: {(feeder_stats['saidi_status'] == 'PASS').sum()}")
    
    return {
        'system': system_results,
        'region_count': len(region_stats),
        'substation_count': len(substation_stats),
        'feeder_count': len(feeder_stats),
        'worst_saidi_top5': worst_saidi.head(5)[['name', 'saidi_annual', 'total_cmi']].to_dict('records')
    }


if __name__ == '__main__':
    results = main()
