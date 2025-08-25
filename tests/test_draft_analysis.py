"""
Tests for draft analysis functions.

This module contains unit tests for the fantasy football draft analysis utilities.
"""

import pytest
import pandas as pd
import numpy as np
import sys
import os

# Add src directory to path for imports
sys.path.append('/Users/akeithly/Developer/fantasy-football-analysis/src')

from draft_analysis import (
    load_rankings_data,
    load_historical_data,
    clean_and_normalize_rankings,
    create_consensus_rankings,
    analyze_historical_performance,
    calculate_draft_value_metrics,
    create_position_scarcity_analysis,
    export_analysis_to_csv,
    export_all_analysis_results
)


class TestDataLoading:
    """Test data loading functions."""
    
    def test_load_rankings_data(self):
        """Test that ranking data loads correctly."""
        rankings = load_rankings_data()
        
        # Check that all expected sources are present
        assert 'espn' in rankings
        assert 'fantasypros' in rankings
        assert 'rtsports' in rankings
        
        # Check that data frames are not empty
        for source, df in rankings.items():
            assert len(df) > 0
            assert isinstance(df, pd.DataFrame)
    
    def test_load_historical_data(self):
        """Test that historical data loads correctly."""
        historical = load_historical_data()
        
        # Check that all expected years are present
        expected_years = ['2022', '2023', '2024']
        for year in expected_years:
            assert year in historical
            assert len(historical[year]) > 0
            assert isinstance(historical[year], pd.DataFrame)


class TestDataCleaning:
    """Test data cleaning and normalization functions."""
    
    def setup_method(self):
        """Set up test data."""
        # Create sample ranking data
        self.sample_rankings = {
            'espn': pd.DataFrame({
                'Rank': [1, 2, 3],
                'Position': ['WR1', 'RB1', 'WR2'],
                'Name': ['Player A', 'Player B', 'Player C'],
                'Team': ['Team1', 'Team2', 'Team3'],
                'Bye': [5, 6, 7]
            }),
            'fantasypros': pd.DataFrame({
                'RK': [1, 2, 3],
                'PLAYER NAME': ['Player A', 'Player B', 'Player C'],
                'POS': ['WR1', 'RB1', 'WR2'],
                'TEAM': ['Team1', 'Team2', 'Team3'],
                'BYE WEEK': [5, 6, 7]
            }),
            'rtsports': pd.DataFrame({
                'Rank': [1, 2, 3],
                'Name': ['Player A', 'Player B', 'Player C'],
                'Position': ['WR', 'RB', 'WR'],
                'Team': ['Team1', 'Team2', 'Team3'],
                'Bye_Week': [5, 6, 7]
            })
        }
    
    def test_clean_and_normalize_rankings(self):
        """Test cleaning and normalization of ranking data."""
        cleaned = clean_and_normalize_rankings(self.sample_rankings)
        
        # Check that all sources are cleaned
        assert 'espn' in cleaned
        assert 'fantasypros' in cleaned
        assert 'rtsports' in cleaned
        
        # Check that all cleaned dataframes have the same structure
        expected_columns = ['Rank', 'Player', 'Pos', 'Team', 'Bye', 'Source']
        for source, df in cleaned.items():
            assert list(df.columns) == expected_columns
            assert len(df) == 3
    
    def test_create_consensus_rankings(self):
        """Test consensus ranking creation."""
        cleaned = clean_and_normalize_rankings(self.sample_rankings)
        consensus = create_consensus_rankings(cleaned)
        
        # Check consensus structure
        expected_columns = ['Player', 'Pos', 'Team', 'Consensus_Rank', 'Rank_Std', 'Source_Count', 'Bye', 'Final_Rank']
        assert list(consensus.columns) == expected_columns
        
        # Check that we have the right number of unique players
        assert len(consensus) == 3
        
        # Check that source count is correct (all players appear in all 3 sources)
        assert all(consensus['Source_Count'] == 3)


class TestAnalysisFunctions:
    """Test analysis functions."""
    
    def setup_method(self):
        """Set up test data."""
        # Create sample historical data
        self.sample_historical = {
            '2022': pd.DataFrame({
                'name': ['Player A', 'Player B'],
                'pos': ['WR', 'RB'],
                'nfl-team': ['Team1', 'Team2'],
                'pts': [300, 250],
                'avg': [18.0, 15.0]
            }),
            '2023': pd.DataFrame({
                'name': ['Player A', 'Player B'],
                'pos': ['WR', 'RB'],
                'nfl-team': ['Team1', 'Team2'],
                'pts': [320, 240],
                'avg': [19.0, 14.0]
            }),
            '2024': pd.DataFrame({
                'name': ['Player A', 'Player B'],
                'pos': ['WR', 'RB'],
                'nfl-team': ['Team1', 'Team2'],
                'pts': [340, 260],
                'avg': [20.0, 16.0]
            })
        }
        
        self.sample_consensus = pd.DataFrame({
            'Player': ['Player A', 'Player B', 'Player C'],
            'Pos': ['WR', 'RB', 'WR'],
            'Team': ['Team1', 'Team2', 'Team3'],
            'Consensus_Rank': [1.0, 2.0, 3.0],
            'Rank_Std': [0.0, 0.5, 1.0],
            'Source_Count': [3, 3, 2],
            'Bye': [5, 6, 7],
            'Final_Rank': [1, 2, 3]
        })
    
    def test_analyze_historical_performance(self):
        """Test historical performance analysis."""
        trends, historical_df = analyze_historical_performance(self.sample_historical)
        
        # Check that trends dataframe has correct structure
        expected_columns = ['player', 'Avg_Total_Points', 'Total_Points_Std', 'Avg_PPG', 'PPG_Std', 'Years_Data']
        assert list(trends.columns) == expected_columns
        
        # Check that we have data for both players
        assert len(trends) == 2
        
        # Check that years data is correct
        assert all(trends['Years_Data'] >= 2)
        
        # Check that historical_df combines all years
        assert len(historical_df) == 6  # 2 players * 3 years
    
    def test_calculate_draft_value_metrics(self):
        """Test draft value metrics calculation."""
        trends, _ = analyze_historical_performance(self.sample_historical)
        value_analysis = calculate_draft_value_metrics(self.sample_consensus, trends)
        
        # Check that value analysis has additional columns
        assert 'Points_Per_Rank' in value_analysis.columns
        assert 'Consistency_Score' in value_analysis.columns
        assert 'Value_Score' in value_analysis.columns
        
        # Check that we have the right number of players
        assert len(value_analysis) == 3
    
    def test_create_position_scarcity_analysis(self):
        """Test position scarcity analysis."""
        scarcity = create_position_scarcity_analysis(self.sample_consensus)
        
        # Check that scarcity analysis has correct structure
        expected_columns = ['Position', 'Total_Players', 'Avg_Gap_Between_Players', 
                          'Significant_Dropoffs', 'First_Major_Dropoff', 'Scarcity_Score']
        assert list(scarcity.columns) == expected_columns
        
        # Check that we have analysis for both positions
        positions = scarcity['Position'].tolist()
        assert 'WR' in positions
        assert 'RB' in positions


class TestIntegration:
    """Test integration of functions with actual data."""
    
    def test_full_analysis_pipeline(self):
        """Test that the full analysis pipeline works with real data."""
        try:
            # Load real data
            rankings = load_rankings_data()
            historical = load_historical_data()
            
            # Clean and process
            cleaned = clean_and_normalize_rankings(rankings)
            consensus = create_consensus_rankings(cleaned)
            trends, _ = analyze_historical_performance(historical)
            value_analysis = calculate_draft_value_metrics(consensus, trends)
            scarcity = create_position_scarcity_analysis(consensus)
            
            # Basic checks
            assert len(consensus) > 0
            assert len(trends) > 0
            assert len(value_analysis) > 0
            assert len(scarcity) > 0
            
            print("✅ Full analysis pipeline test passed!")
            
        except Exception as e:
            pytest.fail(f"Full analysis pipeline failed: {str(e)}")


class TestExportFunctions:
    """Test export functionality."""
    
    def test_export_analysis_to_csv(self, tmp_path):
        """Test that export function works correctly."""
        # Create sample data
        test_df = pd.DataFrame({
            'Player': ['Test Player 1', 'Test Player 2'],
            'Position': ['RB', 'WR'],
            'Rank': [1, 2]
        })
        
        # Test export
        file_path = tmp_path / "test_export.csv"
        export_analysis_to_csv(test_df, str(file_path), "Test Export")
        
        # Verify file was created and content is correct
        assert file_path.exists()
        
        loaded_df = pd.read_csv(file_path)
        assert len(loaded_df) == 2
        assert list(loaded_df.columns) == ['Player', 'Position', 'Rank']
        assert loaded_df.iloc[0]['Player'] == 'Test Player 1'


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
