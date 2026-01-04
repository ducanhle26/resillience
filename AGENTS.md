# AGENTS.md

## Project Overview
Power grid resilience and reliability analysis. Data: `data/` contains incidents (outages), substations (709 sites), and transmission lines (1,040 segments). Job Substation links incidents to infrastructure.

## Commands
```bash
source venv/bin/activate              # Activate virtual environment
python EDA/run_analysis.py            # Run full EDA pipeline
pip install -r EDA/requirements.txt   # Install dependencies
```

## Architecture
- **EDA/**: Exploratory analysis with beads-based task management
  - `.beads/`: Task beads (bd-01 through bd-08)
  - `history/`: Phase reports and execution plans
  - `outputs/`: figures/, data/, models/, reports/
  - `config.py`: Paths, column mappings, parameters
- **data/**: Source data with `*_description.txt` schema docs
- **venv/**: Python virtual environment

## Beads (Task Management)
See `EDA/.beads/` for implementation plan:
- bd-01: Data Audit (BLOCKER)
- bd-02: Temporal Analysis
- bd-03: Causality & Patterns
- bd-04: Spatial & Network
- bd-05: Reliability Indices
- bd-06: Predictive Models
- bd-07: Statistical Validation
- bd-08: Reports & Visualizations

## Data Files
- `Customize_incidents_ALL EXCLUSIONS_MASTER.xlsx`: Outage events with timestamps, durations, causes, equipment, reliability indices (SAIDI/SAIFI/CAIDI/ASAI)
- `Substation.csv` / `Customize_Substation.csv`: 709 substations with coordinates, voltage, installation dates, status
- `Lines.csv`: 1,040 transmission line segments with voltage ratings, coordinates

## Key Data Links
- **Job Substation** (incidents) → **STATIONNAM** (substations) links outages to infrastructure
- **Job Feeder** / **Feeder ID** identifies distribution feeders
- Geospatial coordinates (X, Y) in all datasets enable spatial analysis

## Code Style
- Python 3.10+, use pandas/numpy for data, matplotlib/seaborn/plotly for viz
- Imports: stdlib → third-party → local modules (use `sys.path.insert` for cross-module)
- Config in `config.py` (paths, constants)
- Outputs go to `outputs/` subdirectories (figures/static, figures/interactive, reports, data)
- Use descriptive function names, docstrings for public functions, type hints
