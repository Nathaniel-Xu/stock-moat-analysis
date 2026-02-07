import os
import glob
import pandas as pd
import re
from sec_edgar_downloader import Downloader
from langchain_community.chat_models import ChatOllama
from bs4 import BeautifulSoup

import sys

# --- Configuration ---
DATA_PATH = "data/growth_picks.csv"
OUTPUT_DIR = "data/sec_filings" # Downloader adds sec-edgar-filings automatically

# Default values
MODEL_NAME = "gpt-oss:120b"
REPORT_FILE = "outputs/moat_analysis_report_120b.md"
RESULTS_CSV = "outputs/moat_analysis_results_120b.csv"

# CLI Override
if len(sys.argv) > 1:
    MODEL_NAME = sys.argv[1]
    # Auto-generate filenames based on model name cleaned
    model_safe_name = MODEL_NAME.replace(":", "_").replace(".", "")
    REPORT_FILE = f"outputs/moat_analysis_report_{model_safe_name}.md"
    RESULTS_CSV = f"outputs/moat_analysis_results_{model_safe_name}.csv"

print(f"Configuration: Model={MODEL_NAME} -> {RESULTS_CSV}")

EMAIL = "user@example.com"
USER_AGENT = "StockAnalysisAgent/1.0"

# --- Setup ---
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
dl = Downloader(USER_AGENT, EMAIL, OUTPUT_DIR)

def clean_ticker(ticker):
    """Cleans ticker artifacts (e.g., REMOVING trailing '1's)."""
    # Assuming '1' is an artifact based on user observation (AM1, AHG1, etc.)
    # Also handle Q? Keep Q for now as it means OTC/Bankrupt but they might file.
    if ticker.endswith("1"):
        return ticker[:-1]
    return ticker

def get_top_small_caps(csv_path, top_n=20):
    """Reads CSV and returns stocks (Renamed function but keeping signature)."""
    print(f"Loading data from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    # Allow all categories for this run since user provided a specific mixed list
    # small_caps = df[df['Category'] == 'Small Cap'].copy()
    target_stocks = df.copy() 
    
    # Clean Tickers
    target_stocks['Ticker'] = target_stocks['Ticker'].apply(clean_ticker)
    
    # Take top N
    # target_stocks = small_caps.head(top_n)
    
    print(f"Found {len(target_stocks)} stocks for analysis.")
    return target_stocks

def download_10k(ticker):
    """Downloads the latest 10-K filing for a ticker."""
    print(f"Downloading 10-K for {ticker}...")
    try:
        # Standardize ticker (upper case)
        ticker = ticker.upper()
        count = dl.get("10-K", ticker, limit=1)
        if count == 0:
            print(f"No 10-K found for {ticker}")
            return None
        
        # Pattern: sec_filings/sec-edgar-filings/{ticker}/10-K/*/full-submission.txt
        # The library saves as full-submission.txt usually
        search_path = os.path.join(OUTPUT_DIR, "sec-edgar-filings", ticker, "10-K", "*", "*.txt")
        files = glob.glob(search_path)
        
        # Filter for full-submission.txt if multiple
        submission_files = [f for f in files if "full-submission.txt" in f]
        if submission_files:
            return submission_files[0]
        elif files:
            return files[0]
        else:
            print(f"File downloaded but not found on disk for {ticker}??")
            return None
    except Exception as e:
        print(f"Error downloading {ticker}: {e}")
        return None

def extract_text_from_submission(file_path, max_chars=100000):
    """Parses full-submission.txt to find the primary 10-K document and extract text."""
    try:
        print(f"Parsing {file_path}...")
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        # Rough approach: Find <TYPE>10-K ... <TEXT> ... </TEXT>
        # But documents are separated by <DOCUMENT> tags.
        # We'll use regex or simple finding to locate the 10-K document block.
        
        # Regex to find the 10-K document start
        # Look for <TYPE>10-K
        # Note: Sometimes it is 10-K/A
        
        doc_start = content.find("<TYPE>10-K")
        if doc_start == -1:
            print("Could not find <TYPE>10-K tag.")
            # Fallback: Just return header or whatever
            return content[:10000] # Fallback to raw content (bad) or fail?
        
        # Find the <TEXT> tag after this type
        text_start = content.find("<TEXT>", doc_start)
        if text_start == -1:
            return ""
        
        text_end = content.find("</TEXT>", text_start)
        if text_end == -1:
            text_end = len(content)
            
        html_content = content[text_start+6:text_end]
        
        # Now parse HTML
        soup = BeautifulSoup(html_content, 'lxml')
        
        # Remove script/style
        for script in soup(["script", "style", "table"]): # Optional: remove tables to save tokens? Or keep them?
            # Keeping tables might act as noise or be good. Let's remove them for token efficiency for now?
            # Actually, tables often contain numbers. Moat is often qualitative.
            # Let's keep tables but just extract text.
            script.extract()
            
        text = soup.get_text(separator=' ')
        
        # Clean whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text[:max_chars]
        
    except Exception as e:
        print(f"Error parsing {file_path}: {e}")
        return ""

def analyze_moat(ticker, text):
    """Uses Ollama to analyze the moat."""
    if not text:
        return "Error: No text provided"
    
    print(f"Analyzing {ticker} with {MODEL_NAME}...")
    
    chat = ChatOllama(model=MODEL_NAME, temperature=0.2)
    
    system_prompt = """You are an expert financial analyst. 
    Evaluate the "Moat" (competitive advantage) of the company based on the text provided (from 10-K).
    
    Possible Ratings: WIDE, NARROW, NONE.
    
    Structure your answer:
    1. Moat Rating: [WIDE / NARROW / NONE]
    2. Executive Summary: (1 sentence)
    3. Key Moat Sources: (Brand, Network Effect, Cost, Switching Costs, Patents, etc.)
    4. Risks to Moat:
    
    If text is insufficient, state "Insufficient Data".
    """
    
    user_prompt = f"""
    Company: {ticker}
    
    Text (Excerpt):
    {text[:50000]}
    
    Analyze the moat.
    """
    
    try:
        messages = [
            ("system", system_prompt),
            ("human", user_prompt),
        ]
        response = chat.invoke(messages)
        return response.content
    except Exception as e:
        print(f"Error invoking model for {ticker}: {e}")
        return f"Error: {e}"

def main():
    print("Starting LLM Moat Analysis...")
    
    last_stocks = get_top_small_caps(DATA_PATH)
    
    results = []
    
    with open(REPORT_FILE, "w") as f:
        f.write("# Stock Moat Analysis Report\n\n")
    
    for index, row in last_stocks.iterrows():
        ticker = row['Ticker']
        print(f"\nProcessing {index+1}/{len(last_stocks)}: {ticker}")
        
        file_path = download_10k(ticker)
        
        text = ""
        if file_path:
            text = extract_text_from_submission(file_path)
            print(f"Extracted {len(text)} characters.")
        
        if len(text) < 1000:
            analysis_output = "Insufficient data or download failure."
            rating = "Unknown"
        else:
            analysis_output = analyze_moat(ticker, text)
            
            # Parse Rating
            rating_upper = analysis_output.upper()
            if "MOAT RATING: WIDE" in rating_upper: rating = "Wide"
            elif "MOAT RATING: NARROW" in rating_upper: rating = "Narrow"
            elif "MOAT RATING: NONE" in rating_upper: rating = "None"
            else: rating = "Unsure"

        results.append({
            "Ticker": ticker,
            "Moat_Rating": rating,
            "Analysis": analysis_output
        })
        
        with open(REPORT_FILE, "a") as f:
            f.write(f"## {ticker}\n")
            f.write(f"**Rating:** {rating}\n\n")
            f.write(f"{analysis_output}\n\n")
            f.write("---\n")
            
    pd.DataFrame(results).to_csv(RESULTS_CSV, index=False)
    print(f"\nAnalysis Complete. Results saved to {RESULTS_CSV}")

if __name__ == "__main__":
    main()
