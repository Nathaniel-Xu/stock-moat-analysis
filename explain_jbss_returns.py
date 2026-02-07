from langchain_community.chat_models import ChatOllama

MODEL_SENIOR = "gpt-oss:120b"

def main():
    print(f"Consulting the Chief Investment Officer ({MODEL_SENIOR}) on JBSS Returns...")
    
    try:
        chat_cio = ChatOllama(model=MODEL_SENIOR, temperature=0.7)
    except Exception as e:
        print(f"Error loading model: {e}")
        return

    prompt = """
    You are a Chief Investment Officer.
    
    Situation:
    - You rated **John B. Sanfilippo & Son (JBSS)** as a **Narrow Moat** stock (Vertical integration, Retailer relationships).
    - The User points out: "JBSS Returns: -14% (1y), -8% (5y), +33% (10y)."
    - Context from Research: JBSS is facing a "Commodity Squeeze" (Walnut prices +97%, Pecan prices elevated) and weak consumer demand. Margins are compressed.
    
    TASK:
    Explain this performance to the user.
    1. **Commodity Cyclicality**: Explain how agricultural stocks (Nuts) are beholden to crop cycles and input costs.
    2. **Moat Limitations**: Why a "Narrow Moat" (Retailer ties) cannot protecting against raw material price spikes (e.g., Walnuts going from $870 to $1720/ton).
    3. **The "Squeeze"**: Input costs up, Consumer pricing power limited -> Margins crush -> Stock drops.
    4. **Long Term View**: Is +33% in 10y (3% CAGR) a sign of a bad business or just a slow-growth staple?
    
    Keep it concise and educational. Use the term "Commodity Cyclical".
    """
    
    print("Thinking...")
    response = chat_cio.invoke(prompt).content
    print("\nCIO RESPONSE:\n")
    print(response)

if __name__ == "__main__":
    main()
