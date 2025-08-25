"""
Draft Analysis Utilities for Fantasy Football 2025 Season

This module provides functions for analyzing draft rankings, historical performance,
and generating insights for fantasy football draft strategy.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional
import warnings
import os
from datetime import datetime

warnings.filterwarnings('ignore')


def load_rankings_data() -> Dict[str, pd.DataFrame]:
    """Load all ranking data from different sources."""
    
    data = {}
    
    # ESPN Rankings
    data['espn'] = pd.read_csv('/Users/akeithly/Developer/fantasy-football-analysis/data/external/espn/espn_top_300.csv')
    
    # FantasyPros Rankings
    data['fantasypros'] = pd.read_csv('/Users/akeithly/Developer/fantasy-football-analysis/data/external/fantasypros/FantasyPros_2025_Draft_ALL_Rankings.csv')
    
    # RTSports Rankings
    data['rtsports'] = pd.read_csv('/Users/akeithly/Developer/fantasy-football-analysis/data/external/rtsports/RTSports_2025_All.csv')
    
    return data


def load_historical_data() -> Dict[str, pd.DataFrame]:
    """Load historical performance data."""
    
    historical = {}
    years = ['2022', '2023', '2024']
    
    for year in years:
        file_path = f'/Users/akeithly/Developer/fantasy-football-analysis/data/external/rtsports/Top-Players-All-{year}-14331.csv'
        historical[year] = pd.read_csv(file_path)
    
    return historical


def standardize_team_names(team):
    """Standardize team abbreviations across different sources."""
    if pd.isna(team) or team == '' or team == '---':
        return 'FA'  # Free agent/unknown
    
    # Convert to uppercase for consistency
    team = str(team).upper().strip()
    
    # Team mapping dictionary
    team_mapping = {
        'JAC': 'JAX',  # Jacksonville Jaguars
        'LV': 'LVR',   # Las Vegas Raiders
        'LA': 'LAR',   # Los Angeles Rams (default to Rams, may need context)
        'WAS': 'WAS',  # Washington (already correct)
        'NO': 'NO',    # New Orleans Saints
        'NE': 'NE',    # New England Patriots
        'TB': 'TB',    # Tampa Bay Buccaneers
        'SF': 'SF',    # San Francisco 49ers
        'KC': 'KC',    # Kansas City Chiefs
        'GB': 'GB',    # Green Bay Packers
        'FA': 'FA',    # Free agent (normalize all variations)
        '---': 'FA',   # Unknown team (treat as free agent)
        'UNK': 'FA',   # Unknown team
        'FREE': 'FA',  # Free agent
    }
    
    return team_mapping.get(team, team)


def standardize_player_names(name: str) -> str:
    """Standardize player names across different data sources."""
    
    if pd.isna(name) or name == '':
        return name
    
    name = str(name).strip()
    
    # Specific player name mappings for known duplicates
    specific_mappings = {
        'Cameron Ward': 'Cam Ward',
        'Patrick Mahomes II': 'Patrick Mahomes',
        'Patrick Mahomes Jr': 'Patrick Mahomes',
        'Patrick Mahomes Jr.': 'Patrick Mahomes',
    }
    
    # Check for specific mappings first
    if name in specific_mappings:
        return specific_mappings[name]
    
    # Common name variations to standardize
    name_mapping = {
        'DJ Moore': 'D.J. Moore',
        'DK Metcalf': 'D.K. Metcalf',
        'AJ Brown': 'A.J. Brown',
        'CJ Stroud': 'C.J. Stroud',
        'JK Dobbins': 'J.K. Dobbins',
        'DJ Turner': 'D.J. Turner',
        'TJ Hockenson': 'T.J. Hockenson',
        'JJ McCarthy': 'J.J. McCarthy',
        'DJ Montgomery': 'D.J. Montgomery',
    }
    
    # Check common name mappings
    if name in name_mapping:
        return name_mapping[name]
    
    # Handle common suffixes
    cleaned_name = name
    
    # Remove/standardize common suffixes
    suffixes_to_remove = [' Jr.', ' Jr', ' Sr.', ' Sr', ' III', ' II', ' IV']
    for suffix in suffixes_to_remove:
        if cleaned_name.endswith(suffix):
            # For Patrick Mahomes II specifically, we want to keep it as Patrick Mahomes
            if 'Patrick Mahomes' in cleaned_name and suffix in [' Jr.', ' Jr', ' II']:
                cleaned_name = 'Patrick Mahomes'
                break
            elif suffix in [' Jr.', ' Jr', ' Sr.', ' Sr', ' III', ' II', ' IV']:
                cleaned_name = cleaned_name[:-len(suffix)].strip()
                break
    
    return cleaned_name


def clean_and_normalize_rankings(rankings_data: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    """Clean and normalize ranking data across sources."""
    
    cleaned = {}
    
    # ESPN data
    espn = rankings_data['espn'].copy()
    espn['Source'] = 'ESPN'
    espn['Player'] = espn['Name'].apply(standardize_player_names)
    espn['Pos'] = espn['Position'].str.extract(r'([A-Z]+)')
    espn['Team'] = espn['Team'].apply(standardize_team_names)
    cleaned['espn'] = espn[['Rank', 'Player', 'Pos', 'Team', 'Bye', 'Source']]
    
    # FantasyPros data
    fp = rankings_data['fantasypros'].copy()
    fp['Source'] = 'FantasyPros'
    fp['Player'] = fp['PLAYER NAME'].apply(standardize_player_names)
    fp['Rank'] = fp['RK'].astype(int)
    fp['Pos'] = fp['POS'].str.extract(r'([A-Z]+)')
    fp['Team'] = fp['TEAM'].apply(standardize_team_names)
    # Handle missing bye week values
    fp['Bye'] = pd.to_numeric(fp['BYE WEEK'], errors='coerce').fillna(0).astype(int)
    cleaned['fantasypros'] = fp[['Rank', 'Player', 'Pos', 'Team', 'Bye', 'Source']]
    
    # RTSports data
    rt = rankings_data['rtsports'].copy()
    rt['Source'] = 'RTSports'
    rt['Player'] = rt['Name'].apply(standardize_player_names)
    rt['Pos'] = rt['Position']
    rt['Team'] = rt['Team'].apply(standardize_team_names)
    cleaned['rtsports'] = rt[['Rank', 'Player', 'Pos', 'Team', 'Bye_Week', 'Source']].rename(columns={'Bye_Week': 'Bye'})
    
    return cleaned


def create_consensus_rankings(cleaned_rankings: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Create consensus rankings by averaging across sources."""
    
    # Combine all rankings
    all_rankings = pd.concat(cleaned_rankings.values(), ignore_index=True)
    
    # Handle duplicate players (same name, potentially different teams)
    # For each player name, consolidate team information
    def consolidate_player_teams(group):
        """Choose the best team information for a player."""
        # Priority: specific team > FA
        teams = group['Team'].unique()
        
        # If only one team, use it
        if len(teams) == 1:
            return group
        
        # If multiple teams, prefer non-FA teams
        non_fa_teams = [t for t in teams if t != 'FA']
        if non_fa_teams:
            # Use the most common non-FA team, or first if tied
            preferred_team = max(non_fa_teams, key=lambda x: (group['Team'] == x).sum())
            # Update all rows for this player to use the preferred team
            group['Team'] = preferred_team
        
        return group
    
    # Consolidate teams for each player
    all_rankings = all_rankings.groupby(['Player', 'Pos']).apply(consolidate_player_teams).reset_index(drop=True)
    
    # Calculate consensus rank for each unique player (by name and position)
    consensus = all_rankings.groupby(['Player', 'Pos']).agg({
        'Rank': ['mean', 'std', 'count'],
        'Team': 'first',  # Take the consolidated team
        'Bye': 'first'
    }).round(2)
    
    consensus.columns = ['Consensus_Rank', 'Rank_Std', 'Source_Count', 'Team', 'Bye']
    consensus = consensus.reset_index()
    consensus = consensus.sort_values('Consensus_Rank')
    consensus['Final_Rank'] = range(1, len(consensus) + 1)
    
    return consensus


def analyze_historical_performance(historical_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Analyze historical performance trends for players."""
    
    performance_trends = []
    
    for year, data in historical_data.items():
        year_data = data.copy()
        year_data['year'] = year
        year_data['player'] = year_data['name']
        year_data['position'] = year_data['pos']
        year_data['team'] = year_data['nfl-team']
        year_data['total_points'] = year_data['pts']
        year_data['avg_points'] = year_data['avg']
        
        performance_trends.append(year_data[['year', 'player', 'position', 'team', 'total_points', 'avg_points']])
    
    historical_df = pd.concat(performance_trends, ignore_index=True)
    
    # Calculate 3-year trends
    player_trends = historical_df.groupby('player').agg({
        'total_points': ['mean', 'std'],
        'avg_points': ['mean', 'std'],
        'year': 'count'
    }).round(2)
    
    player_trends.columns = ['Avg_Total_Points', 'Total_Points_Std', 'Avg_PPG', 'PPG_Std', 'Years_Data']
    player_trends = player_trends.reset_index()
    
    # Only include players with at least 2 years of data
    player_trends = player_trends[player_trends['Years_Data'] >= 2]
    
    return player_trends, historical_df


def calculate_draft_value_metrics(consensus_rankings: pd.DataFrame, 
                                 historical_trends: pd.DataFrame) -> pd.DataFrame:
    """Calculate value metrics for draft analysis."""
    
    # Merge consensus rankings with historical performance
    value_analysis = consensus_rankings.merge(
        historical_trends, 
        left_on='Player', 
        right_on='player', 
        how='left'
    )
    
    # Calculate value metrics for players with historical data
    value_analysis['Points_Per_Rank'] = value_analysis['Avg_PPG'] / value_analysis['Consensus_Rank']
    value_analysis['Consistency_Score'] = 100 - (value_analysis['PPG_Std'] / value_analysis['Avg_PPG'] * 100)
    
    # Enhanced Value Score calculation
    def calculate_enhanced_value_score(row):
        if pd.isna(row['Avg_PPG']):  # No historical data
            # For players without history, use position-adjusted ranking
            pos_players = value_analysis[value_analysis['Pos'] == row['Pos']]
            pos_rank = (row['Final_Rank'] - pos_players['Final_Rank'].min() + 1)
            pos_total = len(pos_players)
            
            # Position-based baseline score (higher for better relative position ranking)
            position_baseline = max(0, 10 - (pos_rank / pos_total * 10))
            
            # Bonus for top overall picks regardless of position
            if row['Final_Rank'] <= 50:
                overall_bonus = max(0, 5 - (row['Final_Rank'] / 50 * 5))
            else:
                overall_bonus = 0
                
            return position_baseline + overall_bonus
        else:
            # Historical data available - use original calculation
            return (row['Points_Per_Rank'] * 0.6 + row['Consistency_Score'] * 0.4)
    
    value_analysis['Value_Score'] = value_analysis.apply(calculate_enhanced_value_score, axis=1)
    
    # Add data quality indicator
    value_analysis['Data_Source'] = value_analysis['Avg_PPG'].apply(
        lambda x: 'Historical' if pd.notna(x) else 'Projected'
    )
    
    return value_analysis


def identify_sleepers_and_busts(value_analysis: pd.DataFrame, 
                               consensus_rankings: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Identify potential sleepers and busts based on historical data."""
    
    # Filter players with historical data
    players_with_history = value_analysis.dropna(subset=['Avg_PPG'])
    
    # Calculate position-based thresholds
    position_stats = players_with_history.groupby('Pos').agg({
        'Avg_PPG': ['mean', 'std'],
        'Consistency_Score': ['mean', 'std']
    }).round(2)
    
    sleepers = []
    busts = []
    
    for pos in players_with_history['Pos'].unique():
        pos_players = players_with_history[players_with_history['Pos'] == pos]
        
        if len(pos_players) < 5:  # Skip positions with too few players
            continue
            
        # Sleepers: High historical performance, lower current ranking
        pos_sleepers = pos_players[
            (pos_players['Avg_PPG'] > pos_players['Avg_PPG'].quantile(0.7)) &
            (pos_players['Consensus_Rank'] > pos_players['Consensus_Rank'].quantile(0.5)) &
            (pos_players['Consistency_Score'] > 50)
        ]
        
        # Busts: Lower historical performance relative to current ranking
        pos_busts = pos_players[
            (pos_players['Avg_PPG'] < pos_players['Avg_PPG'].quantile(0.3)) &
            (pos_players['Consensus_Rank'] < pos_players['Consensus_Rank'].quantile(0.5))
        ]
        
        sleepers.append(pos_sleepers)
        busts.append(pos_busts)
    
    sleepers_df = pd.concat(sleepers, ignore_index=True) if sleepers else pd.DataFrame()
    busts_df = pd.concat(busts, ignore_index=True) if busts else pd.DataFrame()
    
    return sleepers_df, busts_df


def analyze_bye_week_impact(consensus_rankings: pd.DataFrame) -> pd.DataFrame:
    """Analyze bye week clustering and impact."""
    
    # Create a copy to avoid modifying the original
    data = consensus_rankings.copy()
    
    # Standardize bye week values to handle mixed int/string types
    data['Bye_Clean'] = pd.to_numeric(data['Bye'], errors='coerce')
    
    # Filter out invalid bye weeks (NaN, 0, negative values)
    data = data[(data['Bye_Clean'].notna()) & (data['Bye_Clean'] > 0)]
    
    bye_analysis = data.groupby(['Bye_Clean', 'Pos']).agg({
        'Player': 'count',
        'Consensus_Rank': 'mean'
    }).round(2)
    
    bye_analysis.columns = ['Player_Count', 'Avg_Rank']
    bye_analysis = bye_analysis.reset_index()
    bye_analysis = bye_analysis.rename(columns={'Bye_Clean': 'Bye'})
    
    # Calculate bye week clustering score
    total_players_by_pos = data.groupby('Pos')['Player'].count()
    
    for pos in total_players_by_pos.index:
        pos_total = total_players_by_pos[pos]
        bye_analysis.loc[bye_analysis['Pos'] == pos, 'Clustering_Score'] = (
            bye_analysis.loc[bye_analysis['Pos'] == pos, 'Player_Count'] / pos_total * 100
        )
    
    return bye_analysis


def generate_draft_strategy_recommendations(value_analysis: pd.DataFrame,
                                          sleepers_df: pd.DataFrame,
                                          busts_df: pd.DataFrame,
                                          bye_analysis: pd.DataFrame) -> Dict[str, List[str]]:
    """Generate strategic draft recommendations."""
    
    recommendations = {
        'early_round_targets': [],
        'mid_round_values': [],
        'late_round_sleepers': [],
        'avoid_players': [],
        'bye_week_strategy': []
    }
    
    # Early round targets (top 50 with high value scores)
    early_targets = value_analysis[
        (value_analysis['Final_Rank'] <= 50) & 
        (value_analysis['Value_Score'] > value_analysis['Value_Score'].quantile(0.8))
    ].head(10)
    
    for _, player in early_targets.iterrows():
        recommendations['early_round_targets'].append(
            f"{player['Player']} ({player['Pos']}) - Rank {player['Final_Rank']}, Value Score: {player['Value_Score']:.2f}"
        )
    
    # Mid-round values (ranks 51-150 with high value)
    mid_values = value_analysis[
        (value_analysis['Final_Rank'] > 50) & 
        (value_analysis['Final_Rank'] <= 150) &
        (value_analysis['Value_Score'] > value_analysis['Value_Score'].quantile(0.7))
    ].head(10)
    
    for _, player in mid_values.iterrows():
        recommendations['mid_round_values'].append(
            f"{player['Player']} ({player['Pos']}) - Rank {player['Final_Rank']}, Value Score: {player['Value_Score']:.2f}"
        )
    
    # Late round sleepers
    if not sleepers_df.empty:
        late_sleepers = sleepers_df[sleepers_df['Final_Rank'] > 150].head(8)
        for _, player in late_sleepers.iterrows():
            recommendations['late_round_sleepers'].append(
                f"{player['Player']} ({player['Pos']}) - Rank {player['Final_Rank']}, Avg PPG: {player['Avg_PPG']:.1f}"
            )
    
    # Players to avoid
    if not busts_df.empty:
        avoid_players = busts_df.head(8)
        for _, player in avoid_players.iterrows():
            recommendations['avoid_players'].append(
                f"{player['Player']} ({player['Pos']}) - Rank {player['Final_Rank']}, Historical concerns"
            )
    
    # Bye week strategy
    problematic_byes = bye_analysis[bye_analysis['Clustering_Score'] > 15].head(3)
    for _, bye_week in problematic_byes.iterrows():
        recommendations['bye_week_strategy'].append(
            f"Week {bye_week['Bye']}: High {bye_week['Pos']} concentration ({bye_week['Clustering_Score']:.1f}%)"
        )
    
    return recommendations


def create_position_scarcity_analysis(consensus_rankings: pd.DataFrame) -> pd.DataFrame:
    """Analyze positional scarcity and drop-offs."""
    
    position_analysis = []
    
    for pos in consensus_rankings['Pos'].unique():
        pos_players = consensus_rankings[consensus_rankings['Pos'] == pos].sort_values('Final_Rank')
        
        if len(pos_players) < 10:  # Skip positions with too few players
            continue
        
        # Calculate drop-offs between tiers
        pos_players['Rank_Diff'] = pos_players['Final_Rank'].diff()
        
        # Identify significant drop-offs (more than 1.5x average gap)
        avg_gap = pos_players['Rank_Diff'].mean()
        significant_drops = pos_players[pos_players['Rank_Diff'] > avg_gap * 1.5]
        
        position_analysis.append({
            'Position': pos,
            'Total_Players': len(pos_players),
            'Avg_Gap_Between_Players': avg_gap,
            'Significant_Dropoffs': len(significant_drops),
            'First_Major_Dropoff': significant_drops['Final_Rank'].min() if not significant_drops.empty else None,
            'Scarcity_Score': len(significant_drops) / len(pos_players) * 100
        })
    
    return pd.DataFrame(position_analysis)


def export_analysis_to_csv(df: pd.DataFrame, file_path: str, description: str = "") -> None:
    """Export a DataFrame to CSV with optional description."""
    
    # Ensure the directory exists
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    # Export the DataFrame
    df.to_csv(file_path, index=False)
    
    # Print confirmation
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"✅ {description} exported to: {file_path}")
    print(f"   📊 {len(df)} rows, {len(df.columns)} columns")
    print(f"   🕒 Exported at: {timestamp}")


def export_all_analysis_results(consensus_rankings: pd.DataFrame,
                               value_analysis: pd.DataFrame,
                               historical_trends: pd.DataFrame,
                               sleepers_df: pd.DataFrame,
                               busts_df: pd.DataFrame,
                               scarcity_analysis: pd.DataFrame,
                               projections_df: pd.DataFrame,
                               bye_analysis: pd.DataFrame,
                               output_dir: str = "../data/processed") -> None:
    """Export all analysis results to CSV files."""
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Define export mappings
    exports = [
        (consensus_rankings, f"{output_dir}/consensus_rankings_2025_{timestamp}.csv", "Consensus Rankings"),
        (value_analysis, f"{output_dir}/value_analysis_2025_{timestamp}.csv", "Value Analysis"),
        (historical_trends, f"{output_dir}/historical_trends_2025_{timestamp}.csv", "Historical Performance Trends"),
        (scarcity_analysis, f"{output_dir}/positional_scarcity_2025_{timestamp}.csv", "Positional Scarcity Analysis"),
        (projections_df, f"{output_dir}/projections_2025_{timestamp}.csv", "2025 Performance Projections"),
        (bye_analysis, f"{output_dir}/bye_week_analysis_2025_{timestamp}.csv", "Bye Week Analysis")
    ]
    
    # Add sleepers and busts if they exist
    if not sleepers_df.empty:
        exports.append((sleepers_df, f"{output_dir}/sleepers_2025_{timestamp}.csv", "Potential Sleepers"))
    
    if not busts_df.empty:
        exports.append((busts_df, f"{output_dir}/busts_2025_{timestamp}.csv", "Potential Busts"))
    
    print(f"\n🚀 Exporting all analysis results...")
    print(f"📁 Output directory: {output_dir}")
    print(f"🏷️ Timestamp: {timestamp}")
    print("=" * 50)
    
    # Export all files
    for df, file_path, description in exports:
        export_analysis_to_csv(df, file_path, description)
    
    print("=" * 50)
    print(f"✅ Export complete! {len(exports)} files exported.")
    
    # Create a summary file
    summary_data = []
    for df, file_path, description in exports:
        summary_data.append({
            'Description': description,
            'Filename': os.path.basename(file_path),
            'Rows': len(df),
            'Columns': len(df.columns),
            'Export_Time': timestamp
        })
    
    summary_df = pd.DataFrame(summary_data)
    summary_path = f"{output_dir}/export_summary_2025_{timestamp}.csv"
    export_analysis_to_csv(summary_df, summary_path, "Export Summary")


def create_draft_board_export(consensus_rankings: pd.DataFrame, 
                             value_analysis: pd.DataFrame,
                             output_dir: str = "../data/processed") -> pd.DataFrame:
    """Create a comprehensive draft board export for easy reference."""
    
    # Merge consensus with value data (including enhanced data)
    draft_board = consensus_rankings.merge(
        value_analysis[['Player', 'Avg_PPG', 'Consistency_Score', 'Value_Score', 'Data_Source']], 
        on='Player', 
        how='left'
    )
    
    # Add tier information
    position_tiers = {}
    for pos in draft_board['Pos'].unique():
        pos_players = draft_board[draft_board['Pos'] == pos].head(20)
        tier = 1
        for i, (_, player) in enumerate(pos_players.iterrows()):
            if i > 0 and player['Final_Rank'] - pos_players.iloc[i-1]['Final_Rank'] > 5:
                tier += 1
            position_tiers[player['Player']] = tier
    
    draft_board['Position_Tier'] = draft_board['Player'].map(position_tiers)
    
    # Create draft notes for players without historical data
    def create_draft_notes(row):
        if row['Data_Source'] == 'Projected':
            if row['Final_Rank'] <= 50:
                return 'High-ranked prospect - limited history'
            elif row['Final_Rank'] <= 150:
                return 'Mid-round prospect - limited history'
            else:
                return 'Late-round prospect - limited history'
        else:
            if row['Value_Score'] > 20:
                return 'Strong historical performer'
            elif row['Value_Score'] > 10:
                return 'Solid historical value'
            else:
                return 'Below-average historical value'
    
    draft_board['Draft_Notes'] = draft_board.apply(create_draft_notes, axis=1)
    
    # Sort by rank and select relevant columns
    draft_board = draft_board.sort_values('Final_Rank')[
        ['Final_Rank', 'Player', 'Pos', 'Team', 'Bye', 'Position_Tier', 
         'Consensus_Rank', 'Rank_Std', 'Source_Count', 'Avg_PPG', 
         'Consistency_Score', 'Value_Score', 'Data_Source', 'Draft_Notes']
    ].round(2)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_path = f"{output_dir}/draft_board_2025_{timestamp}.csv"
    
    export_analysis_to_csv(draft_board, file_path, "Draft Board (All Players)")
    
    return draft_board
