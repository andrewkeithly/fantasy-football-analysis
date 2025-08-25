"""
Data processing utilities for fantasy football analysis.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional


def load_player_data(file_path: str) -> pd.DataFrame:
    """
    Load player data from a CSV file.
    
    Args:
        file_path: Path to the CSV file containing player data
        
    Returns:
        DataFrame with player data
    """
    try:
        return pd.read_csv(file_path)
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return pd.DataFrame()


def calculate_fantasy_points(df: pd.DataFrame, scoring_system: Dict[str, float]) -> pd.DataFrame:
    """
    Calculate fantasy points based on a scoring system.
    
    Args:
        df: DataFrame with player statistics
        scoring_system: Dictionary mapping stat names to point values
        
    Returns:
        DataFrame with fantasy points calculated
    """
    df = df.copy()
    df['fantasy_points'] = 0
    
    for stat, points in scoring_system.items():
        if stat in df.columns:
            df['fantasy_points'] += df[stat] * points
    
    return df


def filter_by_position(df: pd.DataFrame, positions: List[str]) -> pd.DataFrame:
    """
    Filter players by position.
    
    Args:
        df: DataFrame with player data
        positions: List of positions to include
        
    Returns:
        Filtered DataFrame
    """
    return df[df['position'].isin(positions)]


def get_top_performers(df: pd.DataFrame, n: int = 10, metric: str = 'fantasy_points') -> pd.DataFrame:
    """
    Get top N performers by a given metric.
    
    Args:
        df: DataFrame with player data
        n: Number of top performers to return
        metric: Column name to sort by
        
    Returns:
        DataFrame with top performers
    """
    return df.nlargest(n, metric)
