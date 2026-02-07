import pandas as pd
import re
import sys

# Default filenames (can be overridden)
REPORT_FILE = "moat_analysis_report_120b.md"
CSV_FILE = "moat_analysis_results_120b.csv"

if len(sys.argv) > 1:
    REPORT_FILE = sys.argv[1]
if len(sys.argv) > 2:
    CSV_FILE = sys.argv[2]

def parse_rating_from_text(text):
    """
    Heuristics to extract a moat rating from the analysis text.
    """
    text_lower = text.lower()
    
    # Strong signals
    if "wide moat" in text_lower or "strong moat" in text_lower or "very strong moat" in text_lower:
        return "Wide"
    if "narrow moat" in text_lower or "moderate moat" in text_lower or "moderate to strong" in text_lower:
        return "Narrow"
    if "no moat" in text_lower or "weak moat" in text_lower or "lack of a moat" in text_lower:
        return "None"
        
    # Fallback to "Unsure" if ambiguous
    return "Unsure"

def main():
    print("Repairing CSV from Report...")
    
    try:
        with open(REPORT_FILE, "r") as f:
            content = f.read()
    except FileNotFoundError:
        print("Report file not found!")
        return

    # Split into sections by stock header "## Ticker"
    # Regex lookahead to split
    sections = re.split(r'^##\s+(\w+)', content, flags=re.MULTILINE)
    
    # sections[0] is preamble
    # sections[1] is Ticker1, sections[2] is Body1, sections[3] is Ticker2...
    
    data = []
    
    # Iterate pairs
    for i in range(1, len(sections), 2):
        ticker = sections[i]
        body = sections[i+1]
        
        # Clean body
        body = body.strip()
        
        # Check for insufficient data
        if "Insufficient data" in body or "No 10-K" in body:
            rating = "Unknown"
        else:
            # Parse rating
            rating = parse_rating_from_text(body)
            
        print(f"Parsed {ticker}: {rating}")
        
        data.append({
            "Ticker": ticker,
            "Moat_Rating": rating,
            "Analysis": body
        })
        
    df = pd.DataFrame(data)
    df.to_csv(CSV_FILE, index=False)
    print(f"Saved {len(df)} records to {CSV_FILE}")

if __name__ == "__main__":
    main()
