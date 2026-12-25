"""Cognifyz Data Analysis Internship — Level 1 (Standalone Script).

Covers:
- Task 1: Top Cuisines (count & percentage of restaurants)
- Task 2: City Analysis (highest outlet count & highest average rating)
- Task 3: Price Range Distribution (counts & percentages)
- Task 4: Online Delivery (share & average rating comparison, all vs. rated-only)
"""

from __future__ import annotations

from analytics import (
    city_analysis,
    filter_restaurants,
    load_dataset,
    online_delivery_summary,
    price_range_distribution,
    top_cuisines,
)


def main() -> None:
    """Execute and print all Level 1 findings."""
    df = load_dataset()
    print(f"=== Cognifyz Level 1 Analysis ({len(df):,} restaurants) ===\n")

    print("--- Task 1: Top 3 Most Common Cuisines ---")
    print(top_cuisines(df, top_n=3).to_string(index=False))

    print("\n--- Task 2: City Analysis ---")
    by_count, by_rating = city_analysis(df, top_n=5, min_restaurants_for_rating=10)
    print("Top 5 Cities by Restaurant Count:")
    print(by_count.to_string(index=False))
    print("\nTop 5 Cities by Avg Rating (min. 10 restaurants):")
    print(by_rating.to_string(index=False))

    print("\n--- Task 3: Price Range Distribution ---")
    print(price_range_distribution(df).to_string(index=False))

    print("\n--- Task 4: Online Delivery (All Rows) ---")
    print(online_delivery_summary(df).to_string(index=False))

    print("\n--- Task 4: Online Delivery (Rated Only > 0.0) ---")
    rated_df = filter_restaurants(df, exclude_unrated=True)
    print(online_delivery_summary(rated_df).to_string(index=False))


if __name__ == "__main__":
    main()