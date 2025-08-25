# Fantasy Football Analysis

A comprehensive fantasy football analysis project that combines historical performance data with expert rankings to provide data-driven draft insights for the 2025 season.

## Features

- **Multi-Source Rankings Analysis**: Combines rankings from ESPN, FantasyPros, and RTSports
- **Historical Performance Tracking**: Analyzes 3 years of player performance data (2022-2024)
- **Draft Strategy Recommendations**: Identifies sleepers, busts, and optimal draft timing
- **Positional Scarcity Analysis**: Determines when to draft each position
- **Value Metrics**: Calculates player value based on ranking vs. historical performance
- **Bye Week Analysis**: Identifies problematic bye week clusters

## Notebooks

### 01-workspace-setup.ipynb
Initial project setup and data exploration

### 02-draft-analysis-2025.ipynb
Comprehensive 2025 draft analysis including:
- Consensus rankings from multiple expert sources
- Historical performance trends and projections
- Value-based player recommendations
- Position-specific draft strategies
- Visual insights and summary recommendations

## Data Sources

- **ESPN**: Top 300 player rankings with auction values
- **FantasyPros**: Consensus expert rankings with tiers
- **RTSports**: Player rankings with projected stats
- **Historical Data**: 2022-2024 season performance data

## Project Structure

```
fantasy-football-analysis/
├── notebooks/          # Jupyter notebooks for analysis
├── data/              # Raw and processed data files
├── src/               # Python source code modules
├── tests/             # Unit tests
├── pyproject.toml     # Project dependencies and configuration
├── uv.lock           # Lock file for reproducible builds
└── README.md         # This file
```

## Data Quality & Standardization

The analysis includes robust data cleaning and standardization to ensure accurate cross-source player matching:

- **Team Standardization**: Resolves team abbreviation inconsistencies (JAC→JAX, LV→LVR, etc.)
- **Player Name Normalization**: Standardizes player names across different sources
- **Duplicate Resolution**: Intelligently handles players appearing with multiple teams
- **Multi-Position Players**: Properly handles players listed in multiple positions

This ensures reliable consensus rankings and eliminates data quality issues that could affect draft recommendations.

## Setup

This project uses [UV](https://docs.astral.sh/uv/) for Python version and dependency management.

### Prerequisites

Install UV if you haven't already:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Installation

1. Clone the repository and navigate to the project directory
2. Install dependencies:
   ```bash
   uv sync
   ```

3. Install development dependencies:
   ```bash
   uv sync --extra dev
   ```

### Running Jupyter

Start Jupyter Lab:
```bash
uv run jupyter lab
```

Or Jupyter Notebook:
```bash
uv run jupyter notebook
```

## Usage

### Data Extraction

The project includes utilities to extract data from various fantasy football sources:

#### RTSports PDF Extraction

Extract player rankings from RTSports PDF files:
```bash
uv run python src/extract_rtsports.py
```

This will:
- Extract text from `data/raw/rtsports/RTSports_2025_All.pdf`
- Parse player rankings, positions, teams, bye weeks, and stats
- Save the data as `data/external/rtsports/RTSports_2025_All.csv`

#### ESPN Top 300 Extraction

Extract ESPN Top 300 rankings:
```bash
uv run python src/extract_espn_top_300.py
```

## Analysis Results Summary

The 2025 draft analysis processed:
- **793 total players** with consensus rankings
- **237 players** with 2-3 years of historical data
- **Multiple expert sources** for comprehensive coverage

### Key Findings

**Positional Scarcity** (most to least scarce):
1. Defense/Special Teams (DST) - 22.2% scarcity
2. Tight End (TE) - 20.9% scarcity  
3. Wide Receiver (WR) - 20.2% scarcity
4. Quarterback (QB) - 19.4% scarcity
5. Running Back (RB) - 17.0% scarcity
6. Kicker (K) - 11.5% scarcity

**Top Projected Performers for 2025**:
1. Lamar Jackson (QB) - 34.4 projected PPG
2. Baker Mayfield (QB) - 31.7 projected PPG  
3. Sam Darnold (QB) - 28.2 projected PPG
4. Joe Burrow (QB) - 27.8 projected PPG
5. Jahmyr Gibbs (RB) - 26.5 projected PPG

**Notable Trends**:
- **Biggest Improvers**: Sam Darnold, Baker Mayfield, Jahmyr Gibbs
- **Concerning Declines**: Jordan Love, Trevor Lawrence, Daniel Jones
- **Late Round Sleepers**: Raheem Mostert, Geno Smith, Brandon Aiyuk

## Exported Analysis Files

The analysis automatically exports results to `data/processed/` including:

### Core Analysis Files
- **`consensus_rankings_2025_[timestamp].csv`** - Combined rankings from all sources
- **`value_analysis_2025_[timestamp].csv`** - Player value metrics and scores
- **`historical_trends_2025_[timestamp].csv`** - 3-year performance trends
- **`projections_2025_[timestamp].csv`** - 2025 performance projections
- **`positional_scarcity_2025_[timestamp].csv`** - Position depth analysis
- **`bye_week_analysis_2025_[timestamp].csv`** - Bye week clustering data

### Target Lists
- **`sleepers_2025_[timestamp].csv`** - Potential sleeper picks
- **`busts_2025_[timestamp].csv`** - Players to avoid
- **`draft_board_2025_[timestamp].csv`** - Complete draft board with tiers

### Position-Specific Files
- **`top_30_QB_rankings_2025.csv`** - Top quarterbacks
- **`top_30_RB_rankings_2025.csv`** - Top running backs  
- **`top_30_WR_rankings_2025.csv`** - Top wide receivers
- **`top_30_TE_rankings_2025.csv`** - Top tight ends
- **`top_100_consensus_2025.csv`** - Overall top 100 players

### Summary
- **`export_summary_2025_[timestamp].csv`** - Metadata about all exported files

## Usage

### Running the Analysis

1. **Start Jupyter Lab**:
   ```bash
   uv run jupyter lab
   ```

2. **Open and run** `notebooks/02-draft-analysis-2025.ipynb`

3. **View results** including:
   - Consensus rankings and value metrics
   - Historical performance analysis  
   - Draft strategy recommendations
   - Visual insights and charts

### Data Extraction

The project includes utilities to extract data from various fantasy football sources:

#### RTSports PDF Extraction

Extract player rankings from RTSports PDF files:
```bash
uv run python src/extract_rtsports.py
```

This will:
- Extract text from `data/raw/rtsports/RTSports_2025_All.pdf`
- Parse player rankings, positions, teams, bye weeks, and stats
- Save the data as `data/external/rtsports/RTSports_2025_All.csv`

#### ESPN Top 300 Extraction

Extract ESPN Top 300 rankings:
```bash
uv run python src/extract_espn_top_300.py
```

1. Place your fantasy football data files in the `data/` directory
2. Create analysis notebooks in the `notebooks/` directory
3. Use the `src/` directory for reusable Python modules

## Data Sources

- **ESPN**: Top 300 player rankings
- **RTSports**: Comprehensive player rankings with projections
- **FantasyPros**: Draft rankings and consensus data

## Development

Run tests:
```bash
uv run pytest
```

Format code:
```bash
uv run black .
uv run isort .
```

Lint code:
```bash
uv run flake8 .
```
