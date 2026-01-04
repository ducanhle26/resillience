"""
Causality & Pattern Mining Analysis for Power Grid Resilience (bd-03)
Agent: GreenHill | Track 2: PATTERN DISCOVERY

Analyzes causality and failure patterns:
1. Cause Pareto (top causes by frequency and CMI)
2. Equipment failure rates by type
3. OGE Causes distribution
4. Sequential patterns (Cause A → Cause B within 7 days)
5. MTBF/MTTR per substation
"""

import sys
sys.path.insert(0, '/Users/anhle/Resilience/EDA')
from config import *

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict
from datetime import timedelta
import warnings
warnings.filterwarnings('ignore')

# Set plotting style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette(COLOR_PALETTE)


def load_incidents():
    """Load and preprocess incidents data."""
    print("Loading incidents data...")
    df = pd.read_excel(INCIDENTS_FILE, sheet_name=INCIDENTS_SHEET, header=INCIDENTS_HEADER_ROW)
    
    # Parse datetime
    df['Job OFF Time'] = pd.to_datetime(df[INCIDENT_COLS['off_time']], errors='coerce')
    df['Job ON Time'] = pd.to_datetime(df[INCIDENT_COLS['on_time']], errors='coerce')
    
    # Clean numeric columns
    df['Duration_Mins'] = pd.to_numeric(df[INCIDENT_COLS['duration']], errors='coerce')
    df['Customers'] = pd.to_numeric(df[INCIDENT_COLS['customers']], errors='coerce')
    df['CMI'] = pd.to_numeric(df[INCIDENT_COLS['cmi']], errors='coerce')
    
    # Clean text columns
    df['Cause_Desc'] = df[INCIDENT_COLS['cause_desc']].fillna('UNKNOWN').astype(str).str.strip().str.upper()
    df['Equip_Desc'] = df[INCIDENT_COLS['equip_desc']].fillna('UNKNOWN').astype(str).str.strip().str.upper()
    df['Device_Type'] = df[INCIDENT_COLS['device_type']].fillna('UNKNOWN').astype(str).str.strip().str.upper()
    df['OGE_Causes'] = df[INCIDENT_COLS['oge_causes']].fillna('UNKNOWN').astype(str).str.strip().str.upper()
    df['Substation'] = df[INCIDENT_COLS['substation']].fillna('UNKNOWN').astype(str).str.strip()
    
    print(f"Loaded {len(df):,} incidents")
    return df


def cause_pareto_analysis(df):
    """Analyze top causes by frequency and CMI contribution."""
    print("\n1. Cause Pareto Analysis...")
    
    # Group by cause
    cause_stats = df.groupby('Cause_Desc').agg({
        INCIDENT_COLS['id']: 'count',
        'CMI': 'sum',
        'Duration_Mins': 'mean',
        'Customers': 'sum'
    }).reset_index()
    cause_stats.columns = ['Cause', 'Frequency', 'Total_CMI', 'Avg_Duration', 'Total_Customers']
    
    # Sort by frequency
    cause_stats = cause_stats.sort_values('Frequency', ascending=False)
    cause_stats['Freq_Cumulative_Pct'] = cause_stats['Frequency'].cumsum() / cause_stats['Frequency'].sum() * 100
    
    # Sort by CMI
    cause_stats_cmi = cause_stats.sort_values('Total_CMI', ascending=False)
    cause_stats_cmi['CMI_Cumulative_Pct'] = cause_stats_cmi['Total_CMI'].cumsum() / cause_stats_cmi['Total_CMI'].sum() * 100
    
    # Take top 20 for plotting
    top_n = 20
    top_freq = cause_stats.head(top_n).copy()
    top_cmi = cause_stats_cmi.head(top_n).copy()
    
    # Plot Pareto charts
    fig, axes = plt.subplots(2, 1, figsize=(14, 12))
    
    # By Frequency
    ax1 = axes[0]
    ax1_twin = ax1.twinx()
    
    bars1 = ax1.bar(range(len(top_freq)), top_freq['Frequency'], color='steelblue', alpha=0.7, edgecolor='white')
    line1 = ax1_twin.plot(range(len(top_freq)), top_freq['Freq_Cumulative_Pct'], 'r-o', linewidth=2, markersize=4)
    ax1_twin.axhline(y=80, color='red', linestyle='--', alpha=0.5)
    
    ax1.set_ylabel('Frequency', color='steelblue')
    ax1_twin.set_ylabel('Cumulative %', color='red')
    ax1.set_title('Pareto Chart: Top 20 Causes by Frequency', fontsize=14, fontweight='bold')
    ax1.set_xticks(range(len(top_freq)))
    ax1.set_xticklabels(top_freq['Cause'].str[:25], rotation=45, ha='right', fontsize=8)
    ax1_twin.set_ylim(0, 105)
    
    # By CMI
    ax2 = axes[1]
    ax2_twin = ax2.twinx()
    
    bars2 = ax2.bar(range(len(top_cmi)), top_cmi['Total_CMI'], color='darkorange', alpha=0.7, edgecolor='white')
    line2 = ax2_twin.plot(range(len(top_cmi)), top_cmi['CMI_Cumulative_Pct'], 'r-o', linewidth=2, markersize=4)
    ax2_twin.axhline(y=80, color='red', linestyle='--', alpha=0.5)
    
    ax2.set_ylabel('Total CMI', color='darkorange')
    ax2_twin.set_ylabel('Cumulative %', color='red')
    ax2.set_title('Pareto Chart: Top 20 Causes by CMI Contribution', fontsize=14, fontweight='bold')
    ax2.set_xticks(range(len(top_cmi)))
    ax2.set_xticklabels(top_cmi['Cause'].str[:25], rotation=45, ha='right', fontsize=8)
    ax2_twin.set_ylim(0, 105)
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'pareto_causes.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    # Find 80% threshold
    causes_80_freq = cause_stats[cause_stats['Freq_Cumulative_Pct'] <= 80]
    causes_80_cmi = cause_stats_cmi[cause_stats_cmi['CMI_Cumulative_Pct'] <= 80]
    
    print(f"  - Total unique causes: {len(cause_stats)}")
    print(f"  - Causes for 80% of incidents: {len(causes_80_freq)}")
    print(f"  - Causes for 80% of CMI: {len(causes_80_cmi)}")
    print(f"\n  Top 10 Causes by Frequency:")
    for i, row in cause_stats.head(10).iterrows():
        print(f"    {row['Cause'][:40]}: {row['Frequency']:,} ({row['Frequency']/len(df)*100:.1f}%)")
    
    return cause_stats, top_freq, top_cmi


def equipment_failure_analysis(df):
    """Analyze equipment failure rates."""
    print("\n2. Equipment Failure Analysis...")
    
    # Equipment type analysis
    equip_stats = df.groupby('Equip_Desc').agg({
        INCIDENT_COLS['id']: 'count',
        'CMI': 'sum',
        'Duration_Mins': ['mean', 'sum'],
        'Customers': 'sum'
    }).reset_index()
    equip_stats.columns = ['Equipment', 'Failure_Count', 'Total_CMI', 'Avg_Duration', 'Total_Duration', 'Total_Customers']
    equip_stats = equip_stats.sort_values('Failure_Count', ascending=False)
    
    # Device type analysis
    device_stats = df.groupby('Device_Type').agg({
        INCIDENT_COLS['id']: 'count',
        'CMI': 'sum',
        'Duration_Mins': 'mean',
        'Customers': 'sum'
    }).reset_index()
    device_stats.columns = ['Device', 'Failure_Count', 'Total_CMI', 'Avg_Duration', 'Total_Customers']
    device_stats = device_stats.sort_values('Failure_Count', ascending=False)
    
    # Plot
    fig, axes = plt.subplots(2, 1, figsize=(14, 12))
    
    # Top 15 equipment types
    top_equip = equip_stats.head(15)
    ax1 = axes[0]
    y_pos = range(len(top_equip))
    ax1.barh(y_pos, top_equip['Failure_Count'], color='steelblue', alpha=0.7, edgecolor='white')
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(top_equip['Equipment'].str[:35], fontsize=9)
    ax1.set_xlabel('Failure Count')
    ax1.set_title('Top 15 Equipment Types by Failure Count', fontsize=14, fontweight='bold')
    ax1.invert_yaxis()
    
    # Add CMI as secondary metric
    for i, (idx, row) in enumerate(top_equip.iterrows()):
        ax1.annotate(f"CMI: {row['Total_CMI']/1e6:.1f}M", 
                    xy=(row['Failure_Count'], i), 
                    xytext=(5, 0), textcoords='offset points',
                    fontsize=8, alpha=0.7)
    
    # Top 15 device types
    top_device = device_stats.head(15)
    ax2 = axes[1]
    y_pos = range(len(top_device))
    ax2.barh(y_pos, top_device['Failure_Count'], color='darkorange', alpha=0.7, edgecolor='white')
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(top_device['Device'].str[:35], fontsize=9)
    ax2.set_xlabel('Failure Count')
    ax2.set_title('Top 15 Device Types by Failure Count', fontsize=14, fontweight='bold')
    ax2.invert_yaxis()
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'equipment_failure_rates.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  - Unique equipment types: {len(equip_stats)}")
    print(f"  - Unique device types: {len(device_stats)}")
    print(f"\n  Top 5 Equipment by Failures:")
    for _, row in equip_stats.head(5).iterrows():
        print(f"    {row['Equipment'][:40]}: {row['Failure_Count']:,} failures, CMI={row['Total_CMI']/1e6:.2f}M")
    
    return equip_stats, device_stats


def oge_causes_analysis(df):
    """Analyze OGE Causes categories."""
    print("\n3. OGE Causes Category Analysis...")
    
    # Group by OGE Causes
    oge_stats = df.groupby('OGE_Causes').agg({
        INCIDENT_COLS['id']: 'count',
        'CMI': 'sum',
        'Duration_Mins': 'mean',
        'Customers': 'sum'
    }).reset_index()
    oge_stats.columns = ['Category', 'Count', 'Total_CMI', 'Avg_Duration', 'Total_Customers']
    oge_stats = oge_stats.sort_values('Count', ascending=False)
    oge_stats['Pct'] = oge_stats['Count'] / oge_stats['Count'].sum() * 100
    
    # Plot pie chart and bar chart
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Pie chart
    ax1 = axes[0]
    colors = plt.cm.Set3(np.linspace(0, 1, len(oge_stats)))
    explode = [0.02] * len(oge_stats)
    wedges, texts, autotexts = ax1.pie(oge_stats['Count'], labels=oge_stats['Category'], 
                                        autopct='%1.1f%%', colors=colors, explode=explode,
                                        textprops={'fontsize': 9})
    ax1.set_title('OGE Causes Distribution', fontsize=14, fontweight='bold')
    
    # Bar chart with CMI
    ax2 = axes[1]
    x = range(len(oge_stats))
    width = 0.35
    bars1 = ax2.bar([i - width/2 for i in x], oge_stats['Count'], width, 
                    label='Count', color='steelblue', alpha=0.7)
    ax2_twin = ax2.twinx()
    bars2 = ax2_twin.bar([i + width/2 for i in x], oge_stats['Total_CMI']/1e6, width, 
                         label='CMI (M)', color='darkorange', alpha=0.7)
    
    ax2.set_ylabel('Count', color='steelblue')
    ax2_twin.set_ylabel('Total CMI (Millions)', color='darkorange')
    ax2.set_xlabel('OGE Cause Category')
    ax2.set_title('OGE Causes: Count vs CMI', fontsize=14, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(oge_stats['Category'], rotation=45, ha='right', fontsize=9)
    ax2.legend(loc='upper left')
    ax2_twin.legend(loc='upper right')
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'oge_causes_distribution.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  OGE Cause Categories:")
    for _, row in oge_stats.iterrows():
        print(f"    {row['Category']}: {row['Count']:,} ({row['Pct']:.1f}%), CMI={row['Total_CMI']/1e6:.2f}M")
    
    return oge_stats


def sequential_pattern_analysis(df):
    """Build cause transition matrix for sequential patterns."""
    print("\n4. Sequential Pattern Analysis (Cause A → Cause B within 7 days)...")
    
    # Filter valid data
    valid = df[df['Job OFF Time'].notna() & (df['Substation'] != 'UNKNOWN')].copy()
    valid = valid.sort_values(['Substation', 'Job OFF Time'])
    
    # Build transition counts
    window_days = SEQUENTIAL_WINDOW_DAYS
    transitions = defaultdict(lambda: defaultdict(int))
    cause_counts = defaultdict(int)
    
    # Group by substation
    for substation, group in valid.groupby('Substation'):
        group = group.sort_values('Job OFF Time')
        times = group['Job OFF Time'].values
        causes = group['Cause_Desc'].values
        
        for i in range(len(group) - 1):
            cause_a = causes[i]
            cause_counts[cause_a] += 1
            
            # Look for following incidents within window
            for j in range(i + 1, len(group)):
                time_diff = (pd.Timestamp(times[j]) - pd.Timestamp(times[i])).days
                if time_diff > window_days:
                    break
                cause_b = causes[j]
                transitions[cause_a][cause_b] += 1
    
    # Get top causes for matrix
    top_causes = sorted(cause_counts.keys(), key=lambda x: cause_counts[x], reverse=True)[:15]
    
    # Build transition matrix
    matrix = np.zeros((len(top_causes), len(top_causes)))
    for i, cause_a in enumerate(top_causes):
        total_from_a = sum(transitions[cause_a].values())
        if total_from_a > 0:
            for j, cause_b in enumerate(top_causes):
                matrix[i, j] = transitions[cause_a][cause_b] / total_from_a * 100
    
    # Plot transition matrix
    fig, ax = plt.subplots(figsize=(14, 12))
    
    labels = [c[:20] for c in top_causes]
    im = ax.imshow(matrix, cmap='YlOrRd', aspect='auto')
    
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=9)
    ax.set_yticklabels(labels, fontsize=9)
    
    ax.set_xlabel('To Cause (within 7 days)', fontsize=12)
    ax.set_ylabel('From Cause', fontsize=12)
    ax.set_title('Cause Transition Matrix (% probability within 7 days at same substation)', 
                 fontsize=14, fontweight='bold')
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Transition Probability (%)')
    
    # Add text annotations for significant transitions
    for i in range(len(top_causes)):
        for j in range(len(top_causes)):
            if matrix[i, j] > 5:  # Only show if > 5%
                text = ax.text(j, i, f'{matrix[i, j]:.0f}', 
                              ha='center', va='center', color='black', fontsize=7)
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'cause_transition_matrix.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    # Find strongest transitions
    strong_transitions = []
    for i, cause_a in enumerate(top_causes):
        for j, cause_b in enumerate(top_causes):
            if matrix[i, j] > 5 and i != j:
                strong_transitions.append({
                    'From': cause_a,
                    'To': cause_b,
                    'Probability': matrix[i, j],
                    'Count': transitions[cause_a][cause_b]
                })
    
    strong_transitions = sorted(strong_transitions, key=lambda x: x['Probability'], reverse=True)
    
    print(f"  - Analyzed {len(valid):,} incidents across {valid['Substation'].nunique()} substations")
    print(f"  - Window: {window_days} days")
    print(f"\n  Top 5 Sequential Patterns:")
    for t in strong_transitions[:5]:
        print(f"    {t['From'][:25]} → {t['To'][:25]}: {t['Probability']:.1f}% ({t['Count']} occurrences)")
    
    return matrix, top_causes, strong_transitions


def mtbf_mttr_analysis(df):
    """Calculate MTBF (Mean Time Between Failures) and MTTR (Mean Time To Repair) per substation."""
    print("\n5. MTBF/MTTR Analysis per Substation...")
    
    # Filter valid data
    valid = df[df['Job OFF Time'].notna() & df['Job ON Time'].notna() & 
               (df['Substation'] != 'UNKNOWN')].copy()
    valid = valid.sort_values(['Substation', 'Job OFF Time'])
    
    # Calculate MTTR (repair time = duration)
    mttr_by_sub = valid.groupby('Substation')['Duration_Mins'].mean()
    
    # Calculate MTBF (time between failures)
    mtbf_list = []
    for substation, group in valid.groupby('Substation'):
        group = group.sort_values('Job OFF Time')
        if len(group) > 1:
            times = group['Job OFF Time'].values
            # Calculate gaps between consecutive failures
            gaps = []
            for i in range(1, len(times)):
                gap_mins = (pd.Timestamp(times[i]) - pd.Timestamp(times[i-1])).total_seconds() / 60
                if gap_mins > 0:
                    gaps.append(gap_mins)
            
            if gaps:
                mtbf_list.append({
                    'Substation': substation,
                    'MTBF_Mins': np.mean(gaps),
                    'MTBF_Hours': np.mean(gaps) / 60,
                    'MTBF_Days': np.mean(gaps) / 60 / 24,
                    'Failure_Count': len(group),
                    'MTTR_Mins': group['Duration_Mins'].mean()
                })
    
    mtbf_df = pd.DataFrame(mtbf_list)
    
    if len(mtbf_df) > 0:
        # Calculate availability: A = MTBF / (MTBF + MTTR)
        mtbf_df['Availability'] = mtbf_df['MTBF_Mins'] / (mtbf_df['MTBF_Mins'] + mtbf_df['MTTR_Mins'])
        
        # Sort by failure count (most problematic substations)
        mtbf_df = mtbf_df.sort_values('Failure_Count', ascending=False)
        
        # Plot
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # MTBF Distribution
        ax1 = axes[0, 0]
        mtbf_df['MTBF_Days'].clip(upper=365).hist(bins=50, ax=ax1, alpha=0.7, edgecolor='white')
        ax1.set_xlabel('MTBF (Days, clipped at 365)')
        ax1.set_ylabel('Number of Substations')
        ax1.set_title('Distribution of MTBF Across Substations')
        ax1.axvline(x=mtbf_df['MTBF_Days'].median(), color='red', linestyle='--', 
                    label=f"Median: {mtbf_df['MTBF_Days'].median():.1f} days")
        ax1.legend()
        
        # MTTR Distribution
        ax2 = axes[0, 1]
        mtbf_df['MTTR_Mins'].clip(upper=500).hist(bins=50, ax=ax2, alpha=0.7, edgecolor='white', color='orange')
        ax2.set_xlabel('MTTR (Minutes, clipped at 500)')
        ax2.set_ylabel('Number of Substations')
        ax2.set_title('Distribution of MTTR Across Substations')
        ax2.axvline(x=mtbf_df['MTTR_Mins'].median(), color='red', linestyle='--', 
                    label=f"Median: {mtbf_df['MTTR_Mins'].median():.1f} mins")
        ax2.legend()
        
        # Availability Distribution
        ax3 = axes[1, 0]
        mtbf_df['Availability'].hist(bins=50, ax=ax3, alpha=0.7, edgecolor='white', color='green')
        ax3.set_xlabel('Availability (MTBF / (MTBF + MTTR))')
        ax3.set_ylabel('Number of Substations')
        ax3.set_title('Distribution of Availability Across Substations')
        ax3.axvline(x=0.99, color='red', linestyle='--', label='Target: 99%')
        ax3.legend()
        
        # Worst substations (by failure count)
        ax4 = axes[1, 1]
        worst = mtbf_df.head(15)
        y_pos = range(len(worst))
        ax4.barh(y_pos, worst['Failure_Count'], color='crimson', alpha=0.7, edgecolor='white')
        ax4.set_yticks(y_pos)
        ax4.set_yticklabels([s[:25] for s in worst['Substation']], fontsize=9)
        ax4.set_xlabel('Failure Count')
        ax4.set_title('Top 15 Substations by Failure Count')
        ax4.invert_yaxis()
        
        plt.tight_layout()
        plt.savefig(os.path.join(FIGURE_DIR, 'static', 'mtbf_mttr_analysis.png'), dpi=FIGURE_DPI, bbox_inches='tight')
        plt.close()
        
        print(f"  - Analyzed {len(mtbf_df)} substations")
        print(f"  - Overall MTBF: median={mtbf_df['MTBF_Days'].median():.1f} days, mean={mtbf_df['MTBF_Days'].mean():.1f} days")
        print(f"  - Overall MTTR: median={mtbf_df['MTTR_Mins'].median():.1f} mins, mean={mtbf_df['MTTR_Mins'].mean():.1f} mins")
        print(f"  - Substations with Availability < 99%: {(mtbf_df['Availability'] < 0.99).sum()}")
        print(f"\n  Top 5 Most Failure-Prone Substations:")
        for _, row in mtbf_df.head(5).iterrows():
            print(f"    {row['Substation'][:35]}: {row['Failure_Count']} failures, MTBF={row['MTBF_Days']:.1f} days, MTTR={row['MTTR_Mins']:.0f} mins")
    
    return mtbf_df


def save_results(cause_stats, equip_stats, device_stats, oge_stats, mtbf_df, strong_transitions):
    """Save causality analysis results."""
    print("\n6. Saving Results...")
    
    results = []
    
    # Top 10 causes
    for i, (_, row) in enumerate(cause_stats.head(10).iterrows()):
        results.append({
            'Category': 'Top_Cause',
            'Rank': i + 1,
            'Name': row['Cause'],
            'Frequency': row['Frequency'],
            'Total_CMI': row['Total_CMI'],
            'Avg_Duration': row['Avg_Duration']
        })
    
    # Top 10 equipment
    for i, (_, row) in enumerate(equip_stats.head(10).iterrows()):
        results.append({
            'Category': 'Top_Equipment',
            'Rank': i + 1,
            'Name': row['Equipment'],
            'Frequency': row['Failure_Count'],
            'Total_CMI': row['Total_CMI'],
            'Avg_Duration': row['Avg_Duration']
        })
    
    # OGE causes
    for _, row in oge_stats.iterrows():
        results.append({
            'Category': 'OGE_Cause',
            'Rank': None,
            'Name': row['Category'],
            'Frequency': row['Count'],
            'Total_CMI': row['Total_CMI'],
            'Avg_Duration': row['Avg_Duration']
        })
    
    # Top sequential patterns
    for i, t in enumerate(strong_transitions[:10]):
        results.append({
            'Category': 'Sequential_Pattern',
            'Rank': i + 1,
            'Name': f"{t['From']} → {t['To']}",
            'Frequency': t['Count'],
            'Total_CMI': None,
            'Avg_Duration': t['Probability']  # Using as probability %
        })
    
    # MTBF/MTTR summary
    if len(mtbf_df) > 0:
        results.append({
            'Category': 'MTBF_Summary',
            'Rank': None,
            'Name': 'Median_MTBF_Days',
            'Frequency': None,
            'Total_CMI': None,
            'Avg_Duration': mtbf_df['MTBF_Days'].median()
        })
        results.append({
            'Category': 'MTTR_Summary',
            'Rank': None,
            'Name': 'Median_MTTR_Mins',
            'Frequency': None,
            'Total_CMI': None,
            'Avg_Duration': mtbf_df['MTTR_Mins'].median()
        })
    
    results_df = pd.DataFrame(results)
    results_df.to_csv(CAUSALITY_RESULTS, index=False)
    print(f"  - Saved results to {CAUSALITY_RESULTS}")
    
    # Also save detailed MTBF/MTTR
    if len(mtbf_df) > 0:
        mtbf_path = os.path.join(OUTPUT_DIR, 'data', 'mtbf_mttr_by_substation.csv')
        mtbf_df.to_csv(mtbf_path, index=False)
        print(f"  - Saved MTBF/MTTR details to {mtbf_path}")
    
    return results_df


def main():
    """Run complete causality and pattern analysis pipeline."""
    print("=" * 60)
    print("CAUSALITY & PATTERN ANALYSIS - Power Grid Resilience (bd-03)")
    print("Agent: GreenHill | Track 2: PATTERN DISCOVERY")
    print("=" * 60)
    
    # Load data
    df = load_incidents()
    
    # 1. Cause Pareto Analysis
    cause_stats, top_freq, top_cmi = cause_pareto_analysis(df)
    
    # 2. Equipment Failure Analysis
    equip_stats, device_stats = equipment_failure_analysis(df)
    
    # 3. OGE Causes Analysis
    oge_stats = oge_causes_analysis(df)
    
    # 4. Sequential Pattern Analysis
    matrix, top_causes, strong_transitions = sequential_pattern_analysis(df)
    
    # 5. MTBF/MTTR Analysis
    mtbf_df = mtbf_mttr_analysis(df)
    
    # 6. Save Results
    results = save_results(cause_stats, equip_stats, device_stats, oge_stats, mtbf_df, strong_transitions)
    
    print("\n" + "=" * 60)
    print("CAUSALITY & PATTERN ANALYSIS COMPLETE")
    print("=" * 60)
    print("\nOutputs:")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'pareto_causes.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'equipment_failure_rates.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'oge_causes_distribution.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'cause_transition_matrix.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'mtbf_mttr_analysis.png')}")
    print(f"  - {CAUSALITY_RESULTS}")
    
    return results


if __name__ == "__main__":
    main()
