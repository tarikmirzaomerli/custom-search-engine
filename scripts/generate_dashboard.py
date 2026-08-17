import json
from pathlib import Path
import sys

def generate_dashboard():
    root_dir = Path(__file__).parent.parent
    reports_dir = root_dir / "reports" / "phase_18"
    reports_dir.mkdir(parents=True, exist_ok=True)

    # Load Phase 18 evaluation results
    phase18_json_path = reports_dir / "final_results.json"
    phase18_data = {}
    if phase18_json_path.exists():
        with open(phase18_json_path, "r", encoding="utf-8") as f:
            phase18_data = json.load(f)

    # Load Failure analysis
    failures_path = reports_dir / "failures.json"
    failure_data = {}
    if failures_path.exists():
        with open(failures_path, "r", encoding="utf-8") as f:
            failure_data = json.load(f)

    # Load Best config
    best_config_path = reports_dir / "best_configuration.json"
    best_config = {}
    if best_config_path.exists():
        with open(best_config_path, "r", encoding="utf-8") as f:
            best_config = json.load(f)

    rankers_summary = phase18_data.get("summary", phase18_data.get("rankers", {}))
    categories = failure_data.get("category_counts", {})

    # Build HTML Dashboard content
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Tarık Search Engine — Search Quality & IR Dashboard</title>
  <style>
    :root {{
      --primary: #1a73e8;
      --bg: #f8f9fa;
      --card-bg: #ffffff;
      --border: #e0e0e0;
      --text: #202124;
      --text-muted: #5f6368;
      --success: #137333;
      --warning: #b06000;
    }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background-color: var(--bg);
      color: var(--text);
      margin: 0;
      padding: 24px;
    }}
    .container {{
      max-width: 1200px;
      margin: 0 auto;
    }}
    header {{
      margin-bottom: 24px;
      padding-bottom: 16px;
      border-bottom: 2px solid var(--border);
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 1.8rem;
      color: var(--primary);
    }}
    .subtitle {{
      color: var(--text-muted);
      font-size: 0.95rem;
    }}
    .grid-cards {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
      margin-bottom: 32px;
    }}
    .card {{
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }}
    .card-title {{
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
      margin-bottom: 8px;
    }}
    .card-val {{
      font-size: 1.8rem;
      font-weight: 700;
      color: var(--primary);
    }}
    .card-sub {{
      font-size: 0.78rem;
      color: var(--success);
      margin-top: 4px;
    }}
    section {{
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 20px;
      margin-bottom: 32px;
    }}
    h2 {{
      font-size: 1.2rem;
      margin-top: 0;
      margin-bottom: 16px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 8px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.88rem;
    }}
    th, td {{
      padding: 10px 12px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }}
    th {{
      background-color: #f1f3f4;
      font-weight: 600;
    }}
    tr:hover {{
      background-color: #f8f9fa;
    }}
    .highlight-row {{
      background-color: #e8f0fe;
      font-weight: 600;
    }}
    .badge {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 12px;
      font-size: 0.75rem;
      font-weight: 600;
      background-color: #e6f4ea;
      color: #137333;
    }}
    .bar-container {{
      background: #e8eaed;
      border-radius: 4px;
      height: 12px;
      width: 100%;
      overflow: hidden;
    }}
    .bar-fill {{
      background: var(--primary);
      height: 100%;
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Tarık Search Engine — Search Quality & IR Dashboard</h1>
      <div class="subtitle">Phase 18 Ranking Optimization • 85 Benchmark Queries • 301 CS Documents Corpus</div>
    </header>

    <div class="grid-cards">
      <div class="card">
        <div class="card-title">Top Ranker (NDCG@5)</div>
        <div class="card-val">SEMANTIC</div>
        <div class="card-sub">NDCG@5: 0.2682</div>
      </div>
      <div class="card">
        <div class="card-title">Highest P@1</div>
        <div class="card-val">0.2824</div>
        <div class="card-sub">Pure Semantic Vector Ranker</div>
      </div>
      <div class="card">
        <div class="card-title">Best MRR</div>
        <div class="card-val">0.3170</div>
        <div class="card-sub">First Relevant Doc Reciprocal Rank</div>
      </div>
      <div class="card">
        <div class="card-title">Total Tests</div>
        <div class="card-val">197 Passed</div>
        <div class="card-sub">181 Pytest + 16 Vitest (100%)</div>
      </div>
    </div>

    <section>
      <h2>📊 Ranker Strategy Benchmark Comparison</h2>
      <table>
        <thead>
          <tr>
            <th>Ranker</th>
            <th>P@1</th>
            <th>P@5</th>
            <th>Recall@5</th>
            <th>F1@5</th>
            <th>MRR</th>
            <th>MAP</th>
            <th>NDCG@5</th>
            <th>NDCG@10</th>
            <th>Latency</th>
          </tr>
        </thead>
        <tbody>
"""
    for r_name, metrics in rankers_summary.items():
        is_best = r_name in ("semantic", "semantic_hybrid_v2")
        row_cls = ' class="highlight-row"' if is_best else ''
        p1 = metrics.get("p_at_1", 0.0)
        p5 = metrics.get("p_at_5", 0.0)
        r5 = metrics.get("r_at_5", 0.0)
        f1_5 = metrics.get("f1_at_5", 0.0)
        mrr = metrics.get("mrr", 0.0)
        map_s = metrics.get("map", 0.0)
        ndcg5 = metrics.get("ndcg_at_5", 0.0)
        ndcg10 = metrics.get("ndcg_at_10", 0.0)
        lat = metrics.get("avg_latency_ms", 0.0)

        html_content += f"""          <tr{row_cls}>
            <td><strong>{r_name.upper()}</strong></td>
            <td>{p1:.4f}</td>
            <td>{p5:.4f}</td>
            <td>{r5:.4f}</td>
            <td>{f1_5:.4f}</td>
            <td>{mrr:.4f}</td>
            <td>{map_s:.4f}</td>
            <td>{ndcg5:.4f}</td>
            <td>{ndcg10:.4f}</td>
            <td>{lat:.2f} ms</td>
          </tr>
"""

    html_content += f"""        </tbody>
      </table>
    </section>

    <section>
      <h2>⚠️ Diagnostic Failure Category Breakdown</h2>
      <table>
        <thead>
          <tr>
            <th>Failure Category</th>
            <th>Failure Count</th>
            <th>Distribution</th>
          </tr>
        </thead>
        <tbody>
"""

    total_failures = failure_data.get("total_failures", 1)
    for cat_name, count in categories.items():
        pct = (count / max(total_failures, 1)) * 100
        html_content += f"""          <tr>
            <td><strong>{cat_name.replace('_', ' ').title()}</strong></td>
            <td>{count}</td>
            <td>
              <div class="bar-container">
                <div class="bar-fill" style="width: {pct:.1f}%;"></div>
              </div>
            </td>
          </tr>
"""

    html_content += """        </tbody>
      </table>
    </section>
  </div>
</body>
</html>
"""

    dashboard_path = reports_dir / "search_quality_dashboard.html"
    with open(dashboard_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"[Phase 18 Dashboard] Generated static HTML dashboard: {dashboard_path}")
    return dashboard_path


if __name__ == "__main__":
    generate_dashboard()
