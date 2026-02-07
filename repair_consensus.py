import pandas as pd
import re

INPUT_CSV = "outputs/moat_analysis_consensus.csv"
OUTPUT_CSV = "outputs/moat_analysis_consensus.csv" # Overwrite

def parse_rating_robust(text):
    if not isinstance(text, str): return "Unsure"
    text = text.upper()
    
    # Regex to catch "MOAT RATING" followed by optional punctuation/formatting and then the rating
    # matches: MOAT RATING: WIDE, MOAT RATING:** WIDE, MOAT RATING - WIDE
    match = re.search(r"MOAT RATING[:\s\*]*\s*(WIDE|NARROW|NONE)", text)
    if match:
        return match.group(1).title() # Returns Wide, Narrow, or None
        
    return "Unsure"

def main():
    print(f"Repairing ratings in {INPUT_CSV}...")
    try:
        df = pd.read_csv(INPUT_CSV)
    except FileNotFoundError:
        print("CSV not found.")
        return

    # Apply new parser
    df['Moat_Rating'] = df['Analysis'].apply(parse_rating_robust)
    
    # Save
    df.to_csv(OUTPUT_CSV, index=False)
    print(f"Repaired CSV saved to {OUTPUT_CSV}")
    print(df[['Ticker', 'Moat_Rating']])

if __name__ == "__main__":
    main()
