import pandas as pd
import os
import json

# --- Configuration ---
import sys

# --- Configuration ---
RESULTS_CSV = "outputs/moat_analysis_consensus.csv"
if len(sys.argv) > 1:
    RESULTS_CSV = sys.argv[1]

OUTPUT_HTML = "outputs/moat_dashboard.html"

def generate_html(df):
    """Generates the HTML dashboard."""
    
    # Prepare data for Chart.js
    moat_counts = df['Moat_Rating'].value_counts().to_dict()
    labels = list(moat_counts.keys())
    data = list(moat_counts.values())
    
    # JSONify for JS injection
    chart_labels = json.dumps(labels)
    chart_data = json.dumps(data)
    
    # Colors for Moat Ratings
    color_map = {
        "Wide": "#10B981", # Green
        "Narrow": "#F59E0B", # Yellow/Amber
        "None": "#EF4444", # Red
        "Unsure": "#6B7280" # Gray
    }
    bg_colors = json.dumps([color_map.get(l, "#6B7280") for l in labels])

    # Generate Cards HTML
    cards_html = ""
    for _, row in df.iterrows():
        ticker = row['Ticker']
        rating = str(row['Moat_Rating']) if pd.notna(row['Moat_Rating']) else "Unknown"
        # Truncate analysis for the card, click to expand (simple version: just scrollable)
        analysis_snippet = str(row['Analysis']).replace("\n", "<br>")
        
        badge_color = "bg-gray-100 text-gray-800"
        if "Wide" in rating: badge_color = "bg-green-100 text-green-800 border-green-200"
        elif "Narrow" in rating: badge_color = "bg-yellow-100 text-yellow-800 border-yellow-200"
        elif "None" in rating: badge_color = "bg-red-100 text-red-800 border-red-200"

        cards_html += f"""
        <div class="bg-white dark:bg-slate-800 rounded-xl shadow-lg border border-slate-200 dark:border-slate-700 overflow-hidden hover:shadow-xl transition-shadow duration-300">
            <div class="p-6">
                <div class="flex justify-between items-center mb-4">
                    <h3 class="text-2xl font-bold text-slate-900 dark:text-white">{ticker}</h3>
                    <span class="px-3 py-1 rounded-full text-sm font-semibold border {badge_color}">
                        {rating}
                    </span>
                </div>
                <div class="prose dark:prose-invert max-w-none text-sm text-slate-600 dark:text-slate-300 max-h-64 overflow-y-auto pr-2 custom-scrollbar">
                    {analysis_snippet}
                </div>
            </div>
        </div>
        """

    html_template = f"""<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Moat Analysis Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        tailwind.config = {{
            darkMode: 'class',
            theme: {{
                extend: {{
                    fontFamily: {{
                        sans: ['Inter', 'sans-serif'],
                    }},
                    colors: {{
                        slate: {{
                            850: '#1e293b',
                            900: '#0f172a',
                        }}
                    }}
                }}
            }}
        }}
    </script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
        .custom-scrollbar::-webkit-scrollbar {{
            width: 6px;
        }}
        .custom-scrollbar::-webkit-scrollbar-track {{
            background: rgba(0,0,0,0.05);
        }}
        .custom-scrollbar::-webkit-scrollbar-thumb {{
            background: rgba(156, 163, 175, 0.5);
            border-radius: 3px;
        }}
        .glass {{
            background: rgba(15, 23, 42, 0.7);
            backdrop-filter: blur(10px);
        }}
    </style>
</head>
<body class="bg-slate-50 dark:bg-slate-900 min-h-screen font-sans transition-colors duration-300">

    <!-- Navbar -->
    <nav class="sticky top-0 z-50 glass border-b border-slate-200 dark:border-slate-700">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-16 items-center">
                <div class="flex items-center">
                    <span class="text-2xl font-bold bg-gradient-to-r from-blue-500 to-purple-600 bg-clip-text text-transparent">
                        Antigravity Moat Analysis
                    </span>
                </div>
                <div>
                   <button onclick="document.documentElement.classList.toggle('dark')" class="p-2 rounded-lg bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-slate-200 hover:bg-slate-300 dark:hover:bg-slate-700 transition">
                        Toggle Theme
                   </button>
                </div>
            </div>
        </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        
        <!-- Stats Row -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-10">
            <!-- Chart Card -->
            <div class="bg-white dark:bg-slate-800 rounded-2xl shadow-lg p-6 border border-slate-200 dark:border-slate-700 flex flex-col items-center justify-center">
                <h3 class="text-xl font-semibold text-slate-800 dark:text-slate-200 mb-6">Moat Rating Distribution</h3>
                <div class="w-64 h-64 relative">
                    <canvas id="moatChart"></canvas>
                </div>
            </div>

            <!-- Summary Card -->
            <div class="bg-gradient-to-br from-indigo-500 to-purple-600 rounded-2xl shadow-lg p-8 text-white flex flex-col justify-center">
                <h2 class="text-3xl font-bold mb-2">Portfolio Overview</h2>
                <p class="text-indigo-100 mb-6">Top 20 Small Cap Stocks Analysis</p>
                <div class="grid grid-cols-2 gap-4">
                    <div class="bg-white/10 rounded-xl p-4 backdrop-blur-sm">
                        <span class="block text-3xl font-bold">{len(df)}</span>
                        <span class="text-sm text-indigo-100">Stocks with Data</span>
                    </div>
                    <div class="bg-white/10 rounded-xl p-4 backdrop-blur-sm">
                        <span class="block text-3xl font-bold">{moat_counts.get('Wide', 0) + moat_counts.get('Narrow', 0)}</span>
                        <span class="text-sm text-indigo-100">Moated Companies</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Grid -->
        <h2 class="text-2xl font-bold text-slate-800 dark:text-white mb-6">Detailed Analysis</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {cards_html}
        </div>

    </main>

    <script>
        const ctx = document.getElementById('moatChart').getContext('2d');
        const moatChart = new Chart(ctx, {{
            type: 'doughnut',
            data: {{
                labels: {chart_labels},
                datasets: [{{
                    data: {chart_data},
                    backgroundColor: {bg_colors},
                    borderWidth: 0,
                    hoverOffset: 4
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: true,
                plugins: {{
                    legend: {{
                        position: 'bottom',
                        labels: {{
                            color: document.documentElement.classList.contains('dark') ? '#cbd5e1' : '#1e293b',
                            padding: 20,
                            font: {{
                                family: 'Inter',
                                size: 12
                            }}
                        }}
                    }}
                }},
                cutout: '70%',
            }}
        }});
    </script>
</body>
</html>
    """
    
    with open(OUTPUT_HTML, "w") as f:
        f.write(html_template)
    print(f"Dashboard generated at {os.path.abspath(OUTPUT_HTML)}")

def main():
    if not os.path.exists(RESULTS_CSV):
        print(f"Error: {RESULTS_CSV} not found.")
        return

    df = pd.read_csv(RESULTS_CSV)
    
    # Filter out Unknowns
    df_filtered = df[df['Moat_Rating'] != 'Unknown'].copy()
    
    if df_filtered.empty:
        print("No valid data found to visualize.")
        # Fallback: Visualize everything even unknown? No, user asked to exclude.
        # But if EVERYTHING is unknown, dashboard will be empty.
        # Let's verify we have at least one HLF.
    
    print(f"Generating dashboard for {len(df_filtered)} stocks...")
    generate_html(df_filtered)

if __name__ == "__main__":
    main()
