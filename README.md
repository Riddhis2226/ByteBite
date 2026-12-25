<div align="center">

# 🍽️ ByteBite — Global Restaurant Market BI

**An interactive Plotly Dash business intelligence app analyzing 9,551 restaurants across 15 countries and 141 cities, deployed live on Plotly Cloud.**

[![Live App](https://img.shields.io/badge/Live_App-bytebite.plotly.app-C8231B)](https://bytebite.plotly.app/)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Plotly Dash](https://img.shields.io/badge/Plotly-Dash-3F4F75?logo=plotly&logoColor=white)](https://dash.plotly.com/)
[![uv](https://img.shields.io/badge/packaging-uv-6E56CF)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/lint-Ruff-261230)](https://docs.astral.sh/ruff/)
[![Pytest](https://img.shields.io/badge/tests-Pytest-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)

<!-- Add a dashboard screenshot here, e.g. ![ByteBite dashboard](docs/screenshot.png) -->

[Live Dashboard](https://bytebite.plotly.app/) · [Key Findings](#-key-findings) · [Architecture](#-architecture) · [Local Setup](#-local-setup-windows-powershell--uv) · [Deployment](#-plotly-cloud-deployment)

</div>

> [!NOTE]
> **Status and data transparency:** ByteBite is **live and public** at [bytebite.plotly.app](https://bytebite.plotly.app/) with no sign-in. Two dataset quirks are surfaced openly:
> - **Null Island (`0.0, 0.0`):** `497` rows (`5.20%` of the dataset; `213` among rated venues) are excluded from the map.
> - **No free-text reviews:** Level 3 Task 1 asks for text review analysis. The Cognifyz CSV only has categorical `Rating text` labels (`Excellent` through `Not rated`), so the app analyzes those labels.

## 👥 Who This Is For

| Audience | What ByteBite delivers |
| --- | --- |
| **Business analysts and decision makers** | A live "Your order" KPI ticket, filters for country, city, price tier, delivery and booking, an unrated-venue toggle, one-click reset and CSV export. |
| **Data analysts and internship reviewers** | All 11 tasks across three levels, a shared analysis module (`analytics.py`), standalone per-level scripts, Pearson `r` and Spearman `ρ` correlations, Ruff, pytest and a `/healthz` endpoint. |

## ✨ Dashboard Walkthrough

The KPI ticket shows restaurant count, average rating (rated venues only), online delivery and table booking rates, and median and mean votes. Rating, delivery and booking are compared against the full dataset. Filters persist for the browser session, and the city list follows the selected countries.

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>📊 <code>The market</code> (Level 1)</h3>
      <p>Cuisine treemap, top cities by outlet count and by average rating (min. 10 outlets), price range breakdown, and online delivery rating impact with the <strong>Exclude Unrated (0.0)</strong> toggle.</p>
    </td>
    <td width="50%" valign="top">
      <h3>🗺️ <code>Ratings and map</code> (Level 2)</h3>
      <p>Rating band distribution, most common and highest-rated cuisine combinations (min. 5 outlets), top restaurant chains, and a draggable globe that opens facing the current selection. Large selections are plotted as a random sample of 3,000 points.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>📈 <code>Votes and price</code> (Level 3)</h3>
      <p><code>Rating text</code> distribution and label lengths, a votes vs. rating scatter (SVG, no WebGL needed) with Pearson <code>r</code> and Spearman <code>ρ</code>, service adoption by price tier, and the 10 most-voted restaurants.</p>
    </td>
    <td width="50%" valign="top">
      <h3>🔎 <code>Every restaurant</code> (Explorer)</h3>
      <p>Searchable, sortable table of every filtered row. <strong>Download Filtered CSV</strong> follows the global filters, column searches and sort order.</p>
    </td>
  </tr>
</table>

## 📈 Key Findings

Full dataset: `9,551` restaurants. Rated only: `7,403`.

| Level | Topic | Finding |
| --- | --- | --- |
| 1 | Top cuisines | **North Indian** (`41.46%`), **Chinese** (`28.64%`), **Fast Food** (`20.79%`) |
| 1 | City analysis | Most restaurants: **New Delhi** (`5,473`). Highest average rating (10+ outlets): **London** (`4.54`) |
| 1 | Price range | Budget `46.53%`, Mid-Range `32.59%`, Upscale `14.74%`, Fine Dining `6.14%` |
| 1 | Online delivery | `25.66%` offer it. All rows: Yes `3.25` vs. No `2.47`. Rated only: Yes `3.38` vs. No `3.47` |
| 2 | Ratings and votes | Mean votes `156.91`, median `31`. Rated mode `3.2`; overall mode `0.0` (`2,148` unrated) |
| 2 | Restaurant chains | `734` multi-outlet brands (`562` rated only). Largest: **Cafe Coffee Day** (`83`), **Domino's Pizza** (`79`) |
| 3 | Votes correlation | All rows: `r = 0.314`, `ρ = 0.846`. Rated only: `r = 0.409`, `ρ = 0.682` |
| 3 | Price vs. services | Delivery peaks at Tier 2 (`41.31%`). Table booking reaches `45.74%` at Tier 3 and `46.76%` at Tier 4 |

Votes are heavily skewed by a few very popular outlets (for example **Toit**, with `10,934` votes). This weakens the linear Pearson measure, while the rank-based Spearman measure is much less sensitive to it.

<details>
<summary><strong>🔍 Deep dive: why does the online delivery result flip?</strong></summary>

Unrated restaurants (`Aggregate rating = 0.0`) disproportionately lack online delivery. Averaging those `2,148` zeros in pulls the "No delivery" group down to **2.47**, so delivery appears `0.78` points better. Turning on **Exclude Unrated (0.0)** leaves the `7,403` rated restaurants and reverses the result: **no delivery (`3.47`) edges out delivery (`3.38`)**. This is a form of Simpson's paradox.

</details>

## 🧱 Architecture

```mermaid
flowchart LR
    CSV["Cognifyz CSV<br/>9,551 rows, 21 columns"] --> Engine["analytics.py<br/>clean, map, flag"]
    Engine --> Scripts["level1–3_analysis.py<br/>standalone reports"]
    Engine --> App["app.py<br/>Plotly Dash + /healthz"]
    App --> Cloud["Plotly Cloud<br/>bytebite.plotly.app"]
```

```mermaid
flowchart TB
    Filters["Global filters<br/>country, city, price, delivery, booking, unrated"] --> FilterFn["get_filtered()<br/>cached filter_restaurants() + city"]
    FilterFn --> KPI["KPI ticket"]
    FilterFn --> T1["The market"]
    FilterFn --> T2["Ratings and map"]
    FilterFn --> T3["Votes and price"]
    FilterFn --> T4["Every restaurant<br/>search + CSV export"]
```

## 📁 Project Structure

```text
ByteBite/
├── assets/
│   └── style.css               # Auto-loaded Dash stylesheet
├── data/
│   └── restaurants.csv         # Cognifyz restaurant dataset
├── tests/
│   └── test_analytics.py       # Pytest unit tests
├── .gitignore
├── .python-version             # Pins Python 3.11 for uv
├── pyproject.toml              # Project metadata and Ruff rules
├── uv.lock                     # Locked dependencies
├── requirements.txt            # Production dependencies for Plotly Cloud
├── plotly-cloud.toml           # Plotly Cloud configuration
├── analytics.py                # Shared cleaning and analysis
├── app.py                      # Dash app and /healthz
├── level1_analysis.py          # Level 1 submission script
├── level2_analysis.py          # Level 2 submission script
├── level3_analysis.py          # Level 3 submission script
└── README.md
```

## 🚀 Local Setup (Windows PowerShell + `uv`)

```powershell
# 1. Clone and enter the project
git clone https://github.com/Riddhis2226/ByteBite.git
cd ByteBite

# 2. Create .venv and install locked dependencies
uv sync --dev
.venv\Scripts\Activate.ps1

# 3. Quality checks and per-level scripts
ruff check .
python -m pytest -v
python level1_analysis.py
python level2_analysis.py
python level3_analysis.py

# 4. Run the dashboard
python app.py
```

Open `http://127.0.0.1:8050` (health check at `http://127.0.0.1:8050/healthz`).

## 🌐 Plotly Cloud Deployment

1. Re-export `requirements.txt` whenever dependencies change:
   ```powershell
   uv export --no-dev --no-hashes -o requirements.txt
   ```
2. Sign in at [cloud.plotly.com](https://cloud.plotly.com/) and choose **Publish**.
3. Upload the `ByteBite` folder without `.venv/`.
4. Set **Main file** to `app.py` and **Python version** to `3.11`, publish, and enable **Public** sharing.

## 🛣️ Roadmap

- [x] Standalone scripts for Levels 1–3
- [x] Four-tab dashboard with the unrated-venue toggle
- [x] Public deployment on Plotly Cloud
- [x] SVG scatter rendering, so charts work without WebGL
- [ ] GitHub Actions CI (`ruff check .` and `pytest -v`)

## 🤝 Contributing

Issues and pull requests are welcome. Run `ruff check .` and `python -m pytest -v` before submitting.

---

<div align="center">

Built by **Riddhima Singh** for the **Cognifyz Technologies Data Analysis Internship** · [Live App](https://bytebite.plotly.app/)

`#cognifyztechnologies` `#cognifyz` `#cognifyztech` `#DataAnalysis` `#PlotlyDash`

</div>
