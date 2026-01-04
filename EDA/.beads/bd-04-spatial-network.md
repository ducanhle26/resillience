# [MODEL] bd-04: Spatial & Network Analysis

**Status**: TODO  
**Priority**: 2  
**Estimated Time**: 90 min

## Context

Geographic and network topology analysis per Resilience_EDA.md Section 3.

## Task Description

1. **Geographic Clustering**: DBSCAN/K-means on substation coordinates
2. **Regional Analysis**: Job Region, Job Area performance comparison
3. **Spatial Heatmaps**: KDE of outages, CMI hotspots
4. **Voltage Level Analysis**: Outage rates by voltage class (69/138/161 kV)
5. **Network Topology**: Build substation-feeder graph, centrality analysis
6. **Community Detection**: Outage pattern communities
7. **Transmission Vulnerability**: Critical corridors from Lines.csv

**Input:**
- Incidents (with substation linkage)
- Substations (coordinates, voltage)
- Lines (coordinates, operating voltage)

**Output:**
- `outputs/data/spatial_results.csv`
- `outputs/figures/interactive/geo_heatmap.html`
- `outputs/figures/static/network_graph.png`

## Method

```python
from sklearn.cluster import DBSCAN, KMeans
import networkx as nx
import folium
```

## Acceptance Criteria

- [ ] Geographic clusters identified with outage rates per cluster
- [ ] Interactive map with outage overlay generated
- [ ] Network graph with centrality metrics saved
- [ ] Critical nodes (high-outage, high-centrality) flagged

## Dependencies

- Blocks: bd-06
- Blocked by: bd-01
