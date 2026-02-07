import pandas as pd

def clean_ticker(ticker):
    if ticker.endswith("1"):
        return ticker[:-1]
    return ticker

def main():
    print("Analyzing Growth Profiles for Moated Stocks...")
    
    # Load Ratings
    try:
        ratings = pd.read_csv("moat_analysis_consensus.csv")
    except FileNotFoundError:
        print("Error: Consensus CSV not found.")
        return

    # Load Metrics
    try:
        input_data = pd.read_csv("/home/wxu981/.gemini/antigravity/scratch/ml_relative_strength/data/quarterly_predictions_top20.csv")
        input_data['Ticker_Clean'] = input_data['Ticker'].apply(clean_ticker)
    except FileNotFoundError:
        print("Error: Input Data CSV not found.")
        return

    # Filter for Wide or Narrow
    moated = ratings[ratings['Moat_Rating'].isin(['Wide', 'Narrow'])].copy()
    
    print(f"\nFound {len(moated)} Moat Candidates (Wide/Narrow). Checking Growth...")
    
    # Merge
    merged = pd.merge(moated, input_data, left_on='Ticker', right_on='Ticker_Clean', how='left')
    
    # select relevant cols
    cols = ['Ticker_x', 'Moat_Rating', 'Rev_Growth_QoQ_Rel', 'Category']
    if 'Rev_Growth_QoQ_Rel' not in merged.columns:
        print("Growth column not found!")
        print(merged.columns)
        return
        
    final = merged[cols].sort_values(by='Rev_Growth_QoQ_Rel', ascending=False)
    
    print("\nGrowth Profile (Relative Revenue Growth vs Sector):")
    print(final.to_string(index=False))

if __name__ == "__main__":
    main()
