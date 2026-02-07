# LLM Stock Moat Analysis Agent

An automated **AI Investment Committee** that evaluates the "Economic Moat" (Competitive Advantage) of companies by analyzing their 10-K filings using a multi-agent LLM pipeline.

## 🚀 Key Features

*   **Multi-Agent Committee**:
    *   **Junior Analyst** (Llama 3.3): Critiques the stock.
    *   **Senior Analyst** (GPT-OSS-120B): Critiques the stock and the Junior Analyst.
    *   **CIO (Synthesizer)**: Makes the final "Wide/Narrow/None" verdict based on the debate.
*   **Buffett-Style Analysis**: Evaluates Brand, Switching Costs, Network Effects, and Cost Advantages.
*   **Batched Inference**: Optimizes runtime for large local models.
*   **Automatic Dashboard**: Generates an interactive HTML dashboard of results.

## 📊 Executive Summary (Project Findings)

We tested this pipeline on a mix of Small-Cap and High-Growth stocks.

1.  **Moat != Returns**: A wide moat protects margins, but without sector growth (e.g., **Steelcase**), stock returns will lag.
2.  **Growth != Moat**: High growth often indicates a "Narrow Moat" (early product win) rather than a "Wide Moat". **Eli Lilly** was the rare exception (Wide Moat + High Growth) due to heavy IP.
3.  **Small Cap Reality**: Most small caps have "Narrow" or "No" moats. Wide moats in small caps are rare "mature niche" players.
4.  **Data Quality**: Identifying Moats requires deep 10-K data. Foreign issuers or OTC stocks often lack sufficient data for this pipeline.

## 📂 Documentation

*   **[Project Walkthrough](docs/walkthrough.md)**: Detailed log of the project's evolution, experiments, and findings.
*   **[Implementation Plan](docs/implementation_plan.md)**: Technical architecture and file structure.
*   **[Task List](docs/task.md)**: Execution checklist.

## 🛠️ Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/sstww/stock-moat-analysis.git
    cd stock-moat-analysis
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3.  Set up **Ollama** with the required models (`llama3.3`, `gpt-oss:120b`, or customized in `stock_analysis.py`).

## 🏃 Usage

1.  **Add Stocks**: Edit `data/growth_picks.csv` (or create your own).
2.  **Run Pipeline**:
    ```bash
    python stock_analysis.py
    python committee_analysis.py
    ```
3.  **View Dashboard**:
    Open `outputs/moat_dashboard.html` in your browser.

## ⚠️ Disclaimer
This project is for educational and research purposes only. It is not financial advice. AI models can hallucinate. Always verify with original SEC filings.
