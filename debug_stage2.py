import pandas as pd
import sys
import os
from langchain_community.chat_models import ChatOllama
import time

# --- Configuration ---
FILE_JUNIOR = "moat_analysis_results_llama33.csv"
FILE_SENIOR = "moat_analysis_results_120b.csv"
MODEL_SENIOR = "gpt-oss:120b"

def load_data():
    print("Loading datasets...")
    try:
        df1 = pd.read_csv(FILE_JUNIOR)
        df2 = pd.read_csv(FILE_SENIOR)
    except FileNotFoundError:
        print("Error: Input CSV files not found.")
        sys.exit(1)
        
    df1 = df1.rename(columns={"Moat_Rating": "Rating_Junior", "Analysis": "Analysis_Junior"})
    df2 = df2.rename(columns={"Moat_Rating": "Rating_Senior", "Analysis": "Analysis_Senior"})
    
    merged = pd.merge(df1[['Ticker', 'Rating_Junior', 'Analysis_Junior']], 
                      df2[['Ticker', 'Rating_Senior', 'Analysis_Senior']], 
                      on='Ticker', how='inner')
    return merged

def main():
    print("DEBUG: Starting Stage 2 Isolation Test...")
    
    # 1. Load Data
    df = load_data()
    print(f"Loaded {len(df)} stocks.")
    
    # 2. Load Junior Critiques
    temp_file = "temp_junior_critiques.csv"
    if not os.path.exists(temp_file):
        print("Error: temp_junior_critiques.csv not found.")
        return
    
    junior_critiques = pd.read_csv(temp_file)['Critique'].tolist()
    print(f"Loaded {len(junior_critiques)} junior critiques.")
    
    # 3. Initialize Senior (GPT-120B)
    print(f"Attempting to load {MODEL_SENIOR}...")
    try:
        chat_senior = ChatOllama(model=MODEL_SENIOR, temperature=0.2)
        # Test invocation
        print("Invoking model with test prompt...")
        res = chat_senior.invoke("Hello, are you ready?").content
        print(f"Model Response: {res}")
    except Exception as e:
        print(f"FATAL ERROR LOADING MODEL: {e}")
        return

    # 4. Run Analysis for ONE stock
    row = df.iloc[0]
    ticker = row['Ticker']
    print(f"Running synthesis for {ticker}...")
    
    s_critique = "Debug Senior Critique"
    j_critique = junior_critiques[0]
    
    prompt_verdict = f"""
    You are the Chief Investment Officer.
    Synthesize a verdict for {ticker}.
    """
    
    try:
        verdict = chat_senior.invoke(prompt_verdict).content
        print(f"VERDICT GENERATED: {verdict[:100]}...")
    except Exception as e:
        print(f"Error during inference: {e}")

if __name__ == "__main__":
    main()
