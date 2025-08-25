import pytest
import pandas as pd
import os
from src.extract_rtsports import extract_text_from_pdf, parse_rtsports_data

def test_rtsports_csv_exists():
    """Test that the RTSports CSV file was created."""
    csv_path = "data/external/rtsports/RTSports_2025_All.csv"
    assert os.path.exists(csv_path), f"CSV file not found at {csv_path}"

def test_rtsports_csv_structure():
    """Test that the CSV file has the expected structure."""
    csv_path = "data/external/rtsports/RTSports_2025_All.csv"
    df = pd.read_csv(csv_path)
    
    # Check required columns
    expected_columns = ['Rank', 'Name', 'Position', 'Team', 'Bye_Week', 'TDs', 'Yards', 'Stats']
    assert list(df.columns) == expected_columns, f"Expected columns {expected_columns}, got {list(df.columns)}"
    
    # Check that we have a reasonable number of players
    assert len(df) > 500, f"Expected more than 500 players, got {len(df)}"
    assert len(df) < 1000, f"Expected fewer than 1000 players, got {len(df)}"

def test_rtsports_data_quality():
    """Test data quality of the extracted RTSports data."""
    csv_path = "data/external/rtsports/RTSports_2025_All.csv"
    df = pd.read_csv(csv_path)
    
    # Check that ranks are sequential starting from 1
    assert df['Rank'].iloc[0] == 1, "First rank should be 1"
    assert df['Rank'].is_monotonic_increasing, "Ranks should be in ascending order"
    
    # Check that all players have names
    assert df['Name'].notna().all(), "All players should have names"
    
    # Check that positions are valid
    valid_positions = ['QB', 'RB', 'WR', 'TE', 'K', 'DEF']
    assert df['Position'].isin(valid_positions).all(), f"All positions should be in {valid_positions}"
    
    # Check that teams are not empty (though some might be '---' for free agents)
    assert df['Team'].notna().all(), "All players should have team information"

if __name__ == "__main__":
    pytest.main([__file__])
