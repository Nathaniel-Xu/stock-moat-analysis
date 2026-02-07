import pandas as pd
import sys

# Default Files
FILE1 = "moat_analysis_results_qwen3.csv"
FILE2 = "moat_analysis_results_120b.csv"

# CLI Override
if len(sys.argv) > 2:
    FILE1 = sys.argv[1]
    FILE2 = sys.argv[2]

def main():
    try:
        df1 = pd.read_csv(FILE1).set_index("Ticker")
        df2 = pd.read_csv(FILE2).set_index("Ticker")
    except FileNotFoundError:
        print(f"Error: One or both input files not found.\n{FILE1}\n{FILE2}")
        return

    print(f"Comparing {FILE1} vs {FILE2}\n")
    
    # Inner join to compare same stocks
    common = df1.join(df2, lsuffix='_Qwen', rsuffix='_GPT')
    
    changes = []
    
    print(f"{'Ticker':<10} {'Qwen Rating':<20} {'GPT Rating':<20} {'Change?'}")
    print("-" * 65)
    
    for ticker, row in common.iterrows():
        r1 = str(row['Moat_Rating_Qwen'])
        r2 = str(row['Moat_Rating_GPT'])
        
        # Normalize
        change = "SAME"
        if r1.lower() != r2.lower():
            change = "CHANGED"
            changes.append(ticker)
            
        print(f"{ticker:<10} {r1:<20} {r2:<20} {change}")
        
    print("-" * 65)
    print(f"\nTotal Changes: {len(changes)} / {len(common)}")

if __name__ == "__main__":
    main()
