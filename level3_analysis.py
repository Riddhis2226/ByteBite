"""Cognifyz Data Analysis Internship — Level 3 (Standalone Script).

Covers:
- Task 1: Restaurant Reviews (Rating text label distribution & length)
- Task 2: Votes Analysis (highest/lowest votes, Pearson r & Spearman rho)
- Task 3: Price Range vs. Online Delivery and Table Booking
"""

from __future__ import annotations

from analytics import (
    load_dataset,
    price_vs_services,
    rating_text_summary,
    votes_correlation,
)


def main() -> None:
    """Execute and print all Level 3 findings."""
    df = load_dataset()
    print(f"=== Cognifyz Level 3 Analysis ({len(df):,} restaurants) ===\n")

    print("--- Task 1: Rating Text Labels (no free-text review column in CSV) ---")
    print(rating_text_summary(df).to_string(index=False))

    print("\n--- Task 2: Votes Analysis ---")
    pearson_r, spearman_rho, top_voted = votes_correlation(df)
    zero_votes = int((df["Votes"] == 0).sum())
    print(f"Pearson r (Votes vs. Rating): {pearson_r:.4f}")
    print(f"Spearman rho (Votes vs. Rating): {spearman_rho:.4f}")
    print(f"Restaurants with 0 votes: {zero_votes:,}")
    print("\nTop 10 Most-Voted Restaurants:")
    print(top_voted.to_string(index=False))

    print("\n--- Task 3: Price Range vs. Online Delivery & Table Booking ---")
    print(price_vs_services(df).to_string(index=False))


if __name__ == "__main__":
    main()