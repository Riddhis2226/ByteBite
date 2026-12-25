"""Unit tests for the Cognifyz Restaurant BI analytics engine."""

from __future__ import annotations

import pandas as pd

import analytics


def _sample_df() -> pd.DataFrame:
    """Return a tiny synthetic dataframe mirroring the Cognifyz schema."""
    raw = pd.DataFrame(
        [
            {
                "Restaurant ID": 1,
                "Restaurant Name": "Chain A",
                "Country Code": 1,
                "City": "New Delhi",
                "Longitude": 77.2,
                "Latitude": 28.6,
                "Cuisines": "North Indian, Chinese",
                "Has Table booking": "Yes",
                "Has Online delivery": "Yes",
                "Price range": 2,
                "Aggregate rating": 4.2,
                "Rating text": "Very Good",
                "Votes": 150,
            },
            {
                "Restaurant ID": 2,
                "Restaurant Name": "Chain A",
                "Country Code": 1,
                "City": "New Delhi",
                "Longitude": 0.0,
                "Latitude": 0.0,
                "Cuisines": "North Indian",
                "Has Table booking": "No",
                "Has Online delivery": "No",
                "Price range": 1,
                "Aggregate rating": 0.0,
                "Rating text": "Not rated",
                "Votes": 0,
            },
            {
                "Restaurant ID": 3,
                "Restaurant Name": "Fine Bistro",
                "Country Code": 215,
                "City": "London",
                "Longitude": -0.12,
                "Latitude": 51.5,
                "Cuisines": "French",
                "Has Table booking": "Yes",
                "Has Online delivery": "No",
                "Price range": 4,
                "Aggregate rating": 4.8,
                "Rating text": "Excellent",
                "Votes": 500,
            },
        ]
    )
    raw["Country"] = raw["Country Code"].map(analytics.COUNTRY_MAP).fillna("Other")
    raw["Price Tier"] = raw["Price range"].map(analytics.PRICE_TIER_MAP).fillna("Unknown")
    raw["is_rated"] = raw["Aggregate rating"] > 0
    raw["has_valid_geo"] = ~((raw["Longitude"] == 0) & (raw["Latitude"] == 0))
    raw["rating_band"] = pd.cut(
        raw["Aggregate rating"],
        bins=analytics.RATING_BAND_BINS,
        labels=analytics.RATING_BAND_LABELS,
    ).astype(str)
    raw["rating_text_len"] = raw["Rating text"].astype(str).str.len()
    return raw


def test_top_cuisines() -> None:
    df = _sample_df()
    result = analytics.top_cuisines(df, top_n=2)
    assert result.iloc[0]["Cuisine"] == "North Indian"
    assert result.iloc[0]["Restaurants"] == 2


def test_exclude_unrated_filter() -> None:
    df = _sample_df()
    filtered = analytics.filter_restaurants(df, exclude_unrated=True)
    assert len(filtered) == 2
    assert (filtered["Aggregate rating"] > 0).all()


def test_geo_excludes_null_island() -> None:
    df = _sample_df()
    valid, excluded = analytics.geo_valid_points(df)
    assert len(valid) == 2
    assert excluded == 1


def test_restaurant_chains() -> None:
    df = _sample_df()
    chains, total_chains = analytics.restaurant_chains(df, top_n=5)
    assert total_chains == 1
    assert chains.iloc[0]["Restaurant Name"] == "Chain A"
    assert chains.iloc[0]["Outlets"] == 2


def test_votes_correlation_bounds() -> None:
    df = _sample_df()
    pearson_r, spearman_rho, top_voted = analytics.votes_correlation(df)
    assert -1.0 <= pearson_r <= 1.0
    assert -1.0 <= spearman_rho <= 1.0
    assert top_voted.iloc[0]["Restaurant Name"] == "Fine Bistro"