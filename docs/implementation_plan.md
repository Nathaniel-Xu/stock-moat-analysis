# Implementation Plan - Project Cleanup & GitHub Export (Executed)

## Goal
Separate code from data/artifacts to prepare for a clean GitHub repository release.

## New Directory Structure
```
llm_moat_analysis/
├── data/                  # Input data & large files
│   ├── growth_picks.csv
│   └── sec_filings/       # Downloaded 10-Ks (GitIgnored)
├── outputs/               # Generated reports & CSVs (GitIgnored)
│   ├── moat_analysis_*.csv
│   ├── moat_dashboard.html
│   └── ...
├── src/                   # (Optional, or keep scripts in root)
├── .gitignore             # Excludes data/, outputs/, .venv/
├── requirements.txt       # Dependencies
└── *.py                   # Scripts updated to use new paths
```

## Step 1: File Organization
1.  Create `data/` and `outputs/`.
2.  Move `growth_picks.csv` -> `data/`.
3.  Move `sec_filings/` -> `data/sec_filings/`.
4.  Move all results (`*.csv`, `*.md`, `*.html`) -> `outputs/`.

## Step 2: Code Refactoring
Update paths in the following scripts:
*   [ ] `stock_analysis.py`:
    *   Input: `data/growth_picks.csv`
    *   Output: `outputs/moat_analysis_...`
    *   SEC Dir: `data/sec_filings`
*   [ ] `committee_analysis.py`:
    *   Input: `outputs/...`
    *   Output: `outputs/...`
*   [ ] `generate_dashboard.py`:
    *   Input: `outputs/moat_analysis_consensus.csv`
    *   Output: `outputs/moat_dashboard.html`
*   [ ] `repair_consensus.py`:
    *   Paths -> `outputs/...`

## Step 3: Git Setup
*   Create `.gitignore`.
*   Generate `requirements.txt`.

## Verification
*   Run `generate_dashboard.py` (easiest check) to ensure it finds the CSV in `outputs/` and generates HTML in `outputs/`.
