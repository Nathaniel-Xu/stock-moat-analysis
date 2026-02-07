import pandas as pd

def calculate_agreement(df1_path, df2_path, label1, label2):
    try:
        df1 = pd.read_csv(df1_path)
        df2 = pd.read_csv(df2_path)
    except FileNotFoundError:
        print(f"Skipping {label1} vs {label2} (files not found)")
        return

    # Standardize output
    if 'Moat Rating' in df1.columns: df1 = df1.rename(columns={'Moat Rating': 'Moat_Rating'})
    if 'Moat Rating' in df2.columns: df2 = df2.rename(columns={'Moat Rating': 'Moat_Rating'})
    
    # Merge
    merged = pd.merge(df1[['Ticker', 'Moat_Rating']], 
                      df2[['Ticker', 'Moat_Rating']], 
                      on='Ticker', suffixes=('_A', '_B'))
    
    # Filter for valid comparisons (ignore Unknown/Insufficent)
    valid = merged[
        (merged['Moat_Rating_A'] != 'Unknown') & 
        (merged['Moat_Rating_A'] != 'Insufficient Data') &
        (merged['Moat_Rating_B'] != 'Unknown') &
        (merged['Moat_Rating_B'] != 'Insufficient Data')
    ]
    
    total_valid = len(valid)
    if total_valid == 0:
        print(f"No valid overlaps for {label1} vs {label2}")
        return

    agreed = valid[valid['Moat_Rating_A'].str.lower() == valid['Moat_Rating_B'].str.lower()]
    agreement_rate = len(agreed) / total_valid * 100
    
    print(f"\n--- Comparison: {label1} vs {label2} ---")
    print(f"Valid Overlaps: {total_valid}")
    print(f"Agreed Matches: {len(agreed)}")
    print(f"Agreement Rate: {agreement_rate:.1f}%")
    
    print("Disagreements:")
    disagreements = valid[valid['Moat_Rating_A'].str.lower() != valid['Moat_Rating_B'].str.lower()]
    print(disagreements)

def main():
    print("Calculating Model Alignment Stats...")
    
    # Iteration 1: Qwen vs GPT-120B (Old)
    calculate_agreement(
        "moat_analysis_results_qwen3.csv", 
        "moat_analysis_results_120b.csv",
        "Qwen3 (Junior)", "GPT-120B (Senior)"
    )
    
    # Iteration 2: Llama 3.3 vs GPT-120B (New)
    calculate_agreement(
        "moat_analysis_results_llama33.csv", 
        "moat_analysis_results_120b.csv",
        "Llama 3.3 (Junior)", "GPT-120B (Senior)"
    )

if __name__ == "__main__":
    main()
