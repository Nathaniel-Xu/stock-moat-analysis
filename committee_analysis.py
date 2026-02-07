import pandas as pd
import sys
import os
from langchain_community.chat_models import ChatOllama
import time

# --- Configuration ---
FILE_JUNIOR = "outputs/moat_analysis_results_llama33.csv"
FILE_SENIOR = "outputs/moat_analysis_results_gpt-oss_120b.csv"
OUTPUT_CSV = "outputs/moat_analysis_consensus.csv"
OUTPUT_REPORT = "outputs/moat_analysis_consensus_report.md"

MODEL_JUNIOR = "llama3.3"
MODEL_SENIOR = "gpt-oss:120b"
SYNTHESIZER_MODEL = "gpt-oss:120b" # The judge

def load_data():
    """Loads and merges the two datasets."""
    print("Loading datasets...")
    try:
        df1 = pd.read_csv(FILE_JUNIOR)
        df2 = pd.read_csv(FILE_SENIOR)
    except FileNotFoundError:
        print("Error: Input CSV files not found.")
        sys.exit(1)
        
    # Standardize columns and merge
    df1 = df1.rename(columns={"Moat_Rating": "Rating_Junior", "Analysis": "Analysis_Junior"})
    df2 = df2.rename(columns={"Moat_Rating": "Rating_Senior", "Analysis": "Analysis_Senior"})
    
    # Merge on Ticker
    merged = pd.merge(df1[['Ticker', 'Rating_Junior', 'Analysis_Junior']], 
                      df2[['Ticker', 'Rating_Senior', 'Analysis_Senior']], 
                      on='Ticker', how='inner')
    
    return merged

def batch_critique_by_junior(df):
    """
    Stage 1: Junior reviews Senior's analysis for ALL stocks.
    Saves to intermediate CSV to allow resume/debugging.
    """
    print(f"\n[Stage 1/3] Loading Junior Analyst ({MODEL_JUNIOR}) for Batch Review...")
    
    # Check if we have intermediate results
    temp_file = "outputs/temp_junior_critiques.csv"
    if os.path.exists(temp_file):
        print("Found intermediate Junior critiques. Loading...")
        return pd.read_csv(temp_file)['Critique'].tolist()

    try:
        chat_junior = ChatOllama(model=MODEL_JUNIOR, temperature=0.3)
    except Exception as e:
        print(f"Error loading model: {e}")
        return []

    critiques = []
    total = len(df)
    for index, row in df.iterrows():
        ticker = row['Ticker']
        print(f"  [{index+1}/{total}] Junior critiquing Senior on {ticker}...")
        
        if row['Rating_Senior'] == 'Unknown':
            critiques.append("Skipped (Senior rating unknown)")
            continue

        prompt = f"""
        You are a Moat Analyst. Review the following analysis of {ticker} done by a colleague (Senior Analyst).
        
        Colleague's Analysis:
        {row['Analysis_Senior']}
        
        Your Evaluation:
        Criticize their reasoning. Do you agree with their rating? Point out any missing risks or overestimations.
        Keep it concise (3 bullet points).
        """
        try:
            response = chat_junior.invoke(prompt).content
            critiques.append(response)
        except Exception as e:
            critiques.append(f"Error: {e}")
            
    # Save intermediate
    pd.DataFrame({'Ticker': df['Ticker'], 'Critique': critiques}).to_csv(temp_file, index=False)
    return critiques

def batch_critique_and_synthesize_by_senior(df, junior_critiques):
    """
    Stage 2 & 3: Senior reviews Junior's analysis AND Synthesizes the final verdict.
    Streams results to Report/CSV one by one.
    """
    print(f"\n[Stage 2/3 & 3/3] Loading Senior Analyst ({MODEL_SENIOR}) for Batch Review & Synthesis...")
    try:
        chat_senior = ChatOllama(model=MODEL_SENIOR, temperature=0.2)
    except Exception as e:
        print(f"Error loading model: {e}")
        return

    # Prepare Output Header
    with open(OUTPUT_REPORT, "w") as f:
        f.write("# Committee Moat Analysis Consensus\n\n")
    
    # We will append to CSV list and save periodically or at end?
    # Better to append to a list and save CSV at very end, but Report is streamed.
    # Actually, let's save CSV at end, but print progress.
    
    consensus_results = []
    
    total = len(df)
    
    for index, row in df.iterrows():
        ticker = row['Ticker']
        print(f"  [{index+1}/{total}] Senior reviewing & synthesizing {ticker}...")
        
        # Part A: Critique Junior
        if row['Rating_Junior'] == 'Unknown':
            s_critique = "Skipped (Junior rating unknown)"
        else:
            prompt_critique = f"""
            You are a Senior Moat Analyst. Review the following analysis of {ticker} done by a Junior Analyst.
            
            Junior's Analysis:
            {row['Analysis_Junior']}
            
            Your Evaluation:
            Critique their reasoning. Is their rating {row['Rating_Junior']} accurate? Did they miss subtle competitive dynamics?
            Keep it concise (3 bullet points).
            """
            try:
                s_critique = chat_senior.invoke(prompt_critique).content
            except Exception as e:
                s_critique = f"Error: {e}"
        
        # Part B: Synthesize
        j_critique = junior_critiques[index]
        
        if row['Rating_Junior'] == 'Unknown' and row['Rating_Senior'] == 'Unknown':
            verdict = "Insufficient Data. MOAT RATING: UNKNOWN"
        else:
            prompt_verdict = f"""
            You are the Chief Investment Officer.
            You have received two conflicting (or agreeing) reports on {ticker} and their cross-evaluations.
            
            Report A (Junior / Llama 3.3): Rating: {row['Rating_Junior']}
            {row['Analysis_Junior'][:1500]}...
            
            Report B (Senior / GPT-120B): Rating: {row['Rating_Senior']}
            {row['Analysis_Senior'][:1500]}...
            
            Critique of A by B:
            {s_critique}
            
            Critique of B by A:
            {j_critique}
            
            TASK:
            Synthesize a FINAL VERDICT for the Moat Rating.
            Be decisive. If reports differ, trust the one with better evidence.
            
            Format:
            MOAT RATING: [WIDE / NARROW / NONE]
            RATIONALE: (A brief paragraph explaining why you chose this rating, citing strength of arguments).
            """
            
            try:
                verdict = chat_senior.invoke(prompt_verdict).content
            except Exception as e:
                verdict = f"Error: {e}"
        
        final_rating = parse_rating(verdict)
        
        # Stream result to Report File immediately
        with open(OUTPUT_REPORT, "a") as f:
            f.write(f"## {ticker}\n")
            f.write(f"**Final Verdict:** {final_rating}\n")
            f.write(f"**(Junior: {row['Rating_Junior']} | Senior: {row['Rating_Senior']})**\n\n")
            f.write("### Review Process\n")
            f.write(f"**Senior's Critique of Junior:**\n{s_critique}\n\n")
            f.write(f"**Junior's Critique of Senior:**\n{j_critique}\n\n")
            f.write(f"### Chief Investment Officer Decision\n{verdict}\n")
            f.write("\n---\n")
            f.flush() # Ensure it hits disk

        consensus_results.append({
            "Ticker": ticker,
            "Moat_Rating": final_rating,
            "Analysis": verdict,
            "Original_Junior": row['Rating_Junior'],
            "Original_Senior": row['Rating_Senior']
        })

    # Save CSV Final
    pd.DataFrame(consensus_results).to_csv(OUTPUT_CSV, index=False)

def parse_rating(text):
    text = text.upper()
    import re
    # Regex to catch "MOAT RATING" followed by optional punctuation/formatting and then the rating
    match = re.search(r"MOAT RATING[:\s\*]*\s*(WIDE|NARROW|NONE)", text)
    if match:
        return match.group(1).title() # Returns Wide, Narrow, or None
        
    # Fallback to older substring checks if regex fails (unlikely)
    if "MOAT RATING: WIRE" in text: return "Wide" 
    if "MOAT RATING: WIDE" in text: return "Wide"
    if "MOAT RATING: NARROW" in text: return "Narrow"
    if "MOAT RATING: NONE" in text: return "None"
    return "Unsure"

def main():
    print("Initializing Batched Committee Protocol...")
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    
    df = load_data()
    print(f"Loaded {len(df)} stocks for committee review.")
    
    # Run Batches
    junior_critiques = batch_critique_by_junior(df)
    
    # Pass critiques to Stage 2
    batch_critique_and_synthesize_by_senior(df, junior_critiques)
    
    print(f"\nCommittee Session Adjourned. Results saved to {OUTPUT_CSV}")

if __name__ == "__main__":
    main()
