"""
Test script for rank utilities
Run this to verify the rank conversion system works correctly
"""

from rank_utils import (
    rank_tier_to_mmr,
    mmr_to_rank_tier,
    get_rank_title,
    get_rank_detail,
    estimate_immortal_mmr
)


def test_rank_conversions():
    """Test rank tier to MMR conversions"""
    print("=" * 60)
    print("RANK CONVERSION TESTS")
    print("=" * 60)

    test_cases = [
        (0, "Uncalibrated"),
        (500, "Herald"),
        (1000, "Guardian"),
        (1500, "Guardian"),
        (2000, "Crusader"),
        (2500, "Archon"),
        (3000, "Archon"),
        (3500, "Legend"),
        (4000, "Ancient"),
        (4500, "Ancient"),
        (5000, "Divine"),
        (5500, "Divine"),
        (6000, "Immortal"),
        (7000, "Immortal"),
    ]

    print("\nMMR → Rank Tier → Rank Title")
    print("-" * 60)

    for mmr, expected_name in test_cases:
        rank_tier = mmr_to_rank_tier(mmr)
        rank_title = get_rank_title(rank_tier)
        converted_mmr = rank_tier_to_mmr(rank_tier)

        status = "✓" if expected_name.lower() in rank_title.lower() else "✗"
        print(f"{status} MMR: {mmr:5d} → Tier: {rank_tier:2d} → {rank_title:20s} (≈{converted_mmr} MMR)")

    print("\n" + "=" * 60)
    print("RANK DETAIL TESTS")
    print("=" * 60)

    test_mmrs = [0, 1000, 2500, 4000, 5500, 6500]

    for mmr in test_mmrs:
        detail = get_rank_detail(mmr)
        print(f"\nMMR: {mmr}")
        print(f"  Rank: {detail['rank_title']}")
        print(f"  Rank Name: {detail['rank_name']}")
        print(f"  Star: {detail['star']}")
        if detail['next_rank_mmr']:
            print(f"  Next Rank: {detail['next_rank_mmr']} MMR ({detail['wins_to_next_rank']} wins)")

    print("\n" + "=" * 60)
    print("IMMORTAL LEADERBOARD TESTS")
    print("=" * 60)

    print("\nLeaderboard Rank → Estimated MMR")
    print("-" * 60)

    leaderboard_ranks = [1, 5, 10, 50, 100, 500, 1000, 2000]

    for rank in leaderboard_ranks:
        mmr = estimate_immortal_mmr(rank, "EUROPE")
        print(f"#{rank:4d} → ~{mmr:5d} MMR")

    print("\n" + "=" * 60)
    print("✓ All tests completed!")
    print("=" * 60)


if __name__ == '__main__':
    test_rank_conversions()
