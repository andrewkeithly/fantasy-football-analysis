"""
Test module for data utilities.
"""

import pytest
import pandas as pd
import sys
from pathlib import Path

# Add src to path for imports
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))

from data_utils import calculate_fantasy_points, filter_by_position, get_top_performers


@pytest.fixture
def sample_data():
    """Sample fantasy football data for testing."""
    return pd.DataFrame({
        'player_name': ['Josh Allen', 'Lamar Jackson', 'Derrick Henry', 'Davante Adams'],
        'position': ['QB', 'QB', 'RB', 'WR'],
        'team': ['BUF', 'BAL', 'TEN', 'LV'],
        'passing_yards': [4306, 3678, 0, 0],
        'passing_tds': [35, 24, 0, 0],
        'rushing_yards': [524, 1206, 1538, 12],
        'rushing_tds': [6, 5, 13, 0],
        'receiving_yards': [0, 0, 0, 1516],
        'receiving_tds': [0, 0, 0, 11]
    })


@pytest.fixture
def scoring_system():
    """Standard fantasy football scoring system."""
    return {
        'passing_yards': 0.04,
        'passing_tds': 4,
        'rushing_yards': 0.1,
        'rushing_tds': 6,
        'receiving_yards': 0.1,
        'receiving_tds': 6
    }


def test_calculate_fantasy_points(sample_data, scoring_system):
    """Test fantasy points calculation."""
    result = calculate_fantasy_points(sample_data, scoring_system)
    
    # Check that fantasy_points column was added
    assert 'fantasy_points' in result.columns
    
    # Check specific calculations
    josh_allen_points = result[result['player_name'] == 'Josh Allen']['fantasy_points'].iloc[0]
    expected_points = (4306 * 0.04) + (35 * 4) + (524 * 0.1) + (6 * 6)
    assert abs(josh_allen_points - expected_points) < 0.01


def test_filter_by_position(sample_data):
    """Test position filtering."""
    qbs = filter_by_position(sample_data, ['QB'])
    assert len(qbs) == 2
    assert all(qbs['position'] == 'QB')
    
    skill_positions = filter_by_position(sample_data, ['RB', 'WR'])
    assert len(skill_positions) == 2
    assert all(skill_positions['position'].isin(['RB', 'WR']))


def test_get_top_performers(sample_data, scoring_system):
    """Test top performers selection."""
    df_with_points = calculate_fantasy_points(sample_data, scoring_system)
    
    top_2 = get_top_performers(df_with_points, n=2)
    assert len(top_2) == 2
    
    # Check that they're sorted by fantasy_points descending
    points = top_2['fantasy_points'].tolist()
    assert points == sorted(points, reverse=True)
