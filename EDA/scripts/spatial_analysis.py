#!/usr/bin/env python3
"""
Spatial & Network Analysis Script for Power Grid Resilience
bd-04: Geographic Clustering, Regional Analysis, Network Graph

Agent: RedStone | Track 3 (SPATIAL + RELIABILITY)
"""

import sys
sys.path.insert(0, '/Users/anhle/Resilience/EDA')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
import networkx as nx
import warnings
warnings.filterwarnings('ignore')

from config import (
    INCIDENTS_FILE, SUBSTATION_FILE, LINES_FILE,
    OUTPUT_DIR, FIGURE_DIR, SPATIAL_RESULTS,
    INCIDENT_COLS, SUBSTATION_COLS,
    DBSCAN_EPS, DBSCAN_MIN_SAMPLES,
    FIGURE_DPI, DEFAULT_FIGSIZE, PLOT_SETTINGS
)
import os

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('viridis')


def load_data():
    """Load all datasets."""
    print("Loading datasets...")
    
    incidents = pd.read_excel(INCIDENTS_FILE,
                              sheet_name='2015-2021 Incidents wStorm&Caus',
                              header=1)
    print(f"  Incidents: {incidents.shape[0]:,} rows")
    
    substations = pd.read_csv(SUBSTATION_FILE)
    print(f"  Substations: {substations.shape[0]:,} rows")
    
    lines = pd.read_csv(LINES_FILE)
    print(f"  Lines: {lines.shape[0]:,} rows")
    
    return incidents, substations, lines


def parse_job_substation(job_substation_series):
    """Parse Job Substation column to extract station code."""
    codes = []
    for val in job_substation_series:
        if pd.isna(val):
            codes.append(None)
        else:
            val_str = str(val).strip()
            if ':' in val_str:
                codes.append(val_str.split(':')[0].strip())
            else:
                codes.append(val_str)
    return codes


def link_incidents_to_substations(incidents, substations):
    """Link incidents to substation coordinates."""
    print("\nLinking incidents to substations...")
    
    incidents = incidents.copy()
    incidents['station_code'] = parse_job_substation(incidents['Job Substation'])
    
    substations = substations.copy()
    substations['station_code'] = substations['STATIONNAM'].apply(
        lambda x: str(int(float(x))) if pd.notna(x) else None
    )
    
    merged = incidents.merge(
        substations[['station_code', 'X', 'Y', 'Voltage', 'PLANTCLASS', 'TOWN']],
        on='station_code',
        how='left'
    )
    
    matched = merged['X'].notna().sum()
    print(f"  Matched: {matched:,} / {len(incidents):,} ({matched/len(incidents)*100:.1f}%)")
    
    return merged


def geographic_clustering(substations, eps=DBSCAN_EPS, min_samples=DBSCAN_MIN_SAMPLES):
    """Perform DBSCAN clustering on substation coordinates."""
    print("\nPerforming geographic clustering (DBSCAN)...")
    
    coords = substations[['X', 'Y']].dropna()
    valid_idx = coords.index
    
    scaler = StandardScaler()
    coords_scaled = scaler.fit_transform(coords)
    
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    clusters = dbscan.fit_predict(coords_scaled)
    
    substations = substations.copy()
    substations.loc[valid_idx, 'cluster'] = clusters
    
    n_clusters = len(set(clusters)) - (1 if -1 in clusters else 0)
    n_noise = (clusters == -1).sum()
    
    print(f"  Clusters found: {n_clusters}")
    print(f"  Noise points: {n_noise}")
    
    cluster_stats = substations.groupby('cluster').agg({
        'X': ['mean', 'std', 'count'],
        'Y': ['mean', 'std']
    }).round(4)
    cluster_stats.columns = ['X_mean', 'X_std', 'count', 'Y_mean', 'Y_std']
    
    return substations, cluster_stats, n_clusters


def regional_analysis(incidents):
    """Analyze outage rates by Job Region and Job Area."""
    print("\nAnalyzing outages by region and area...")
    
    region_col = 'Job Region'
    area_col = 'Job Area (DISTRICT)'
    cmi_col = 'CMI'
    
    region_stats = incidents.groupby(region_col).agg({
        'Job Display ID': 'count',
        'Custs Affected': ['sum', 'mean'],
        cmi_col: ['sum', 'mean'],
        'Job Duration Mins': 'mean'
    }).round(2)
    region_stats.columns = ['outage_count', 'total_customers', 'avg_customers',
                            'total_cmi', 'avg_cmi', 'avg_duration']
    region_stats = region_stats.sort_values('outage_count', ascending=False)
    
    print(f"  Regions: {len(region_stats)}")
    print(f"  Top region: {region_stats.index[0]} ({region_stats.iloc[0]['outage_count']:,} outages)")
    
    area_stats = incidents.groupby([region_col, area_col]).agg({
        'Job Display ID': 'count',
        'Custs Affected': ['sum', 'mean'],
        cmi_col: ['sum', 'mean'],
        'Job Duration Mins': 'mean'
    }).round(2)
    area_stats.columns = ['outage_count', 'total_customers', 'avg_customers',
                          'total_cmi', 'avg_cmi', 'avg_duration']
    area_stats = area_stats.sort_values('outage_count', ascending=False)
    
    print(f"  Areas: {len(area_stats)}")
    
    return region_stats, area_stats


def identify_hotspots(incidents, top_n=20):
    """Identify substations with highest outage counts."""
    print("\nIdentifying outage hotspots...")
    
    cmi_col = 'CMI'
    
    substation_stats = incidents.groupby('Job Substation').agg({
        'Job Display ID': 'count',
        'Custs Affected': ['sum', 'mean'],
        cmi_col: ['sum', 'mean'],
        'Job Duration Mins': ['sum', 'mean']
    }).round(2)
    substation_stats.columns = ['outage_count', 'total_customers', 'avg_customers',
                                'total_cmi', 'avg_cmi', 'total_duration', 'avg_duration']
    substation_stats = substation_stats.sort_values('outage_count', ascending=False)
    
    hotspots = substation_stats.head(top_n)
    print(f"  Top {top_n} hotspots identified")
    print(f"  Worst: {hotspots.index[0]} ({hotspots.iloc[0]['outage_count']:,} outages)")
    
    return substation_stats, hotspots


def voltage_analysis(incidents):
    """Analyze outage rates by transmission voltage."""
    print("\nAnalyzing outages by transmission voltage...")
    
    voltage_col = 'Transmission Voltage (69kV, 138kV, 161kv) feeding distribution substation'
    cmi_col = 'CMI'
    
    voltage_stats = incidents.groupby(voltage_col).agg({
        'Job Display ID': 'count',
        'Custs Affected': ['sum', 'mean'],
        cmi_col: ['sum', 'mean'],
        'Job Duration Mins': 'mean'
    }).round(2)
    voltage_stats.columns = ['outage_count', 'total_customers', 'avg_customers',
                             'total_cmi', 'avg_cmi', 'avg_duration']
    voltage_stats = voltage_stats.sort_values('outage_count', ascending=False)
    
    print(f"  Voltage levels: {len(voltage_stats)}")
    for idx in voltage_stats.index[:3]:
        print(f"    {idx}: {voltage_stats.loc[idx, 'outage_count']:,} outages")
    
    return voltage_stats


def build_network_graph(incidents, substations):
    """Build substation-feeder network graph."""
    print("\nBuilding network graph...")
    
    G = nx.Graph()
    
    substation_outages = incidents.groupby('Job Substation')['Job Display ID'].count()
    for sub, count in substation_outages.items():
        if pd.notna(sub):
            G.add_node(sub, node_type='substation', outage_count=count)
    
    for _, row in incidents.dropna(subset=['Job Substation', 'Job Feeder']).iterrows():
        sub = row['Job Substation']
        feeder = row['Job Feeder']
        if pd.notna(sub) and pd.notna(feeder):
            if not G.has_node(feeder):
                G.add_node(feeder, node_type='feeder', outage_count=1)
            else:
                G.nodes[feeder]['outage_count'] = G.nodes[feeder].get('outage_count', 0) + 1
            
            if G.has_edge(sub, feeder):
                G[sub][feeder]['weight'] += 1
            else:
                G.add_edge(sub, feeder, weight=1)
    
    print(f"  Nodes: {G.number_of_nodes()}")
    print(f"  Edges: {G.number_of_edges()}")
    print(f"  Substations: {sum(1 for _, d in G.nodes(data=True) if d.get('node_type') == 'substation')}")
    print(f"  Feeders: {sum(1 for _, d in G.nodes(data=True) if d.get('node_type') == 'feeder')}")
    
    return G


def centrality_analysis(G, top_n=20):
    """Calculate centrality metrics for network nodes."""
    print("\nCalculating network centrality metrics...")
    
    degree_centrality = nx.degree_centrality(G)
    betweenness_centrality = nx.betweenness_centrality(G)
    
    centrality_df = pd.DataFrame({
        'node': list(G.nodes()),
        'degree': [G.degree(n) for n in G.nodes()],
        'degree_centrality': [degree_centrality[n] for n in G.nodes()],
        'betweenness_centrality': [betweenness_centrality[n] for n in G.nodes()],
        'node_type': [G.nodes[n].get('node_type', 'unknown') for n in G.nodes()],
        'outage_count': [G.nodes[n].get('outage_count', 0) for n in G.nodes()]
    })
    
    centrality_df = centrality_df.sort_values('degree_centrality', ascending=False)
    
    substations_only = centrality_df[centrality_df['node_type'] == 'substation']
    top_critical = substations_only.head(top_n)
    
    print(f"  Top critical substation: {top_critical.iloc[0]['node']}")
    print(f"    Degree: {top_critical.iloc[0]['degree']}")
    print(f"    Betweenness: {top_critical.iloc[0]['betweenness_centrality']:.4f}")
    
    return centrality_df, top_critical


def plot_spatial_clusters(substations, output_path):
    """Plot geographic clusters."""
    print("\nPlotting spatial clusters...")
    
    fig, ax = plt.subplots(figsize=DEFAULT_FIGSIZE)
    
    valid = substations.dropna(subset=['X', 'Y', 'cluster'])
    
    scatter = ax.scatter(valid['X'], valid['Y'], 
                        c=valid['cluster'], 
                        cmap='tab20',
                        s=50, alpha=0.7,
                        edgecolors='white', linewidths=0.5)
    
    noise = substations[(substations['cluster'] == -1) & substations['X'].notna()]
    if len(noise) > 0:
        ax.scatter(noise['X'], noise['Y'], 
                   c='gray', s=30, alpha=0.3,
                   marker='x', label='Noise')
    
    ax.set_xlabel('Longitude', fontsize=PLOT_SETTINGS['label_size'])
    ax.set_ylabel('Latitude', fontsize=PLOT_SETTINGS['label_size'])
    ax.set_title('Substation Geographic Clusters (DBSCAN)', fontsize=PLOT_SETTINGS['title_size'])
    
    n_clusters = len(valid['cluster'].unique()) - (1 if -1 in valid['cluster'].values else 0)
    ax.text(0.02, 0.98, f'Clusters: {n_clusters}', 
            transform=ax.transAxes, fontsize=10,
            verticalalignment='top', 
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    plt.colorbar(scatter, ax=ax, label='Cluster ID')
    plt.tight_layout()
    plt.savefig(output_path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  Saved: {output_path}")


def plot_region_comparison(region_stats, output_path):
    """Plot region comparison."""
    print("\nPlotting region comparison...")
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    top_regions = region_stats.head(10)
    
    ax = axes[0, 0]
    ax.barh(range(len(top_regions)), top_regions['outage_count'], color='steelblue')
    ax.set_yticks(range(len(top_regions)))
    ax.set_yticklabels(top_regions.index, fontsize=9)
    ax.set_xlabel('Outage Count')
    ax.set_title('Top 10 Regions by Outage Count')
    ax.invert_yaxis()
    
    ax = axes[0, 1]
    ax.barh(range(len(top_regions)), top_regions['total_cmi'], color='coral')
    ax.set_yticks(range(len(top_regions)))
    ax.set_yticklabels(top_regions.index, fontsize=9)
    ax.set_xlabel('Total CMI (Customer Minutes)')
    ax.set_title('Top 10 Regions by Total CMI')
    ax.invert_yaxis()
    
    ax = axes[1, 0]
    ax.barh(range(len(top_regions)), top_regions['avg_duration'], color='seagreen')
    ax.set_yticks(range(len(top_regions)))
    ax.set_yticklabels(top_regions.index, fontsize=9)
    ax.set_xlabel('Average Duration (minutes)')
    ax.set_title('Average Outage Duration by Region')
    ax.invert_yaxis()
    
    ax = axes[1, 1]
    ax.barh(range(len(top_regions)), top_regions['avg_customers'], color='purple')
    ax.set_yticks(range(len(top_regions)))
    ax.set_yticklabels(top_regions.index, fontsize=9)
    ax.set_xlabel('Average Customers Affected')
    ax.set_title('Average Customers per Outage by Region')
    ax.invert_yaxis()
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  Saved: {output_path}")


def plot_network_graph(G, centrality_df, output_path, max_nodes=100):
    """Plot network graph with centrality-based sizing."""
    print("\nPlotting network graph...")
    
    top_nodes = centrality_df.head(max_nodes)['node'].tolist()
    subgraph = G.subgraph(top_nodes)
    
    fig, ax = plt.subplots(figsize=(14, 12))
    
    pos = nx.spring_layout(subgraph, k=2, iterations=50, seed=42)
    
    node_sizes = []
    node_colors = []
    for node in subgraph.nodes():
        data = subgraph.nodes[node]
        if data.get('node_type') == 'substation':
            node_sizes.append(300)
            node_colors.append('steelblue')
        else:
            node_sizes.append(100)
            node_colors.append('lightcoral')
    
    nx.draw_networkx_nodes(subgraph, pos, ax=ax,
                           node_size=node_sizes,
                           node_color=node_colors,
                           alpha=0.8)
    
    edge_weights = [subgraph[u][v]['weight'] for u, v in subgraph.edges()]
    max_weight = max(edge_weights) if edge_weights else 1
    edge_widths = [0.5 + 2 * w / max_weight for w in edge_weights]
    
    nx.draw_networkx_edges(subgraph, pos, ax=ax,
                           width=edge_widths,
                           alpha=0.3,
                           edge_color='gray')
    
    ax.set_title(f'Substation-Feeder Network (Top {max_nodes} nodes by centrality)',
                fontsize=PLOT_SETTINGS['title_size'])
    
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='steelblue', label='Substation'),
        Patch(facecolor='lightcoral', label='Feeder')
    ]
    ax.legend(handles=legend_elements, loc='upper left')
    
    ax.axis('off')
    plt.tight_layout()
    plt.savefig(output_path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  Saved: {output_path}")


def create_geo_heatmap(incidents_with_coords, output_path):
    """Create interactive geographic heatmap with folium."""
    print("\nCreating interactive geo heatmap...")
    
    cmi_col = 'CMI'
    
    try:
        import folium
        from folium.plugins import HeatMap
        
        valid_coords = incidents_with_coords.dropna(subset=['X', 'Y'])
        
        center_lat = valid_coords['Y'].mean()
        center_lon = valid_coords['X'].mean()
        
        m = folium.Map(location=[center_lat, center_lon], 
                      zoom_start=7,
                      tiles='OpenStreetMap')
        
        substation_outages = valid_coords.groupby(['X', 'Y']).agg({
            'Job Display ID': 'count',
            cmi_col: 'sum'
        }).reset_index()
        substation_outages.columns = ['lon', 'lat', 'outage_count', 'total_cmi']
        
        heat_data = []
        for _, row in substation_outages.iterrows():
            weight = min(row['outage_count'] / 100, 1.0)
            heat_data.append([row['lat'], row['lon'], weight])
        
        HeatMap(heat_data, 
                min_opacity=0.3,
                radius=15,
                blur=10,
                gradient={0.4: 'blue', 0.65: 'lime', 1: 'red'}).add_to(m)
        
        top_20 = substation_outages.nlargest(20, 'outage_count')
        for _, row in top_20.iterrows():
            folium.CircleMarker(
                location=[row['lat'], row['lon']],
                radius=8,
                color='red',
                fill=True,
                fillColor='red',
                fillOpacity=0.7,
                popup=f"Outages: {row['outage_count']}<br>CMI: {row['total_cmi']:,.0f}"
            ).add_to(m)
        
        m.save(output_path)
        print(f"  Saved: {output_path}")
        
    except ImportError:
        print("  Warning: folium not installed. Skipping interactive heatmap.")
        print("  Install with: pip install folium")


def compile_spatial_results(region_stats, area_stats, substation_stats, 
                           voltage_stats, centrality_df, n_clusters):
    """Compile all spatial analysis results."""
    print("\nCompiling spatial results...")
    
    results = {
        'analysis': 'spatial',
        'n_clusters': n_clusters,
        'n_regions': len(region_stats),
        'n_areas': len(area_stats),
        'n_substations_analyzed': len(substation_stats),
        'n_voltage_levels': len(voltage_stats),
        'top_region': region_stats.index[0],
        'top_region_outages': int(region_stats.iloc[0]['outage_count']),
        'top_substation': substation_stats.index[0],
        'top_substation_outages': int(substation_stats.iloc[0]['outage_count']),
    }
    
    return results


def main():
    print("=" * 60)
    print("Spatial & Network Analysis - bd-04")
    print("Agent: RedStone | Track 3 (SPATIAL + RELIABILITY)")
    print("=" * 60)
    print()
    
    os.makedirs(os.path.join(FIGURE_DIR, 'static'), exist_ok=True)
    os.makedirs(os.path.join(FIGURE_DIR, 'interactive'), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, 'data'), exist_ok=True)
    
    incidents, substations, lines = load_data()
    
    incidents_with_coords = link_incidents_to_substations(incidents, substations)
    
    substations_clustered, cluster_stats, n_clusters = geographic_clustering(substations)
    
    region_stats, area_stats = regional_analysis(incidents)
    
    substation_stats, hotspots = identify_hotspots(incidents)
    
    voltage_stats = voltage_analysis(incidents)
    
    G = build_network_graph(incidents, substations)
    
    centrality_df, top_critical = centrality_analysis(G)
    
    print("\n" + "=" * 60)
    print("Generating Visualizations")
    print("=" * 60)
    
    plot_spatial_clusters(
        substations_clustered, 
        os.path.join(FIGURE_DIR, 'static', 'spatial_clusters.png')
    )
    
    plot_region_comparison(
        region_stats,
        os.path.join(FIGURE_DIR, 'static', 'region_comparison.png')
    )
    
    plot_network_graph(
        G, centrality_df,
        os.path.join(FIGURE_DIR, 'static', 'network_graph.png')
    )
    
    create_geo_heatmap(
        incidents_with_coords,
        os.path.join(FIGURE_DIR, 'interactive', 'geo_heatmap.html')
    )
    
    print("\n" + "=" * 60)
    print("Saving Results")
    print("=" * 60)
    
    spatial_output = pd.DataFrame()
    
    region_export = region_stats.reset_index()
    region_export['level'] = 'region'
    region_export = region_export.rename(columns={'Job Region': 'name'})
    
    substation_export = substation_stats.reset_index()
    substation_export['level'] = 'substation'
    substation_export = substation_export.rename(columns={'Job Substation': 'name'})
    
    spatial_output = pd.concat([region_export, substation_export], ignore_index=True)
    spatial_output.to_csv(SPATIAL_RESULTS, index=False)
    print(f"  Saved: {SPATIAL_RESULTS}")
    
    centrality_df.to_csv(os.path.join(OUTPUT_DIR, 'data', 'network_centrality.csv'), index=False)
    print(f"  Saved: network_centrality.csv")
    
    voltage_stats.reset_index().to_csv(os.path.join(OUTPUT_DIR, 'data', 'voltage_analysis.csv'), index=False)
    print(f"  Saved: voltage_analysis.csv")
    
    results = compile_spatial_results(
        region_stats, area_stats, substation_stats,
        voltage_stats, centrality_df, n_clusters
    )
    
    print("\n" + "=" * 60)
    print("SPATIAL ANALYSIS COMPLETE - bd-04")
    print("=" * 60)
    print(f"\nSummary:")
    print(f"  Spatial Clusters: {n_clusters}")
    print(f"  Regions Analyzed: {len(region_stats)}")
    print(f"  Substations Analyzed: {len(substation_stats)}")
    print(f"  Network Nodes: {G.number_of_nodes()}")
    print(f"  Network Edges: {G.number_of_edges()}")
    print(f"\nTop 5 Hotspots (by outage count):")
    for i, (name, row) in enumerate(hotspots.head(5).iterrows(), 1):
        print(f"  {i}. {name}: {int(row['outage_count']):,} outages, CMI={row['total_cmi']:,.0f}")
    
    print(f"\nTop 5 Critical Substations (by network centrality):")
    for i, (_, row) in enumerate(top_critical.head(5).iterrows(), 1):
        print(f"  {i}. {row['node']}: degree={row['degree']}, betweenness={row['betweenness_centrality']:.4f}")
    
    return results


if __name__ == '__main__':
    results = main()
