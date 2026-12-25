"""Data loading and analytical engine for the Cognifyz Restaurant BI Dashboard.

Organized cleanly across all three Cognifyz Data Analysis internship levels:
- Level 1: Top Cuisines, City Analysis, Price Range Distribution, Online Delivery
- Level 2: Restaurant Ratings, Cuisine Combinations, Geographic Clusters, Chains
- Level 3: Rating Text Analysis, Votes Correlation, Price Range vs. Services
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

COUNTRY_MAP: dict[int, str] = {
    1: "India",
    14: "Australia",
    30: "Brazil",
    37: "Canada",
    94: "Indonesia",
    148: "New Zealand",
    162: "Philippines",
    166: "Qatar",
    184: "Singapore",
    189: "South Africa",
    191: "Sri Lanka",
    208: "Turkey",
    214: "UAE",
    215: "United Kingdom",
    216: "United States",
}

PRICE_TIER_MAP: dict[int, str] = {
    1: "1 · Budget",
    2: "2 · Mid-Range",
    3: "3 · Upscale",
    4: "4 · Fine Dining",
}

RATING_BAND_BINS: list[float] = [-0.01, 0.0, 1.9, 2.4, 2.9, 3.4, 3.9, 4.4, 5.0]
RATING_BAND_LABELS: list[str] = [
    "0.0 (Not rated)",
    "1.0–1.9",
    "2.0–2.4",
    "2.5–2.9",
    "3.0–3.4",
    "3.5–3.9",
    "4.0–4.4",
    "4.5–5.0",
]

DEFAULT_DATA_CANDIDATES: tuple[str, ...] = (
    "data/restaurants.csv",
    "Data Analysis Internship__Dataset__Cognifyz Technologies.csv",
)


def resolve_dataset_path(base_dir: Path | None = None) -> Path:
    """Locate the Cognifyz CSV file relative to the project root."""
    root = base_dir if base_dir is not None else Path(__file__).resolve().parent
    for rel_path in DEFAULT_DATA_CANDIDATES:
        candidate = root / rel_path
        if candidate.is_file():
            return candidate
    searched = ", ".join(str(root / rel) for rel in DEFAULT_DATA_CANDIDATES)
    raise FileNotFoundError(
        f"Cognifyz dataset CSV not found. Expected one of: {searched}"
    )


def load_dataset(csv_path: Path | None = None) -> pd.DataFrame:
    """Load and enrich the Cognifyz restaurant dataset."""
    path = csv_path if csv_path is not None else resolve_dataset_path()
    df = pd.read_csv(path, encoding="utf-8-sig", encoding_errors="replace")

    df["Cuisines"] = df["Cuisines"].fillna("Not Specified").astype(str).str.strip()
    df["Country"] = df["Country Code"].map(COUNTRY_MAP).fillna("Other")
    df["Price Tier"] = df["Price range"].map(PRICE_TIER_MAP).fillna("Unknown")
    df["is_rated"] = df["Aggregate rating"] > 0
    df["has_valid_geo"] = ~((df["Longitude"] == 0) & (df["Latitude"] == 0))
    df["rating_band"] = pd.cut(
        df["Aggregate rating"],
        bins=RATING_BAND_BINS,
        labels=RATING_BAND_LABELS,
    ).astype(str)
    df["rating_text_len"] = df["Rating text"].astype(str).str.len()
    return df


def filter_restaurants(
    df: pd.DataFrame,
    countries: list[str] | None = None,
    price_ranges: list[int] | None = None,
    online_delivery: str = "All",
    table_booking: str = "All",
    exclude_unrated: bool = False,
) -> pd.DataFrame:
    """Apply global dashboard filters and return a filtered copy."""
    mask = pd.Series(True, index=df.index)
    if countries:
        mask &= df["Country"].isin(countries)
    if price_ranges:
        mask &= df["Price range"].isin(price_ranges)
    if online_delivery in {"Yes", "No"}:
        mask &= df["Has Online delivery"] == online_delivery
    if table_booking in {"Yes", "No"}:
        mask &= df["Has Table booking"] == table_booking
    if exclude_unrated:
        mask &= df["is_rated"]
    return df.loc[mask].copy()


# ---------------------------------------------------------------------------
# Level 1 · Core Market Analytics
# ---------------------------------------------------------------------------


def top_cuisines(df: pd.DataFrame, top_n: int = 12) -> pd.DataFrame:
    """Compute top cuisines and share of restaurants serving each cuisine."""
    if df.empty:
        return pd.DataFrame(columns=["Cuisine", "Restaurants", "Share (%)"])
    valid = df.loc[df["Cuisines"] != "Not Specified", "Cuisines"]
    counts = (
        valid.str.split(",")
        .explode()
        .str.strip()
        .value_counts()
        .head(top_n)
        .rename_axis("Cuisine")
        .reset_index(name="Restaurants")
    )
    counts["Share (%)"] = (counts["Restaurants"] / len(df) * 100.0).round(2)
    return counts


def city_analysis(
    df: pd.DataFrame,
    top_n: int = 15,
    min_restaurants_for_rating: int = 10,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return top cities by outlet count and by average rating."""
    if df.empty:
        empty_c = pd.DataFrame(columns=["City", "Restaurants", "Avg Rating"])
        return empty_c, empty_c.copy()

    summary = (
        df.groupby("City", as_index=False)
        .agg(
            Restaurants=("Restaurant ID", "count"),
            **{"Avg Rating": ("Aggregate rating", "mean")},
        )
    )
    summary["Avg Rating"] = summary["Avg Rating"].round(2)
    by_count = summary.nlargest(top_n, "Restaurants").copy()

    qualified = summary.loc[summary["Restaurants"] >= min_restaurants_for_rating]
    if qualified.empty:
        qualified = summary
    by_rating = qualified.nlargest(top_n, "Avg Rating").copy()
    return by_count, by_rating


def price_range_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Count and percentage share of restaurants across price tiers."""
    if df.empty:
        return pd.DataFrame(
            columns=["Price range", "Price Tier", "Restaurants", "Share (%)"]
        )
    out = (
        df.groupby(["Price range", "Price Tier"], as_index=False)
        .agg(Restaurants=("Restaurant ID", "count"))
        .sort_values("Price range")
    )
    out["Share (%)"] = (out["Restaurants"] / len(df) * 100.0).round(2)
    return out


def online_delivery_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Compare restaurant counts and average ratings by online delivery status."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "Online Delivery",
                "Restaurants",
                "Share (%)",
                "Avg Rating",
                "Avg Votes",
            ]
        )
    out = (
        df.groupby("Has Online delivery", as_index=False)
        .agg(
            Restaurants=("Restaurant ID", "count"),
            **{
                "Avg Rating": ("Aggregate rating", "mean"),
                "Avg Votes": ("Votes", "mean"),
            },
        )
        .rename(columns={"Has Online delivery": "Online Delivery"})
    )
    out["Share (%)"] = (out["Restaurants"] / len(df) * 100.0).round(2)
    out["Avg Rating"] = out["Avg Rating"].round(2)
    out["Avg Votes"] = out["Avg Votes"].round(1)
    return out


# ---------------------------------------------------------------------------
# Level 2 · Deep Dive, Geography & Chains
# ---------------------------------------------------------------------------


def rating_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate restaurant counts across standardized rating bands."""
    counts = df["rating_band"].value_counts()
    rows = [
        {"Rating Band": label, "Restaurants": int(counts.get(label, 0))}
        for label in RATING_BAND_LABELS
    ]
    out = pd.DataFrame(rows)
    total = len(df)
    out["Share (%)"] = (
        (out["Restaurants"] / total * 100.0).round(2) if total > 0 else 0.0
    )
    return out


def cuisine_combinations(
    df: pd.DataFrame,
    top_n: int = 12,
    min_count: int = 5,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return most common cuisine combinations and highest-rated combos."""
    if df.empty:
        empty = pd.DataFrame(columns=["Cuisines", "Restaurants", "Avg Rating"])
        return empty, empty.copy()
    valid = df.loc[df["Cuisines"] != "Not Specified"]
    grouped = valid.groupby("Cuisines", as_index=False).agg(
        Restaurants=("Restaurant ID", "count"),
        **{"Avg Rating": ("Aggregate rating", "mean")},
    )
    grouped["Avg Rating"] = grouped["Avg Rating"].round(2)
    common = grouped.nlargest(top_n, "Restaurants").copy()
    qualified = grouped.loc[grouped["Restaurants"] >= min_count]
    if qualified.empty:
        qualified = grouped
    highest_rated = qualified.nlargest(top_n, "Avg Rating").copy()
    return common, highest_rated


def geo_valid_points(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Filter out Null Island (0, 0) coordinates and return excluded count."""
    valid = df.loc[df["has_valid_geo"]].copy()
    excluded = int(len(df) - len(valid))
    return valid, excluded


def restaurant_chains(df: pd.DataFrame, top_n: int = 15) -> tuple[pd.DataFrame, int]:
    """Identify multi-outlet chains (2+ locations) and rank top brands."""
    if df.empty:
        empty = pd.DataFrame(
            columns=[
                "Restaurant Name",
                "Outlets",
                "Avg Rating",
                "Total Votes",
                "Cities",
            ]
        )
        return empty, 0
    grouped = df.groupby("Restaurant Name", as_index=False).agg(
        Outlets=("Restaurant ID", "count"),
        **{
            "Avg Rating": ("Aggregate rating", "mean"),
            "Total Votes": ("Votes", "sum"),
            "Cities": ("City", "nunique"),
        },
    )
    chains = grouped.loc[grouped["Outlets"] >= 2].copy()
    chains["Avg Rating"] = chains["Avg Rating"].round(2)
    total_chains = int(len(chains))
    return chains.nlargest(top_n, "Outlets"), total_chains


# ---------------------------------------------------------------------------
# Level 3 · Advanced BI & Relationships
# ---------------------------------------------------------------------------


def rating_text_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize categorical Rating text sentiment labels and string length."""
    order = ["Excellent", "Very Good", "Good", "Average", "Poor", "Not rated"]
    if df.empty:
        return pd.DataFrame(
            columns=["Rating text", "Restaurants", "Avg Rating", "Label Length"]
        )
    grouped = df.groupby("Rating text", as_index=False).agg(
        Restaurants=("Restaurant ID", "count"),
        **{
            "Avg Rating": ("Aggregate rating", "mean"),
            "Label Length": ("rating_text_len", "mean"),
        },
    )
    grouped["Avg Rating"] = grouped["Avg Rating"].round(2)
    grouped["Label Length"] = grouped["Label Length"].round(1)
    grouped["sort_key"] = grouped["Rating text"].apply(
        lambda val: order.index(val) if val in order else len(order)
    )
    return grouped.sort_values("sort_key").drop(columns=["sort_key"])


def votes_correlation(df: pd.DataFrame) -> tuple[float, float, pd.DataFrame]:
    """Calculate Pearson r, Spearman rho, and top-voted restaurants."""
    if len(df) < 3 or df["Votes"].nunique() < 2 or df["Aggregate rating"].nunique() < 2:
        pearson_r = 0.0
        spearman_rho = 0.0
    else:
        p_res = stats.pearsonr(df["Votes"], df["Aggregate rating"])
        s_res = stats.spearmanr(df["Votes"], df["Aggregate rating"])
        pearson_r = float(p_res.statistic) if np.isfinite(p_res.statistic) else 0.0
        spearman_rho = float(s_res.statistic) if np.isfinite(s_res.statistic) else 0.0

    top_voted = (
        df.nlargest(10, "Votes")[
            ["Restaurant Name", "City", "Country", "Price Tier", "Votes", "Aggregate rating"]
        ]
        .copy()
    )
    return round(pearson_r, 4), round(spearman_rho, 4), top_voted


def price_vs_services(df: pd.DataFrame) -> pd.DataFrame:
    """Measure Online Delivery and Table Booking adoption across price tiers."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "Price range",
                "Price Tier",
                "Restaurants",
                "Online Delivery (%)",
                "Table Booking (%)",
                "Avg Rating",
            ]
        )
    out = (
        df.groupby(["Price range", "Price Tier"], as_index=False)
        .agg(
            Restaurants=("Restaurant ID", "count"),
            **{
                "Online Delivery (%)": (
                    "Has Online delivery",
                    lambda s: (s == "Yes").mean() * 100.0,
                ),
                "Table Booking (%)": (
                    "Has Table booking",
                    lambda s: (s == "Yes").mean() * 100.0,
                ),
                "Avg Rating": ("Aggregate rating", "mean"),
            },
        )
        .sort_values("Price range")
    )
    out["Online Delivery (%)"] = out["Online Delivery (%)"].round(2)
    out["Table Booking (%)"] = out["Table Booking (%)"].round(2)
    out["Avg Rating"] = out["Avg Rating"].round(2)
    return out