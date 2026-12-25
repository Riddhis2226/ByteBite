"""Cognifyz Data Analysis Internship — Level 2 (Standalone Script).

Covers:
- Task 1: Restaurant Ratings (rating band distribution & average votes)
- Task 2: Cuisine Combinations (most common & highest-rated combos)
- Task 3: Geographic Analysis (valid coordinate check & Null Island count)
- Task 4: Restaurant Chains (multi-outlet brands, avg rating & total votes)
"""

from __future__ import annotations

from analytics import (
    cuisine_combinations,
    geo_valid_points,
    load_dataset,
    rating_distribution,
    restaurant_chains,
)


def main() -> None:
    """Execute and print all Level 2 findings."""
    df = load_dataset()
    print(f"=== Cognifyz Level 2 Analysis ({len(df):,} restaurants) ===\n")

    print("--- Task 1: Restaurant Ratings ---")
    print(rating_distribution(df).to_string(index=False))
    print(f"\nAverage Votes: {df['Votes'].mean():.2f} | Median Votes: {df['Votes'].median():.1f}")
    print(f"Overall Rating Mode: {df['Aggregate rating'].mode().tolist()}")
    rated_mode = df.loc[df["is_rated"], "Aggregate rating"].mode().tolist()
    print(f"Rated-Only (>0.0) Mode: {rated_mode}")

    print("\n--- Task 2: Cuisine Combinations ---")
    common, highest = cuisine_combinations(df, top_n=5, min_count=10)
    print("Top 5 Most Common Combinations:")
    print(common.to_string(index=False))
    print("\nTop 5 Highest-Rated Combinations (min. 10 outlets):")
    print(highest.to_string(index=False))

    print("\n--- Task 3: Geographic Coverage ---")
    valid_geo, excluded = geo_valid_points(df)
    print(f"Valid Coordinate Rows: {len(valid_geo):,}")
    print(f"Excluded Null Island (0, 0) Rows: {excluded:,} ({excluded / len(df) * 100:.2f}%)")

    print("\n--- Task 4: Restaurant Chains ---")
    chains, total_chains = restaurant_chains(df, top_n=10)
    print(f"Total Multi-Outlet Chains (>=2 outlets): {total_chains:,}")
    print(chains.to_string(index=False))


if __name__ == "__main__":
    main()