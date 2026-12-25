&lt;div align=&quot;center&quot;&gt;

# 🍽️ ByteBite — Global Restaurant Market BI

**An interactive Plotly Dash Business Intelligence web app analyzing 9,551 restaurants across 15 countries and 141 cities — deployed live on Plotly Cloud.**

[](https://bytebite.plotly.app/)
[Python 3.11](https://www.google.com/search?q=https%3A%2F%2Fwww.python.org%2F)
[Plotly Dash](https://www.google.com/search?q=https%3A%2F%2Fdash.plotly.com%2F)
[uv](https://www.google.com/search?q=https%3A%2F%2Fdocs.astral.sh%2Fuv%2F)

[Ruff](https://www.google.com/search?q=https%3A%2F%2Fdocs.astral.sh%2Fruff%2F)
[Pytest](https://www.google.com/search?q=https%3A%2F%2Fdocs.pytest.org%2F)
[](https://bytebite.plotly.app/)
[License: MIT](https://www.google.com/search?q=LICENSE)

[](https://bytebite.plotly.app/)

[Live Dashboard](https://bytebite.plotly.app/) · [Key Findings](#-verified-key-findings) · [Architecture](#-architecture) · [Local Setup](#-local-setup-windows-powershell--uv) · [Deployment](#-plotly-cloud-deployment)

&lt;/div&gt;

> [!NOTE]
> **Status & Data Transparency:** ByteBite is **live and publicly accessible** at [bytebite.plotly.app](https://bytebite.plotly.app/) with zero sign-in required. Two real-world dataset quirks are surfaced transparently inside the app rather than hidden:
> - **Null Island (`0.0, 0.0`):** `497` rows (`5.20%` of the full dataset; `213` among rated-only venues) are excluded from geographic mapping.
> - **No Free-Text Reviews:** Level 3 Task 1 asks to analyze text reviews; because the Cognifyz CSV provides categorical `Rating text` labels (`Excellent` through `Not rated`), the app analyzes those verified labels directly.

## 👥 Who This Is For

| Audience | What ByteBite Delivers |
| --- | --- |
| **Business Analysts & Decision Makers** | Instant KPI receipt card (*Restaurants, Avg Rating, Online Delivery, Table Booking, Median/Mean Votes*), cross-filtering by Country / Price Tier / Service flags, Simpson's Paradox toggle, and one-click CSV export. |
| **Data Analysts & Internship Reviewers** | Modular Python engine (`analytics.py`), standalone per-level scripts (`level1_analysis.py`–`level3_analysis.py`), exact Pearson `r` & Spearman `ρ` correlations, Ruff linting, pytest unit tests, and `/healthz` monitoring endpoint. |

## ✨ Dashboard Walkthrough

&lt;table&gt;
  &lt;tr&gt;
    &lt;td width=&quot;50%&quot; valign=&quot;top&quot;&gt;
      &lt;h3&gt;📊 Tab 1 · &lt;code&gt;The market&lt;/code&gt; (Level 1)&lt;/h3&gt;
      &lt;p&gt;Top cuisines treemap, top cities by outlet count vs. average rating (min. 10 outlets), price range share breakdown, and Online Delivery rating impact with the live &lt;strong&gt;Exclude Unrated (0.0)&lt;/strong&gt; Simpson&#39;s Paradox toggle.&lt;/p&gt;
    &lt;/td&gt;
    &lt;td width=&quot;50%&quot; valign=&quot;top&quot;&gt;
      &lt;h3&gt;🗺️ Tab 2 · &lt;code&gt;Ratings and map&lt;/code&gt; (Level 2)&lt;/h3&gt;
      &lt;p&gt;Aggregate rating band distribution, most common vs. highest-rated cuisine combinations (min. 5 outlets), interactive globe map excluding Null Island coordinates, and Top Restaurant Chains table.&lt;/p&gt;
    &lt;/td&gt;
  &lt;/tr&gt;
  &lt;tr&gt;
    &lt;td width=&quot;50%&quot; valign=&quot;top&quot;&gt;
      &lt;h3&gt;📈 Tab 3 · &lt;code&gt;Votes and price&lt;/code&gt; (Level 3)&lt;/h3&gt;
      &lt;p&gt;Categorical &lt;code&gt;Rating text&lt;/code&gt; distribution and label lengths, Votes vs. Aggregate Rating scatter plot (SVG-rendered for universal browser support) with live Pearson &lt;code&gt;r&lt;/code&gt; / Spearman &lt;code&gt;ρ&lt;/code&gt;, price-tier service adoption, and Top 10 Most-Voted outlets.&lt;/p&gt;
    &lt;/td&gt;
    &lt;td width=&quot;50%&quot; valign=&quot;top&quot;&gt;
      &lt;h3&gt;🔎 Tab 4 · &lt;code&gt;Every restaurant&lt;/code&gt; (Explorer)&lt;/h3&gt;
      &lt;p&gt;Searchable, sortable 10-column native DataTable sized cleanly for desktop viewports with zero horizontal overflow, plus one-click &lt;strong&gt;Download Filtered CSV&lt;/strong&gt; export for any active filter slice.&lt;/p&gt;
    &lt;/td&gt;
  &lt;/tr&gt;
&lt;/table&gt;

## 📈 Verified Key Findings

| Level | Task | Verified Finding (`9,551` Total / `7,403` Rated-Only) |
| --- | --- | --- |
| **Level 1** | Top Cuisines | **North Indian** (`41.46%`), **Chinese** (`28.64%`), **Fast Food** (`20.79%`) |
| **Level 1** | City Analysis | Highest volume: **New Delhi** (`5,473`); highest avg rating (`>= 10` outlets): **London** (`4.54`) |
| **Level 1** | Price Range | All rows: Budget `46.53%`, Mid-Range `32.59%`, Upscale `14.74%`, Fine Dining `6.14%` |
| **Level 1** | Online Delivery | `25.66%` offer delivery. **Simpson's Paradox:** All rows → Yes `3.25` vs No `2.47` (`+0.78`); Rated-only → Yes `3.38` vs No `3.47` (`-0.09`). |
| **Level 2** | Ratings & Votes | Mean votes `156.91` (median `31`). Rated mode: `3.2`; overall mode: `0.0` (`2,148` unrated). |
| **Level 2** | Restaurant Chains | `734` multi-outlet brands overall (`562` rated-only); top volume: **Cafe Coffee Day** (`83`), **Domino's Pizza** (`79`). |
| **Level 3** | Votes Correlation | All rows: Pearson `r = 0.3137`, Spearman `ρ = 0.8462` (skewed by viral outlets like **Toit** at `10,934` votes). Rated-only: `r = 0.409`, `ρ = 0.682`. |
| **Level 3** | Price vs. Services | Delivery peaks at Tier 2 (`41.31%`); Table Booking climbs sharply to Tier 3 (`45.74%`) and Tier 4 (`46.76%`). |

&lt;details&gt;
&lt;summary&gt;&lt;strong&gt;🔍 Deep Dive: Why Does Online Delivery Flip Ratings?&lt;/strong&gt;&lt;/summary&gt;

Unrated restaurants (`Aggregate rating = 0.0`) disproportionately lack online delivery. When those `2,148` unrated venues are averaged in, the "No Delivery" group drops to **2.47**, making delivery look `+0.78` points better. Toggling **Exclude Unrated (0.0)** inside ByteBite isolates the `7,403` actually rated restaurants and flips the result: **No Delivery (`3.47`) edges out Delivery (`3.38`)**.

&lt;/details&gt;

## 🏗️ Architecture

```mermaid
flowchart LR
    CSV["Cognifyz CSV\n(9,551 rows · 21 cols)"] --> Engine["analytics.py\n(Clean · Map · Flag)"]
    Engine --> Scripts["level1–3_analysis.py\n(Standalone Reports)"]
    Engine --> App["app.py\n(Plotly Dash + /healthz)"]
    App --> Cloud["Plotly Cloud\n(bytebite.plotly.app)"]
```

```mermaid
flowchart TB
    Filters["Global Cross-Filters\nCountry · Price · Delivery · Booking · Unrated Toggle"] --> FilterFn["filter_restaurants()"]
    FilterFn --> KPI["Receipt KPI Card\n(5 Live Metrics)"]
    FilterFn --> T1["The market\n(Level 1)"]
    FilterFn --> T2["Ratings and map\n(Level 2)"]
    FilterFn --> T3["Votes and price\n(Level 3)"]
    FilterFn --> T4["Every restaurant\n(Search + CSV Export)"]
```

## 📁 Portable Project Structure

```text
ByteBite/
├── assets/
│   └── style.css               # Auto-loaded Dash stylesheet
├── data/
│   └── restaurants.csv         # Cognifyz restaurant dataset (~2.2 MB)
├── tests/
│   └── test_analytics.py       # Pytest unit tests
├── .gitignore                  # Excludes .venv/, caches, .env
├── .python-version             # Pins Python 3.11 for uv
├── pyproject.toml              # Project metadata & Ruff rules
├── uv.lock                     # Locked reproducible dependencies
├── requirements.txt            # Production deps for Plotly Cloud
├── analytics.py                # Shared cleaning & Level 1–3 engine
├── app.py                      # Main Plotly Dash app + /healthz
├── level1_analysis.py          # Standalone Level 1 submission script
├── level2_analysis.py          # Standalone Level 2 submission script
├── level3_analysis.py          # Standalone Level 3 submission script
└── README.md
```

## 🚀 Local Setup (Windows PowerShell + `uv`)

```powershell
# 1. Clone and enter project
git clone <your-repo-url>
cd ByteBite

# 2. Create .venv & install exact locked dependencies
uv sync --dev
.venv\Scripts\Activate.ps1

# 3. Quality checks & standalone per-level scripts
ruff check .
python -m pytest -v
python level1_analysis.py
python level2_analysis.py
python level3_analysis.py

# 4. Run the dashboard locally
python app.py
```

Open `http://127.0.0.1:8050` (health check at `http://127.0.0.1:8050/healthz`).

## ☁️ Plotly Cloud Deployment

1. Sync `requirements.txt` whenever dependencies change:
   ```powershell
   uv export --no-dev --no-hashes -o requirements.txt
   ```
2. Sign in at [cloud.plotly.com](https://cloud.plotly.com/) → **Publish**.
3. Upload the `ByteBite` folder (total size stays well under `80 MiB`; `.venv/` is ignored via `.gitignore`).
4. Set **Main file** to `app.py` and **Python version** to `3.11`, click **Publish**, and enable **Public** sharing.

## 🗺️ Roadmap

- [x] Standalone per-level internship scripts (Levels 1–3)
- [x] Interactive 4-tab Plotly Dash BI dashboard with Simpson's Paradox toggle
- [x] Public Plotly Cloud deployment (`bytebite.plotly.app`)
- [x] SVG scatter rendering fix & desktop-width explorer table QA
- [ ] Optional GitHub Actions CI (`ruff check .` + `pytest -v`)
- [ ] Cosmetic alignment: white background frame on Level 1 treemap & Price Tier legend sort (`1 → 2 → 3 → 4`)

## 🤝 Contributing

Contributions, bug reports, and polish PRs are welcome! Open an issue or fork the repo, run `ruff check .` and `python -m pytest -v`, and submit a pull request.

---

&lt;div align=&quot;center&quot;&gt;

Built by **Riddhima Singh** for the **Cognifyz Technologies Data Analysis Internship** · [Live App](https://bytebite.plotly.app/)

`#cognifyztechnologies` `#cognifyz` `#cognifyztech` `#DataAnalysis` `#PlotlyDash`

&lt;/div&gt;