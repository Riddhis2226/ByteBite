"""ByteBite — Global Restaurant Market BI Dashboard (Plotly Dash + Plotly Cloud).

Built on the Cognifyz Technologies Data Analysis dataset, covering all 11 tasks
across Level 1, Level 2, and Level 3 plus a searchable, exportable Data Explorer.
"""

from __future__ import annotations

from functools import lru_cache

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, dash_table, dcc, html, no_update
from flask import jsonify

from analytics import (
    PRICE_TIER_MAP,
    city_analysis,
    cuisine_combinations,
    filter_restaurants,
    geo_valid_points,
    load_dataset,
    online_delivery_summary,
    price_range_distribution,
    price_vs_services,
    rating_distribution,
    rating_text_summary,
    restaurant_chains,
    top_cuisines,
    votes_correlation,
)

# ---------------------------------------------------------------------------
# Dark Slate BI Palette & Chart Defaults
# ---------------------------------------------------------------------------

PRIMARY, SECONDARY, ACCENT = "#C8231B", "#0B6E4F", "#F2A007"  # chili, basil, saffron
MUTED, SUCCESS, DANGER = "#6B5A70", "#0B6E4F", "#C8231B"
BG_CARD, BG_SURFACE, BORDER = "#FFFFFF", "#EEF3EF", "#D5DED8"
GRID_COLOR, TEXT_MAIN = "#E6ECE8", "#2B1330"
HEAT = [ACCENT, PRIMARY, TEXT_MAIN]

CHART_FONT = {
    "family": "Figtree, sans-serif",
    "size": 12,
    "color": TEXT_MAIN,
}

# ---------------------------------------------------------------------------
# Load Dataset Once at Startup
# ---------------------------------------------------------------------------

RAW_DF = load_dataset()
ALL_COUNTRIES = sorted(RAW_DF["Country"].unique().tolist())

ALL_CITIES = sorted(RAW_DF["City"].dropna().unique().tolist())
RATED = RAW_DF.loc[RAW_DF["Aggregate rating"] > 0, "Aggregate rating"]
BASE_RATING = RATED.mean()
BASE_DELIVERY = (RAW_DF["Has Online delivery"] == "Yes").mean() * 100
BASE_BOOKING = (RAW_DF["Has Table booking"] == "Yes").mean() * 100
GRAPH_CFG = {"displaylogo": False, "responsive": True, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}
FILTER_IDS = ["filter-country", "filter-city", "filter-price", "filter-delivery", "filter-booking", "filter-exclude-unrated"]
DEFAULTS = [[], [], [], "All", "All", []]
KEEP = {"persistence": True, "persistence_type": "session"}


@lru_cache(maxsize=64)
def _filtered(countries, cities, prices, delivery, booking, unrated):
    dff = filter_restaurants(RAW_DF, list(countries), list(prices), delivery, booking, unrated)
    return dff[dff["City"].isin(cities)] if cities else dff


def get_filtered(countries, cities, prices, delivery, booking, exclude_vals):
    """One cached filter path shared by KPIs, tabs and export."""
    return _filtered(
        tuple(sorted(countries or [])), tuple(sorted(cities or [])), tuple(sorted(prices or [])),
        delivery, booking, "exclude" in (exclude_vals or []),
    ).copy()


app = Dash(
    __name__,
    title="ByteBite · Global Restaurant Market BI",
    suppress_callback_exceptions=True,
)
server = app.server


@server.route("/healthz")
def healthz() -> tuple[object, int]:
    """Health check endpoint for Plotly Cloud monitoring."""
    return jsonify({"status": "ok", "app": "ByteBite", "rows": int(len(RAW_DF))}), 200


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def apply_chart_theme(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply consistent Dark Slate BI styling to Plotly figures."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        font=CHART_FONT,
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        margin={"l": 16, "r": 16, "t": 80, "b": 28},
        title={"font": {"size": 18, "color": TEXT_MAIN, "family": "Bricolage Grotesque, sans-serif"}, "x": 0.02, "xanchor": "left"},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0.0,
            "font": {"color": MUTED},
        },
        hoverlabel={"bgcolor": TEXT_MAIN, "bordercolor": PRIMARY, "font_color": "#F8FAFC"},
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER, tickfont={"color": MUTED})
    fig.update_yaxes(gridcolor=GRID_COLOR, linecolor=BORDER, tickfont={"color": MUTED})
    return fig


def empty_figure(message: str = "No restaurants match current filters.") -> go.Figure:
    """Return a clean dark placeholder chart when a filter slice is empty."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 14, "color": MUTED},
    )
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        height=320,
        xaxis={"visible": False},
        yaxis={"visible": False},
        margin={"l": 16, "r": 16, "t": 24, "b": 24},
    )
    return fig


def make_kpi_card(label: str, value: str, subtitle: str) -> html.Div:
    """Build a single executive KPI summary card."""
    return html.Div(
        className="kpi-card",
        children=[
            html.Div(label, className="kpi-label"),
            html.Div(value, className="kpi-value"),
            html.Div(subtitle, className="kpi-subtitle"),
        ],
    )


def make_styled_table(df: pd.DataFrame, table_id: str, page_size: int = 10) -> dash_table.DataTable:
    """Build a clean, dark-themed DataTable for dashboard summary views."""
    return dash_table.DataTable(
        id=table_id,
        columns=[{"name": col, "id": col} for col in df.columns],
        data=df.to_dict("records"),
        page_size=page_size,
        sort_action="native",
        style_table={"overflowX": "auto"},
        style_header={
            "backgroundColor": BG_SURFACE,
            "fontWeight": "600",
            "fontSize": "12px",
            "color": TEXT_MAIN,
            "border": f"1px solid {BORDER}",
        },
        style_cell={
            "textAlign": "left",
            "padding": "8px 12px",
            "fontSize": "12.5px",
            "backgroundColor": BG_CARD,
            "color": TEXT_MAIN,
            "border": f"1px solid {BORDER}",
            "whiteSpace": "normal",
        },
        style_data_conditional=[
            {"if": {"row_index": "odd"}, "backgroundColor": "#F4F7F5"}
        ],
    )


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

app.layout = html.Div(
    className="app-shell",
    children=[
        # Header
        html.Header(
            className="hero",
            children=[
                html.Div([
                    html.Div("ByteBite", className="brand"),
                    html.H1("Where does the world eat out?", className="app-title"),
                    html.P(f"{len(RAW_DF):,} restaurants in {len(ALL_CITIES)} cities and "
                           f"{len(ALL_COUNTRIES)} countries. Pick your filters and read the ticket.",
                           className="app-subtitle"),
                ]),
                html.Div(className="ticket", children=[
                    html.H2("Your order"),
                    html.Div(id="kpi-strip"),
                ]),
            ],
        ),
        # Global Filter Panel
        html.Section(
            className="filter-panel",
            children=[
                html.Div(
                    className="filter-item filter-wide",
                    children=[
                        html.Label("Country", className="filter-label"),
                        dcc.Dropdown(
                            id="filter-country",
                            **KEEP,
                            options=[{"label": c, "value": c} for c in ALL_COUNTRIES],
                            value=[],
                            multi=True,
                            placeholder=f"All countries ({len(ALL_COUNTRIES)})",
                        ),
                    ],
                ),
                html.Div(
                    className="filter-item",
                    children=[
                        html.Label("City", className="filter-label"),
                        dcc.Dropdown(id="filter-city", options=ALL_CITIES, value=[], multi=True,
                                     placeholder="All cities", **KEEP),
                    ],
                ),
                html.Div(
                    className="filter-item filter-wide",
                    children=[
                        html.Label("Price Range", className="filter-label"),
                        dcc.Dropdown(
                            id="filter-price",
                            **KEEP,
                            options=[
                                {"label": label, "value": tier}
                                for tier, label in PRICE_TIER_MAP.items()
                            ],
                            value=[],
                            multi=True,
                            placeholder="All price tiers (1–4)",
                        ),
                    ],
                ),
                html.Div(
                    className="filter-item",
                    children=[
                        html.Label("Online Delivery", className="filter-label"),
                        dcc.Dropdown(
                            id="filter-delivery",
                            **KEEP,
                            options=[
                                {"label": "All", "value": "All"},
                                {"label": "Yes", "value": "Yes"},
                                {"label": "No", "value": "No"},
                            ],
                            value="All",
                            clearable=False,
                        ),
                    ],
                ),
                html.Div(
                    className="filter-item",
                    children=[
                        html.Label("Table Booking", className="filter-label"),
                        dcc.Dropdown(
                            id="filter-booking",
                            **KEEP,
                            options=[
                                {"label": "All", "value": "All"},
                                {"label": "Yes", "value": "Yes"},
                                {"label": "No", "value": "No"},
                            ],
                            value="All",
                            clearable=False,
                        ),
                    ],
                ),
                html.Div(
                    className="filter-item filter-toggle",
                    children=[
                        html.Label("Rating Scope", className="filter-label"),
                        dcc.Checklist(
                            id="filter-exclude-unrated",
                            **KEEP,
                            options=[
                                {"label": " Exclude Unrated (0.0)", "value": "exclude"}
                            ],
                            value=[],
                            className="toggle-check",
                        ),
                    ],
                ),
            ],
        ),
        html.Div(
            className="status-row",
            children=[
                html.Span(id="filter-status", role="status"),
                html.Button("Reset filters", id="btn-reset", className="btn-ghost"),
            ],
        ),
        # Navigation Tabs
        dcc.Tabs(
            id="main-tabs",
            value="tab-l1",
            className="nav-tabs",
            children=[
                dcc.Tab(
                    label="The market",
                    value="tab-l1",
                    className="tab-item",
                    selected_className="tab-selected",
                ),
                dcc.Tab(
                    label="Ratings and map",
                    value="tab-l2",
                    className="tab-item",
                    selected_className="tab-selected",
                ),
                dcc.Tab(
                    label="Votes and price",
                    value="tab-l3",
                    className="tab-item",
                    selected_className="tab-selected",
                ),
                dcc.Tab(
                    label="Every restaurant",
                    value="tab-data",
                    className="tab-item",
                    selected_className="tab-selected",
                ),
            ],
        ),
        # Tab Content
        dcc.Loading(html.Main(id="tab-content", className="tab-content"), color=PRIMARY,
                    delay_show=250),
        # Download component
        dcc.Download(id="download-filtered-csv"),
    ],
)


# ---------------------------------------------------------------------------
# Callbacks
# ---------------------------------------------------------------------------


FILTER_INPUTS = [Input(i, "value") for i in FILTER_IDS]


@app.callback(
    Output("filter-city", "options"), Output("filter-city", "value"),
    Input("filter-country", "value"), State("filter-city", "value"),
)
def sync_cities(countries, cities):
    """Limit city choices to the chosen countries and drop stale picks."""
    pool = RAW_DF[RAW_DF["Country"].isin(countries)] if countries else RAW_DF
    options = sorted(pool["City"].dropna().unique().tolist())
    kept = [c for c in cities or [] if c in options]
    return options, kept if kept != (cities or []) else no_update


@app.callback(
    [Output(i, "value", allow_duplicate=True) for i in FILTER_IDS],
    Input("btn-reset", "n_clicks"),
    prevent_initial_call=True,
)
def reset_filters(_):
    return DEFAULTS


@app.callback(Output("kpi-strip", "children"), Output("filter-status", "children"), *FILTER_INPUTS)
def update_kpis(*filters):
    dff = get_filtered(*filters)
    total = len(dff)
    status = f"Showing {total:,} of {len(RAW_DF):,} restaurants"
    if total == 0:
        return [make_kpi_card("Restaurants", "0", "Reset or widen the filters")], status
    rated = dff.loc[dff["Aggregate rating"] > 0, "Aggregate rating"]
    delivery = (dff["Has Online delivery"] == "Yes").mean() * 100
    booking = (dff["Has Table booking"] == "Yes").mean() * 100
    rating = f"{rated.mean():.2f} / 5" if len(rated) else "Not rated"
    gap = f"{rated.mean() - BASE_RATING:+.2f} vs all markets" if len(rated) else "No rated outlets"
    return [
        make_kpi_card("Restaurants", f"{total:,}", f"{total / len(RAW_DF):.1%} of dataset"),
        make_kpi_card("Avg rating (rated only)", rating, gap),
        make_kpi_card("Online delivery", f"{delivery:.1f}%", f"{delivery - BASE_DELIVERY:+.1f} pts vs all markets"),
        make_kpi_card("Table booking", f"{booking:.1f}%", f"{booking - BASE_BOOKING:+.1f} pts vs all markets"),
        make_kpi_card("Median votes", f"{dff['Votes'].median():,.0f}", f"Mean: {dff['Votes'].mean():,.0f}"),
    ], status


@app.callback(Output("tab-content", "children"), Input("main-tabs", "value"), *FILTER_INPUTS)
def render_tab(active_tab, *filters):
    dff = get_filtered(*filters)
    if dff.empty:
        return html.Div("No restaurants match. Reset or widen the filters.", className="callout-box")
    if active_tab == "tab-l1":
        return build_level1_view(dff, "exclude" in (filters[-1] or []))
    if active_tab == "tab-l2":
        return build_level2_view(dff)
    if active_tab == "tab-l3":
        return build_level3_view(dff)
    return build_explorer_view(dff)


def build_level1_view(dff: pd.DataFrame, exclude_unrated: bool) -> html.Div:
    """Level 1: Top Cuisines, City Analysis, Price Range, Online Delivery."""
    cuisines_df = top_cuisines(dff, top_n=12).sort_values("Restaurants", ascending=True)
    fig_cuisines = px.treemap(
        cuisines_df, path=["Cuisine"], values="Restaurants", color="Restaurants",
        color_continuous_scale=["#FFE3A3", ACCENT, PRIMARY], title="What the world is serving",
    )
    fig_cuisines.update_traces(texttemplate="<b>%{label}</b><br>%{value:,}", marker_line_width=2, root_color=BG_CARD, pathbar_visible=False)
    apply_chart_theme(fig_cuisines, height=380)
    fig_cuisines.update_layout(coloraxis_showscale=False)

    by_count, by_rating = city_analysis(dff, top_n=12, min_restaurants_for_rating=10)
    by_count_plot = by_count.sort_values("Restaurants", ascending=True)
    fig_city_count = px.bar(
        by_count_plot,
        x="Restaurants",
        y="City",
        orientation="h",
        color="Avg Rating",
        color_continuous_scale=HEAT,
        title="Top Cities by Restaurant Count",
    )
    apply_chart_theme(fig_city_count, height=380)

    by_rating_plot = by_rating.sort_values("Avg Rating", ascending=True)
    fig_city_rating = px.bar(
        by_rating_plot,
        x="Avg Rating",
        y="City",
        orientation="h",
        text="Avg Rating",
        hover_data=["Restaurants"],
        title="Highest Avg-Rated Cities (min. 10 outlets)",
        color_discrete_sequence=[SECONDARY],
    )
    fig_city_rating.update_traces(textposition="outside")
    fig_city_rating.update_xaxes(range=[0, 5.4])
    apply_chart_theme(fig_city_rating, height=360)

    price_df = price_range_distribution(dff)
    fig_price = px.bar(
        price_df,
        x="Price Tier",
        y="Restaurants",
        text=price_df["Share (%)"].map(lambda v: f"{v:.1f}%"),
        title="Price Range Distribution",
        color_discrete_sequence=[ACCENT],
    )
    fig_price.update_traces(textposition="outside")
    apply_chart_theme(fig_price, height=360)

    deliv_df = online_delivery_summary(dff)
    fig_deliv = px.bar(
        deliv_df,
        x="Online Delivery",
        y="Avg Rating",
        color="Online Delivery",
        text=deliv_df.apply(
            lambda r: f"{r['Avg Rating']:.2f} ({r['Share (%)']:.1f}% share)", axis=1
        ),
        title="Online Delivery Impact on Avg Rating",
        color_discrete_map={"Yes": PRIMARY, "No": SECONDARY},
    )
    fig_deliv.update_traces(textposition="outside")
    fig_deliv.update_yaxes(range=[0, 5.2])
    apply_chart_theme(fig_deliv, height=340)

    avg = deliv_df.set_index("Online Delivery")["Avg Rating"]
    if {"Yes", "No"} <= set(avg.index):
        diff = avg["Yes"] - avg["No"]
        scope = "rated outlets only" if exclude_unrated else "including unrated (0.0) outlets"
        note = f"Delivery outlets average {abs(diff):.2f} points {'higher' if diff >= 0 else 'lower'}, {scope}."
    else:
        note = "This selection has only one delivery group, so there is nothing to compare."

    return html.Div(
        children=[
            html.Div(
                className="callout-box",
                children=[html.Strong("Delivery and rating: "), note],
            ),
            html.Div(
                className="grid-2",
                children=[
                    html.Div(className="card", children=[dcc.Graph(figure=fig_cuisines, config=GRAPH_CFG)]),
                    html.Div(className="card", children=[dcc.Graph(figure=fig_city_count, config=GRAPH_CFG)]),
                ],
            ),
            html.Div(
                className="grid-2",
                children=[
                    html.Div(className="card", children=[dcc.Graph(figure=fig_city_rating, config=GRAPH_CFG)]),
                    html.Div(className="card", children=[dcc.Graph(figure=fig_price, config=GRAPH_CFG)]),
                ],
            ),
            html.Div(className="card", children=[dcc.Graph(figure=fig_deliv, config=GRAPH_CFG)]),
        ]
    )


def build_level2_view(dff: pd.DataFrame) -> html.Div:
    """Level 2: Rating Bands, Cuisine Combos, Geo Map, Restaurant Chains."""
    rdist = rating_distribution(dff)
    fig_rdist = px.bar(
        rdist,
        x="Rating Band",
        y="Restaurants",
        text=rdist["Share (%)"].map(lambda v: f"{v:.1f}%"),
        title="Aggregate Rating Distribution",
        color_discrete_sequence=[SECONDARY],
    )
    fig_rdist.update_traces(textposition="outside")
    apply_chart_theme(fig_rdist, height=350)

    common_combos, top_combos = cuisine_combinations(dff, top_n=10, min_count=5)
    fig_combos = px.bar(
        common_combos.sort_values("Restaurants", ascending=True),
        x="Restaurants",
        y="Cuisines",
        orientation="h",
        color="Avg Rating",
        color_continuous_scale=HEAT,
        title="Most Common Cuisine Combinations",
    )
    apply_chart_theme(fig_combos, height=380)

    fig_top_combos = px.bar(
        top_combos.sort_values("Avg Rating", ascending=True),
        x="Avg Rating",
        y="Cuisines",
        orientation="h",
        text="Avg Rating",
        hover_data=["Restaurants"],
        title="Highest-Rated Cuisine Combos (min. 5 outlets)",
        color_discrete_sequence=[PRIMARY],
    )
    fig_top_combos.update_traces(textposition="outside")
    fig_top_combos.update_xaxes(range=[0, 5.4])
    apply_chart_theme(fig_top_combos, height=380)

    geo_df, excluded_geo = geo_valid_points(dff)
    if geo_df.empty:
        fig_map = empty_figure("No valid latitude/longitude points in this selection.")
    else:
        sample_geo = geo_df.sample(min(len(geo_df), 3000), random_state=42)
        fig_map = px.scatter_geo(
            sample_geo,
            lat="Latitude",
            lon="Longitude",
            color="Aggregate rating",
            color_continuous_scale=HEAT,
            hover_name="Restaurant Name",
            hover_data=["City", "Country", "Price Tier", "Votes"],
            title=(
                f"Drag to spin the globe "
                f"({len(sample_geo):,} of {len(geo_df):,} points shown · {excluded_geo:,} Null Island rows excluded)"
            ),
            projection="orthographic",
        )
        fig_map.update_traces(marker={"size": 5, "opacity": 0.78})
        fig_map.update_geos(
            projection_rotation={"lon": geo_df["Longitude"].median(), "lat": geo_df["Latitude"].median()},
            bgcolor=BG_CARD,
            showland=True,
            landcolor="#DCE7DF",
            showocean=True,
            oceancolor="#F7FAF8",
            showcountries=True,
            countrycolor="#FFFFFF",
            showcoastlines=True,
            coastlinecolor="#B7C7BD",
        )
        apply_chart_theme(fig_map, height=600)

    chains_df, total_chains = restaurant_chains(dff, top_n=15)

    return html.Div(
        children=[
            html.Div(
                className="grid-2",
                children=[
                    html.Div(className="card", children=[dcc.Graph(figure=fig_rdist, config=GRAPH_CFG)]),
                    html.Div(
                        className="card",
                        children=[
                            html.H3(
                                f"Top Restaurant Chains ({total_chains:,} multi-outlet brands)",
                                className="card-title",
                            ),
                            make_styled_table(chains_df, "chains-table", page_size=8),
                        ],
                    ),
                ],
            ),
            html.Div(
                className="grid-2",
                children=[
                    html.Div(className="card", children=[dcc.Graph(figure=fig_combos, config=GRAPH_CFG)]),
                    html.Div(className="card", children=[dcc.Graph(figure=fig_top_combos, config=GRAPH_CFG)]),
                ],
            ),
            html.Div(className="card", children=[dcc.Graph(figure=fig_map, config=GRAPH_CFG)]),
        ]
    )


def build_level3_view(dff: pd.DataFrame) -> html.Div:
    """Level 3: Rating Text Sentiment, Votes Correlation, Price vs Services."""
    rtext_df = rating_text_summary(dff)
    color_map = {
        "Excellent": SUCCESS,
        "Very Good": "#5E9C76",
        "Good": "#A8C66C",
        "Average": ACCENT,
        "Poor": DANGER,
        "Not rated": "#B9B0BC",
    }
    fig_rtext = px.bar(
        rtext_df,
        x="Rating text",
        y="Restaurants",
        color="Rating text",
        text="Label Length",
        hover_data=["Avg Rating"],
        title="Rating Text Categories & Label Length",
        color_discrete_map=color_map,
    )
    fig_rtext.update_traces(texttemplate="%{text:.0f} chars", textposition="outside")
    apply_chart_theme(fig_rtext, height=360)
    fig_rtext.update_layout(showlegend=False, margin={"t": 56})

    pearson_r, spearman_rho, top_voted = votes_correlation(dff)
    scatter_sample = dff.sample(min(len(dff), 2500), random_state=42)
    fig_votes = px.scatter(
        scatter_sample,
        render_mode="svg",
        x="Aggregate rating",
        y="Votes",
        color="Price Tier",
        log_y=False,
        opacity=0.68,
        hover_data=["Restaurant Name", "City", "Country"],
        title=(
            "Votes vs. rating<br>"
            f"<sup>Pearson r = {pearson_r:.3f}, Spearman ρ = {spearman_rho:.3f}</sup>"
        ),
        color_discrete_sequence=[PRIMARY, SECONDARY, ACCENT, TEXT_MAIN],
    )
    apply_chart_theme(fig_votes, height=360)
    fig_votes.update_layout(margin={"t": 100})

    pvs_df = price_vs_services(dff)
    pvs_melted = pvs_df.melt(
        id_vars=["Price Tier"],
        value_vars=["Online Delivery (%)", "Table Booking (%)"],
        var_name="Service",
        value_name="Adoption (%)",
    )
    fig_pvs = px.bar(
        pvs_melted,
        x="Price Tier",
        y="Adoption (%)",
        color="Service",
        barmode="group",
        text=pvs_melted["Adoption (%)"].map(lambda v: f"{v:.1f}%"),
        title="Service Adoption by Price Tier (Online Delivery vs. Table Booking)",
        color_discrete_map={
            "Online Delivery (%)": PRIMARY,
            "Table Booking (%)": SECONDARY,
        },
    )
    fig_pvs.update_traces(textposition="outside")
    fig_pvs.update_yaxes(range=[0, 100])
    apply_chart_theme(fig_pvs, height=380)

    return html.Div(
        children=[
            html.Div(
                className="callout-box callout-amber",
                children=[
                    html.Strong("About these labels: "),
                    "The Cognifyz dataset contains categorical 'Rating text' labels "
                    "(Excellent, Very Good, Good, Average, Poor, Not rated) rather than "
                    "free-text customer reviews. This view analyzes those verified labels directly.",
                ],
            ),
            html.Div(
                className="grid-2",
                children=[
                    html.Div(className="card", children=[dcc.Graph(figure=fig_rtext, config=GRAPH_CFG)]),
                    html.Div(className="card", children=[dcc.Graph(figure=fig_votes, config=GRAPH_CFG)]),
                ],
            ),
            html.Div(className="card", children=[dcc.Graph(figure=fig_pvs, config=GRAPH_CFG)]),
            html.Div(
                className="card",
                children=[
                    html.H3("Top 10 Most-Voted Restaurants", className="card-title"),
                    make_styled_table(top_voted, "top-voted-table", page_size=10),
                ],
            ),
        ]
    )


def build_explorer_view(dff: pd.DataFrame) -> html.Div:
    """Interactive searchable Data Explorer with CSV export."""
    display_cols = [
        "Restaurant Name",
        "Country",
        "City",
        "Cuisines",
        "Price Tier",
        "Has Online delivery",
        "Has Table booking",
        "Aggregate rating",
        "Rating text",
        "Votes",
    ]
    preview = dff[display_cols].assign(id=dff.index)
    return html.Div(
        className="card",
        children=[
            html.Div(
                className="explorer-header",
                children=[
                    html.Div(
                        children=[
                            html.H3("Filtered Dataset Explorer", className="card-title"),
                            html.P(f"{len(dff):,} rows. Search under any column; the CSV matches what you see.",
                                   className="explorer-sub"),
                        ]
                    ),
                    html.Button(
                        "Download Filtered CSV",
                        id="btn-download-csv",
                        className="btn-primary",
                        n_clicks=0,
                    ),
                ],
            ),
            dash_table.DataTable(
                id="explorer-table",
                columns=[{"name": {"Restaurant Name": "Restaurant", "Price Tier": "Price",
                                   "Has Online delivery": "Delivery", "Has Table booking": "Booking",
                                   "Aggregate rating": "Rating", "Rating text": "Verdict"}.get(c, c),
                          "id": c} for c in display_cols],
                data=preview.to_dict("records"),
                page_size=15,
                filter_action="native",
                sort_action="native",
                style_table={"overflowX": "auto"},
                style_header={
                    "backgroundColor": BG_SURFACE,
                    "fontWeight": "600",
                    "fontSize": "12px",
                    "color": TEXT_MAIN,
                    "border": f"1px solid {BORDER}",
                },
                style_cell={
                    "textAlign": "left",
                    "padding": "6px 6px",
                    "fontSize": "12px",
                    "minWidth": "48px",
                    "maxWidth": "160px",
                    "whiteSpace": "normal",
                    "height": "auto",
                    "backgroundColor": BG_CARD,
                    "color": TEXT_MAIN,
                    "border": f"1px solid {BORDER}",
                },
                style_filter={
                    "backgroundColor": BG_SURFACE,
                    "color": TEXT_MAIN,
                    "border": f"1px solid {BORDER}",
                },
                style_data_conditional=[
                    {"if": {"row_index": "odd"}, "backgroundColor": "#F4F7F5"}
                ],
            ),
        ],
    )


@app.callback(
    Output("download-filtered-csv", "data"),
    Input("btn-download-csv", "n_clicks"),
    State("explorer-table", "derived_virtual_row_ids"),
    *[State(i, "value") for i in FILTER_IDS],
    prevent_initial_call=True,
)
def download_csv(n_clicks, row_ids, *filters):
    """Export the rows left after global filters, column search and sorting."""
    if not n_clicks:
        return no_update
    dff = get_filtered(*filters)
    if row_ids is not None:
        dff = dff.loc[row_ids]
    return dcc.send_data_frame(dff.to_csv, "bytebite_filtered_restaurants.csv", index=False)


if __name__ == "__main__":
    app.run(debug=True)