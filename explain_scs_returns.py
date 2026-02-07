from langchain_community.chat_models import ChatOllama

MODEL_SENIOR = "gpt-oss:120b"

def main():
    print(f"Consulting the Chief Investment Officer ({MODEL_SENIOR}) on SCS Returns...")
    
    try:
        chat_cio = ChatOllama(model=MODEL_SENIOR, temperature=0.7)
    except Exception as e:
        print(f"Error loading model: {e}")
        return

    prompt = """
    You are a Chief Investment Officer.
    
    Situation:
    - You rated **Steelcase (SCS)** as a **Wide Moat** stock due to its global dealer network and scale.
    - The User points out: "SCS has a 10y return of -11.95%."
    - The User asks: "What is wrong with this picture? How can a Wide Moat stock have terrible returns?"
    
    Context:
    - The Office Furniture industry has faced a secular decline due to WFH/Hybrid work.
    
    TASK:
    Explain this discrepancy to the user.
    1. Define the difference between **Moat** (Competitive Advantage) and **Growth/Sector Trends**.
    2. Explain the concept of a **"Value Trap"** or **"Structurally Challenged Industry"**.
    3. Did the Moat fail? Or did the Castle (Industry) sink?
    4. Why might a Wide Moat stock still be a bad investment if the sector is shrinking?
    
    Keep the tone educational but direct.
    """
    
    print("Thinking...")
    response = chat_cio.invoke(prompt).content
    print("\nCIO RESPONSE:\n")
    print(response)

if __name__ == "__main__":
    main()
