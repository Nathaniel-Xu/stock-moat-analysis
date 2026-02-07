from langchain_community.chat_models import ChatOllama
import pandas as pd

MODEL_SENIOR = "gpt-oss:120b"

def main():
    print(f"Consulting the Chief Investment Officer ({MODEL_SENIOR})...")
    
    try:
        chat_cio = ChatOllama(model=MODEL_SENIOR, temperature=0.7) # Slightly higher temp for creative synthesis
    except Exception as e:
        print(f"Error loading model: {e}")
        return

    prompt = """
    You are a Chief Investment Officer specializing in "Moat" analysis (sustainable competitive advantages).
    You just finished analyzing 20 top Small Cap stocks. The result was:
    - 1 Wide Moat (Steelcase - SCS)
    - 8 Narrow Moats
    - 1 No Moat
    - 10 Insufficient Data
    
    The user asks: "Is it inherent to small-cap stocks that they lack wide moats? Is being small synonymous with 'still establishing themselves' and thus having no wide moat yet?"
    
    TASK:
    Answer this question based on:
    1. The data we saw (e.g., Steelcase is small-cap but has a wide moat - why? Is it young or just a niche leader?).
    2. General investment theory (Buffett/Morningstar methodology).
    
    Discuss:
    - The difference between "Early Stage" small caps vs. "Mature Niche" small caps.
    - Examples of how a small company *could* have a wide moat (e.g., network effect in a specific vertical, regulatory monopoly).
    - Why most small caps indeed only have "Narrow" or "No" moats.
    
    Keep the answer insightful, nuanced, and concise (3-4 paragraphs).
    """
    
    print("Thinking...")
    response = chat_cio.invoke(prompt).content
    print("\nCIO RESPONSE:\n")
    print(response)

if __name__ == "__main__":
    main()
