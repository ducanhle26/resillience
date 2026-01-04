"""
Temporal Analysis for Power Grid Resilience (bd-02)
Agent: GreenHill | Track 2: PATTERN DISCOVERY

Analyzes temporal patterns in outage incidents:
1. STL decomposition on daily outage counts
2. Duration distribution analysis (identify >4h outages)
3. Anomaly detection using Isolation Forest
4. Rolling statistics (7/30/90-day windows)
5. Cyclical patterns (hour, day-of-week, monthly)
6. Major storm event separation
"""

import sys
sys.path.insert(0, '/Users/anhle/Resilience/EDA')
from config import *

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from statsmodels.tsa.seasonal import STL
from sklearn.ensemble import IsolationForest
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set plotting style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette(COLOR_PALETTE)


def load_incidents():
    """Load and preprocess incidents data."""
    print("Loading incidents data...")
    df = pd.read_excel(INCIDENTS_FILE, sheet_name=INCIDENTS_SHEET, header=INCIDENTS_HEADER_ROW)
    
    # Parse datetime columns
    df['Job OFF Time'] = pd.to_datetime(df[INCIDENT_COLS['off_time']], errors='coerce')
    df['Job ON Time'] = pd.to_datetime(df[INCIDENT_COLS['on_time']], errors='coerce')
    
    # Extract temporal features
    df['Date'] = df['Job OFF Time'].dt.date
    df['Year'] = df['Job OFF Time'].dt.year
    df['Month'] = df['Job OFF Time'].dt.month
    df['Day'] = df['Job OFF Time'].dt.day
    df['DayOfWeek'] = df['Job OFF Time'].dt.dayofweek
    df['Hour'] = df['Job OFF Time'].dt.hour
    df['DayName'] = df['Job OFF Time'].dt.day_name()
    df['MonthName'] = df['Job OFF Time'].dt.month_name()
    df['Quarter'] = df['Job OFF Time'].dt.quarter
    df['WeekOfYear'] = df['Job OFF Time'].dt.isocalendar().week
    
    # Clean duration
    df['Duration_Mins'] = pd.to_numeric(df[INCIDENT_COLS['duration']], errors='coerce')
    df['Duration_Hours'] = df['Duration_Mins'] / 60
    
    # Mark extended outages (>4 hours)
    df['Extended_Outage'] = df['Duration_Hours'] > 4
    
    # Major storm flag
    df['Major_Storm'] = df[INCIDENT_COLS['major_storm']].str.upper() == 'Y'
    
    print(f"Loaded {len(df):,} incidents from {df['Year'].min()} to {df['Year'].max()}")
    return df


def stl_decomposition(df):
    """Perform STL decomposition on daily outage counts."""
    print("\n1. STL Time Series Decomposition...")
    
    # Aggregate daily counts
    daily = df.groupby('Date').size().reset_index(name='Count')
    daily['Date'] = pd.to_datetime(daily['Date'])
    daily = daily.set_index('Date').sort_index()
    
    # Fill missing dates with 0
    date_range = pd.date_range(daily.index.min(), daily.index.max(), freq='D')
    daily = daily.reindex(date_range, fill_value=0)
    daily.columns = ['Count']
    
    # STL decomposition (period=365 for yearly seasonality, robust to outliers)
    stl = STL(daily['Count'], period=365, robust=True)
    result = stl.fit()
    
    # Plot decomposition
    fig, axes = plt.subplots(4, 1, figsize=(14, 10), sharex=True)
    
    axes[0].plot(daily.index, daily['Count'], 'b-', alpha=0.7, linewidth=0.8)
    axes[0].set_ylabel('Original')
    axes[0].set_title('STL Decomposition of Daily Outage Counts', fontsize=14, fontweight='bold')
    
    axes[1].plot(daily.index, result.trend, 'g-', linewidth=1.5)
    axes[1].set_ylabel('Trend')
    
    axes[2].plot(daily.index, result.seasonal, 'orange', linewidth=0.8)
    axes[2].set_ylabel('Seasonal')
    
    axes[3].plot(daily.index, result.resid, 'r-', alpha=0.5, linewidth=0.8)
    axes[3].axhline(y=0, color='black', linestyle='--', alpha=0.3)
    axes[3].set_ylabel('Residual')
    axes[3].set_xlabel('Date')
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'stl_decomposition.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  - Date range: {daily.index.min().date()} to {daily.index.max().date()}")
    print(f"  - Mean daily outages: {daily['Count'].mean():.1f}")
    print(f"  - Max daily outages: {daily['Count'].max()}")
    
    return result, daily


def duration_analysis(df):
    """Analyze outage duration distribution."""
    print("\n2. Duration Distribution Analysis...")
    
    # Filter valid durations
    valid_dur = df[df['Duration_Mins'].notna() & (df['Duration_Mins'] > 0)]
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Overall distribution (log scale)
    ax1 = axes[0, 0]
    valid_dur['Duration_Mins'].hist(bins=100, ax=ax1, alpha=0.7, edgecolor='white')
    ax1.set_xlabel('Duration (minutes)')
    ax1.set_ylabel('Frequency')
    ax1.set_title('Duration Distribution (All Outages)')
    ax1.axvline(x=240, color='red', linestyle='--', label='>4h threshold')
    ax1.legend()
    
    # Log-transformed distribution
    ax2 = axes[0, 1]
    valid_dur['Duration_Mins'].apply(np.log1p).hist(bins=50, ax=ax2, alpha=0.7, edgecolor='white')
    ax2.set_xlabel('Log(Duration + 1)')
    ax2.set_ylabel('Frequency')
    ax2.set_title('Duration Distribution (Log Scale)')
    
    # Duration by major storm
    ax3 = axes[1, 0]
    storm_labels = ['Normal', 'Major Storm']
    for i, is_storm in enumerate([False, True]):
        subset = valid_dur[valid_dur['Major_Storm'] == is_storm]['Duration_Mins']
        if len(subset) > 0:
            ax3.hist(subset.clip(upper=500), bins=50, alpha=0.6, label=storm_labels[i], edgecolor='white')
    ax3.set_xlabel('Duration (minutes, clipped at 500)')
    ax3.set_ylabel('Frequency')
    ax3.set_title('Duration by Storm Category')
    ax3.legend()
    
    # Extended outages (>4h) over time
    ax4 = axes[1, 1]
    extended = valid_dur[valid_dur['Extended_Outage']].copy()
    monthly_extended = extended.groupby([extended['Job OFF Time'].dt.to_period('M')]).size()
    monthly_extended.index = monthly_extended.index.to_timestamp()
    ax4.bar(monthly_extended.index, monthly_extended.values, width=25, alpha=0.7, edgecolor='white')
    ax4.set_xlabel('Month')
    ax4.set_ylabel('Count')
    ax4.set_title('Extended Outages (>4h) Over Time')
    ax4.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'duration_distribution.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    # Statistics
    stats = {
        'total_incidents': len(valid_dur),
        'mean_duration_mins': valid_dur['Duration_Mins'].mean(),
        'median_duration_mins': valid_dur['Duration_Mins'].median(),
        'std_duration_mins': valid_dur['Duration_Mins'].std(),
        'extended_outages_count': valid_dur['Extended_Outage'].sum(),
        'extended_outages_pct': valid_dur['Extended_Outage'].mean() * 100,
        'max_duration_mins': valid_dur['Duration_Mins'].max(),
        'percentile_95': valid_dur['Duration_Mins'].quantile(0.95),
        'percentile_99': valid_dur['Duration_Mins'].quantile(0.99),
    }
    
    print(f"  - Mean duration: {stats['mean_duration_mins']:.1f} mins")
    print(f"  - Median duration: {stats['median_duration_mins']:.1f} mins")
    print(f"  - Extended outages (>4h): {stats['extended_outages_count']:,} ({stats['extended_outages_pct']:.1f}%)")
    print(f"  - Max duration: {stats['max_duration_mins']:.0f} mins ({stats['max_duration_mins']/60:.1f} hours)")
    
    return stats


def anomaly_detection(df):
    """Detect anomalies in daily outage counts using Isolation Forest."""
    print("\n3. Anomaly Detection (Isolation Forest)...")
    
    # Aggregate daily
    daily = df.groupby('Date').agg({
        INCIDENT_COLS['duration']: ['count', 'sum', 'mean'],
        INCIDENT_COLS['customers']: 'sum',
        INCIDENT_COLS['cmi']: 'sum'
    }).reset_index()
    daily.columns = ['Date', 'Count', 'Total_Duration', 'Avg_Duration', 'Total_Customers', 'Total_CMI']
    daily['Date'] = pd.to_datetime(daily['Date'])
    daily = daily.sort_values('Date')
    
    # Features for anomaly detection
    features = ['Count', 'Total_Duration', 'Total_Customers', 'Total_CMI']
    X = daily[features].fillna(0)
    
    # Isolation Forest
    iso_forest = IsolationForest(contamination=0.05, random_state=RANDOM_SEED, n_estimators=100)
    daily['Anomaly'] = iso_forest.fit_predict(X)
    daily['Anomaly_Score'] = iso_forest.score_samples(X)
    
    # Anomalies are labeled -1
    anomalies = daily[daily['Anomaly'] == -1]
    
    # Plot
    fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
    
    ax1 = axes[0]
    ax1.plot(daily['Date'], daily['Count'], 'b-', alpha=0.6, linewidth=0.8, label='Daily Count')
    ax1.scatter(anomalies['Date'], anomalies['Count'], c='red', s=50, zorder=5, label='Anomalies')
    ax1.set_ylabel('Daily Outage Count')
    ax1.set_title('Anomaly Detection in Daily Outage Counts', fontsize=14, fontweight='bold')
    ax1.legend()
    
    ax2 = axes[1]
    ax2.plot(daily['Date'], daily['Anomaly_Score'], 'g-', alpha=0.7, linewidth=0.8)
    ax2.axhline(y=daily[daily['Anomaly'] == -1]['Anomaly_Score'].max(), color='red', linestyle='--', 
                alpha=0.7, label='Threshold')
    ax2.set_ylabel('Anomaly Score')
    ax2.set_xlabel('Date')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'anomaly_detection.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  - Total days analyzed: {len(daily):,}")
    print(f"  - Anomaly days detected: {len(anomalies)} ({len(anomalies)/len(daily)*100:.1f}%)")
    print(f"  - Top 5 anomaly dates by outage count:")
    top_anomalies = anomalies.nlargest(5, 'Count')[['Date', 'Count', 'Total_Customers', 'Total_CMI']]
    for _, row in top_anomalies.iterrows():
        print(f"    {row['Date'].date()}: {row['Count']} outages, {row['Total_Customers']:,.0f} customers")
    
    return daily, anomalies


def rolling_statistics(df, daily_data):
    """Calculate rolling statistics with 7/30/90-day windows."""
    print("\n4. Rolling Statistics (7/30/90-day windows)...")
    
    daily = daily_data.copy()
    daily = daily.set_index('Date').sort_index()
    
    # Calculate rolling means
    for window in ROLLING_WINDOWS:
        daily[f'Rolling_{window}d_Mean'] = daily['Count'].rolling(window=window, min_periods=1).mean()
        daily[f'Rolling_{window}d_Std'] = daily['Count'].rolling(window=window, min_periods=1).std()
    
    # Plot
    fig, ax = plt.subplots(figsize=(14, 6))
    
    ax.plot(daily.index, daily['Count'], 'lightgray', alpha=0.5, linewidth=0.5, label='Daily')
    colors = ['blue', 'orange', 'green']
    for i, window in enumerate(ROLLING_WINDOWS):
        ax.plot(daily.index, daily[f'Rolling_{window}d_Mean'], colors[i], 
                linewidth=1.5, label=f'{window}-day MA')
    
    ax.set_xlabel('Date')
    ax.set_ylabel('Outage Count')
    ax.set_title('Rolling Average Outage Counts', fontsize=14, fontweight='bold')
    ax.legend(loc='upper right')
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'rolling_statistics.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    # Summary stats
    for window in ROLLING_WINDOWS:
        col = f'Rolling_{window}d_Mean'
        print(f"  - {window}-day rolling: mean={daily[col].mean():.1f}, max={daily[col].max():.1f}")
    
    return daily


def cyclical_patterns(df):
    """Analyze cyclical patterns (hourly, daily, monthly)."""
    print("\n5. Cyclical Pattern Analysis...")
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Hourly pattern
    ax1 = axes[0, 0]
    hourly = df.groupby('Hour').size()
    ax1.bar(hourly.index, hourly.values, color='steelblue', alpha=0.7, edgecolor='white')
    ax1.set_xlabel('Hour of Day')
    ax1.set_ylabel('Total Outages')
    ax1.set_title('Outages by Hour of Day')
    ax1.set_xticks(range(0, 24, 2))
    
    # Day of week pattern
    ax2 = axes[0, 1]
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    daily_count = df.groupby('DayName').size().reindex(day_order)
    ax2.bar(range(7), daily_count.values, color='darkorange', alpha=0.7, edgecolor='white')
    ax2.set_xlabel('Day of Week')
    ax2.set_ylabel('Total Outages')
    ax2.set_title('Outages by Day of Week')
    ax2.set_xticks(range(7))
    ax2.set_xticklabels([d[:3] for d in day_order])
    
    # Monthly pattern
    ax3 = axes[1, 0]
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    monthly = df.groupby('MonthName').size().reindex(month_order)
    ax3.bar(range(12), monthly.values, color='seagreen', alpha=0.7, edgecolor='white')
    ax3.set_xlabel('Month')
    ax3.set_ylabel('Total Outages')
    ax3.set_title('Outages by Month')
    ax3.set_xticks(range(12))
    ax3.set_xticklabels([m[:3] for m in month_order], rotation=45)
    
    # Yearly trend
    ax4 = axes[1, 1]
    yearly = df.groupby('Year').size()
    ax4.bar(yearly.index.astype(str), yearly.values, color='purple', alpha=0.7, edgecolor='white')
    ax4.set_xlabel('Year')
    ax4.set_ylabel('Total Outages')
    ax4.set_title('Outages by Year')
    ax4.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURE_DIR, 'static', 'hourly_pattern.png'), dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    # Peak patterns
    peak_hour = hourly.idxmax()
    peak_day = daily_count.idxmax()
    peak_month = monthly.idxmax()
    
    print(f"  - Peak hour: {peak_hour}:00 ({hourly[peak_hour]:,} outages)")
    print(f"  - Peak day: {peak_day} ({daily_count[peak_day]:,} outages)")
    print(f"  - Peak month: {peak_month} ({monthly[peak_month]:,} outages)")
    
    return {'peak_hour': peak_hour, 'peak_day': peak_day, 'peak_month': peak_month}


def create_calendar_heatmap(df):
    """Create interactive calendar heatmap."""
    print("\n6. Creating Interactive Calendar Heatmap...")
    
    # Aggregate by date
    daily = df.groupby('Date').agg({
        INCIDENT_COLS['id']: 'count',
        INCIDENT_COLS['customers']: 'sum',
        INCIDENT_COLS['cmi']: 'sum'
    }).reset_index()
    daily.columns = ['Date', 'Count', 'Customers', 'CMI']
    daily['Date'] = pd.to_datetime(daily['Date'])
    
    # Create heatmap data
    daily['Year'] = daily['Date'].dt.year
    daily['WeekOfYear'] = daily['Date'].dt.isocalendar().week.astype(int)
    daily['DayOfWeek'] = daily['Date'].dt.dayofweek
    
    # Create plotly heatmap for each year
    years = sorted(daily['Year'].unique())
    
    fig = go.Figure()
    
    for year in years:
        year_data = daily[daily['Year'] == year].copy()
        
        # Create pivot table
        pivot = year_data.pivot_table(index='DayOfWeek', columns='WeekOfYear', values='Count', aggfunc='sum')
        pivot = pivot.reindex(index=range(7), columns=range(1, 54), fill_value=0)
        
        fig.add_trace(go.Heatmap(
            z=pivot.values,
            x=list(range(1, 54)),
            y=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            colorscale='YlOrRd',
            name=str(year),
            visible=(year == years[-1]),
            hovertemplate='Week %{x}<br>%{y}<br>Count: %{z}<extra></extra>'
        ))
    
    # Add dropdown for year selection
    buttons = []
    for i, year in enumerate(years):
        visibility = [j == i for j in range(len(years))]
        buttons.append(dict(
            label=str(year),
            method='update',
            args=[{'visible': visibility},
                  {'title': f'Outage Calendar Heatmap - {year}'}]
        ))
    
    fig.update_layout(
        title=f'Outage Calendar Heatmap - {years[-1]}',
        xaxis_title='Week of Year',
        yaxis_title='Day of Week',
        updatemenus=[dict(
            active=len(years) - 1,
            buttons=buttons,
            x=0.1,
            y=1.15,
            xanchor='left',
            yanchor='top'
        )],
        height=400,
        width=1200
    )
    
    fig.write_html(os.path.join(FIGURE_DIR, 'interactive', 'calendar_heatmap.html'))
    print("  - Saved interactive heatmap")
    
    return daily


def major_storm_analysis(df):
    """Separate analysis for major storm events."""
    print("\n7. Major Storm Event Analysis...")
    
    storm = df[df['Major_Storm'] == True]
    normal = df[df['Major_Storm'] == False]
    
    print(f"  - Total incidents: {len(df):,}")
    print(f"  - Normal conditions: {len(normal):,} ({len(normal)/len(df)*100:.1f}%)")
    print(f"  - Major storm events: {len(storm):,} ({len(storm)/len(df)*100:.1f}%)")
    
    if len(storm) > 0:
        # Compare metrics
        storm_stats = {
            'count': len(storm),
            'avg_duration': storm['Duration_Mins'].mean(),
            'avg_customers': storm[INCIDENT_COLS['customers']].mean(),
            'total_cmi': storm[INCIDENT_COLS['cmi']].sum(),
        }
        normal_stats = {
            'count': len(normal),
            'avg_duration': normal['Duration_Mins'].mean(),
            'avg_customers': normal[INCIDENT_COLS['customers']].mean(),
            'total_cmi': normal[INCIDENT_COLS['cmi']].sum(),
        }
        
        print(f"\n  Comparison:")
        print(f"  {'Metric':<25} {'Normal':>15} {'Major Storm':>15}")
        print(f"  {'-'*55}")
        print(f"  {'Avg Duration (mins)':<25} {normal_stats['avg_duration']:>15.1f} {storm_stats['avg_duration']:>15.1f}")
        print(f"  {'Avg Customers Affected':<25} {normal_stats['avg_customers']:>15.1f} {storm_stats['avg_customers']:>15.1f}")
        print(f"  {'Total CMI':<25} {normal_stats['total_cmi']:>15,.0f} {storm_stats['total_cmi']:>15,.0f}")
        
        return storm_stats, normal_stats
    
    return None, None


def save_results(df, stl_result, duration_stats, daily_data, cyclical_stats, storm_stats, normal_stats):
    """Save temporal analysis results."""
    print("\n8. Saving Results...")
    
    results = []
    
    # Duration statistics
    for key, value in duration_stats.items():
        results.append({'Category': 'Duration', 'Metric': key, 'Value': value})
    
    # Cyclical patterns
    for key, value in cyclical_stats.items():
        results.append({'Category': 'Cyclical', 'Metric': key, 'Value': str(value)})
    
    # Storm comparison
    if storm_stats:
        for key, value in storm_stats.items():
            results.append({'Category': 'Storm', 'Metric': f'storm_{key}', 'Value': value})
        for key, value in normal_stats.items():
            results.append({'Category': 'Normal', 'Metric': f'normal_{key}', 'Value': value})
    
    # Daily summary stats
    results.append({'Category': 'Summary', 'Metric': 'total_days', 'Value': len(daily_data)})
    results.append({'Category': 'Summary', 'Metric': 'total_incidents', 'Value': len(df)})
    results.append({'Category': 'Summary', 'Metric': 'date_range_start', 'Value': str(df['Job OFF Time'].min().date())})
    results.append({'Category': 'Summary', 'Metric': 'date_range_end', 'Value': str(df['Job OFF Time'].max().date())})
    
    results_df = pd.DataFrame(results)
    results_df.to_csv(TEMPORAL_RESULTS, index=False)
    print(f"  - Saved results to {TEMPORAL_RESULTS}")
    
    return results_df


def main():
    """Run complete temporal analysis pipeline."""
    print("=" * 60)
    print("TEMPORAL ANALYSIS - Power Grid Resilience (bd-02)")
    print("Agent: GreenHill | Track 2: PATTERN DISCOVERY")
    print("=" * 60)
    
    # Load data
    df = load_incidents()
    
    # 1. STL Decomposition
    stl_result, daily_ts = stl_decomposition(df)
    
    # 2. Duration Analysis
    duration_stats = duration_analysis(df)
    
    # 3. Anomaly Detection
    daily_data, anomalies = anomaly_detection(df)
    
    # 4. Rolling Statistics
    daily_rolling = rolling_statistics(df, daily_data)
    
    # 5. Cyclical Patterns
    cyclical_stats = cyclical_patterns(df)
    
    # 6. Calendar Heatmap
    create_calendar_heatmap(df)
    
    # 7. Major Storm Analysis
    storm_stats, normal_stats = major_storm_analysis(df)
    
    # 8. Save Results
    results = save_results(df, stl_result, duration_stats, daily_data, cyclical_stats, storm_stats, normal_stats)
    
    print("\n" + "=" * 60)
    print("TEMPORAL ANALYSIS COMPLETE")
    print("=" * 60)
    print("\nOutputs:")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'stl_decomposition.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'duration_distribution.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'anomaly_detection.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'rolling_statistics.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'static', 'hourly_pattern.png')}")
    print(f"  - {os.path.join(FIGURE_DIR, 'interactive', 'calendar_heatmap.html')}")
    print(f"  - {TEMPORAL_RESULTS}")
    
    return results


if __name__ == "__main__":
    main()
