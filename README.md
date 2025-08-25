# Fantasy Football Analysis

A Jupyter notebook-based project for analyzing fantasy football data using Python and UV package management.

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

### Analysis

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
