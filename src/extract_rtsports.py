import fitz  # PyMuPDF
import pandas as pd
import re
import os

def extract_text_from_pdf(pdf_path):
    """Extract text from PDF file."""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def parse_rtsports_data(text):
    """Parse RTSports player data from extracted text."""
    players = []
    lines = text.split('\n')
    
    # Find the start of player data
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() == '1 Ja\'Marr Chase':
            start_idx = i
            break
    
    # Process lines starting from player data
    i = start_idx
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            i += 1
            continue
        
        # Check if this line contains player ranking and name
        # Pattern: rank + name (could have multiple words)
        rank_match = re.match(r'^(\d+)\s+(.+)$', line)
        if rank_match:
            rank = int(rank_match.group(1))
            name = rank_match.group(2).strip()
            
            # Next line should be position
            if i + 1 < len(lines):
                position = lines[i + 1].strip()
                
                # Skip if position doesn't look right
                if position not in ['QB', 'RB', 'WR', 'TE', 'K', 'DEF']:
                    i += 1
                    continue
                
                # Next line should be team
                if i + 2 < len(lines):
                    team = lines[i + 2].strip()
                    
                    # Next line should be bye week
                    bye_week = ""
                    stats = ""
                    tds = ""
                    yards = ""
                    
                    if i + 3 < len(lines):
                        bye_week = lines[i + 3].strip()
                        
                        # Next line should be stats
                        if i + 4 < len(lines):
                            stats_line = lines[i + 4].strip()
                            
                            # Extract TDs and yards from stats
                            td_match = re.search(r'(\d+)\s+TD', stats_line)
                            yd_match = re.search(r'(\d+)\s+YD', stats_line)
                            
                            tds = td_match.group(1) if td_match else ""
                            yards = yd_match.group(1) if yd_match else ""
                            stats = stats_line
                    
                    players.append({
                        'Rank': rank,
                        'Name': name,
                        'Position': position,
                        'Team': team,
                        'Bye_Week': bye_week,
                        'TDs': tds,
                        'Yards': yards,
                        'Stats': stats
                    })
                    
                    # Move to next player (skip 5 lines for this player's data)
                    i += 5
                else:
                    i += 1
            else:
                i += 1
        else:
            i += 1
    
    return players

def main():
    # Extract text from the RTSports PDF
    pdf_path = "data/raw/rtsports/RTSports_2025_All.pdf"
    text = extract_text_from_pdf(pdf_path)
    
    # Save extracted text to a file for inspection
    with open("data/raw/rtsports/RTSports_2025_All.txt", "w") as f:
        f.write(text)
    
    # Parse the data
    players = parse_rtsports_data(text)
    
    # Convert to DataFrame
    df = pd.DataFrame(players)
    
    # Sort by rank to get proper order
    df = df.sort_values('Rank').reset_index(drop=True)
    
    # Create output directory if it doesn't exist
    os.makedirs("data/external/rtsports", exist_ok=True)
    
    # Save to CSV
    output_path = "data/external/rtsports/RTSports_2025_All.csv"
    df.to_csv(output_path, index=False)
    
    print(f"Successfully extracted {len(players)} players")
    print(f"Data saved to {output_path}")
    print("\nFirst 10 players (sorted by rank):")
    print(df.head(10))
    print(f"\nLast 5 players:")
    print(df.tail(5))

if __name__ == "__main__":
    main()
