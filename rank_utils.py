"""
Rank Utilities Module
Converts between rank tiers, MMR, and rank names.
Based on Dota 2's official ranking system.
"""

from typing import Optional, Tuple, Dict


# Dota 2 rank system: 35 ranks (Herald 1-5, Guardian 1-5, ..., Divine 1-5, Immortal)
# Rank tier values: 11=Herald I, 15=Herald V, 21=Guardian I, ..., 75=Divine V, 80=Immortal
RANKS = [
    # (min_mmr, max_mmr, rank_tier_start, rank_tier_end, rank_name)
    (0, 769, 11, 15, "Herald"),
    (770, 1539, 21, 25, "Guardian"),
    (1540, 2309, 31, 35, "Crusader"),
    (2310, 3079, 41, 45, "Archon"),
    (3080, 3849, 51, 55, "Legend"),
    (3850, 4629, 61, 65, "Ancient"),
    (4630, 5629, 71, 75, "Divine"),
    (5630, 99999, 80, 80, "Immortal"),
]


def rank_tier_to_mmr(rank_tier: int) -> int:
    """
    Convert a rank tier (11-80) to approximate MMR.

    Args:
        rank_tier: Rank tier value (0=uncalibrated, 11=Herald I, 80=Immortal)

    Returns:
        Estimated MMR for that rank tier (middle of the range)
    """
    if rank_tier == 0:
        return 0  # Uncalibrated

    if rank_tier == 80:
        return 6000  # Immortal default

    # Find the rank bracket
    for min_mmr, max_mmr, tier_start, tier_end, rank_name in RANKS:
        if tier_start <= rank_tier <= tier_end:
            # Calculate position within the bracket (0-4 for stars)
            position = rank_tier - tier_start
            total_positions = tier_end - tier_start + 1

            # Calculate MMR for this position (interpolate)
            mmr_range = max_mmr - min_mmr + 1
            mmr_per_position = mmr_range / total_positions
            return int(min_mmr + (position * mmr_per_position) + (mmr_per_position / 2))

    return 0


def mmr_to_rank_tier(mmr: int) -> int:
    """
    Convert MMR to rank tier.

    Args:
        mmr: MMR value

    Returns:
        Rank tier (0 for uncalibrated, 11-80 for ranked)
    """
    if mmr <= 0:
        return 0  # Uncalibrated

    # Find the appropriate rank bracket
    for min_mmr, max_mmr, tier_start, tier_end, rank_name in RANKS:
        if min_mmr <= mmr <= max_mmr:
            # Calculate which star within the bracket
            mmr_range = max_mmr - min_mmr + 1
            total_positions = tier_end - tier_start + 1
            mmr_per_position = mmr_range / total_positions

            position = int((mmr - min_mmr) / mmr_per_position)
            position = min(position, total_positions - 1)  # Cap at max star

            return tier_start + position

    # If MMR is above Divine V range, it's Immortal
    return 80


def get_rank_name(rank_tier: int) -> str:
    """
    Get the rank name from rank tier.

    Args:
        rank_tier: Rank tier value (0-80)

    Returns:
        Rank name (e.g., "Herald", "Divine", "Immortal", "Uncalibrated")
    """
    if rank_tier == 0:
        return "Uncalibrated"

    if rank_tier == 80:
        return "Immortal"

    for min_mmr, max_mmr, tier_start, tier_end, rank_name in RANKS:
        if tier_start <= rank_tier <= tier_end:
            return rank_name

    return "Unknown"


def get_rank_star(rank_tier: int) -> int:
    """
    Get the star number (1-5) from rank tier.

    Args:
        rank_tier: Rank tier value (11-75)

    Returns:
        Star number (1-5), or 0 for uncalibrated/immortal
    """
    if rank_tier == 0 or rank_tier == 80:
        return 0

    for min_mmr, max_mmr, tier_start, tier_end, rank_name in RANKS:
        if tier_start <= rank_tier <= tier_end:
            return (rank_tier - tier_start) + 1

    return 0


def get_rank_title(rank_tier: int, leaderboard_rank: Optional[int] = None) -> str:
    """
    Get the full rank title (e.g., "Herald I", "Divine V", "Immortal #123").

    Args:
        rank_tier: Rank tier value (0-80)
        leaderboard_rank: Optional leaderboard position for Immortals

    Returns:
        Full rank title string
    """
    if rank_tier == 0:
        return "Uncalibrated"

    rank_name = get_rank_name(rank_tier)

    if rank_tier == 80:
        if leaderboard_rank:
            return f"Immortal #{leaderboard_rank}"
        return "Immortal"

    star = get_rank_star(rank_tier)
    star_roman = ["", "I", "II", "III", "IV", "V"]

    if 1 <= star <= 5:
        return f"{rank_name} {star_roman[star]}"

    return rank_name


def get_rank_detail(mmr: Optional[int], rank_tier: Optional[int] = None,
                   leaderboard_rank: Optional[int] = None) -> Dict[str, any]:
    """
    Get detailed rank information from MMR or rank tier.

    Args:
        mmr: MMR value (can be None for uncalibrated)
        rank_tier: Optional rank tier to use instead of calculating from MMR
        leaderboard_rank: Optional leaderboard rank for Immortals

    Returns:
        Dictionary with rank details:
        - rank_tier: int
        - mmr: int
        - rank_name: str
        - rank_title: str (full name with stars)
        - star: int (1-5)
        - next_rank_mmr: int (MMR needed for next rank)
        - wins_to_next_rank: int (wins needed assuming +25 per win)
    """
    # Determine rank tier
    if rank_tier is None:
        if mmr is None or mmr <= 0:
            rank_tier = 0
        else:
            rank_tier = mmr_to_rank_tier(mmr)

    # Set MMR if not provided
    if mmr is None or mmr <= 0:
        mmr = 0 if rank_tier == 0 else rank_tier_to_mmr(rank_tier)

    # Get rank information
    rank_name = get_rank_name(rank_tier)
    rank_title = get_rank_title(rank_tier, leaderboard_rank)
    star = get_rank_star(rank_tier)

    # Calculate next rank MMR
    next_rank_mmr = None
    wins_to_next_rank = None

    if rank_tier > 0 and rank_tier < 80:
        # Find next rank tier
        next_tier = rank_tier + 1
        if star == 5:  # Moving to next medal
            # Find the next medal's first star
            for min_mmr, max_mmr, tier_start, tier_end, name in RANKS:
                if tier_start > rank_tier:
                    next_tier = tier_start
                    break

        next_rank_mmr = rank_tier_to_mmr(next_tier)
        mmr_needed = next_rank_mmr - mmr
        wins_to_next_rank = max(1, (mmr_needed + 24) // 25)  # Ceiling division for 25 MMR per win

    return {
        'rank_tier': rank_tier,
        'mmr': mmr,
        'rank_name': rank_name,
        'rank_title': rank_title,
        'star': star,
        'next_rank_mmr': next_rank_mmr,
        'wins_to_next_rank': wins_to_next_rank,
        'leaderboard_rank': leaderboard_rank
    }


def estimate_immortal_mmr(leaderboard_rank: int, region: str = "EUROPE") -> int:
    """
    Estimate MMR for Immortal players based on leaderboard position.
    Uses logarithmic formula similar to dotabod.

    Args:
        leaderboard_rank: Position on the leaderboard (1-5000+)
        region: Server region (affects base MMR)

    Returns:
        Estimated MMR
    """
    import math

    x = leaderboard_rank

    # Region-specific coefficients
    region_params = {
        "EUROPE": (15300, 8.2, 0.6),
        "US EAST": (14900, 7.8, 0.6),
        "US WEST": (14700, 7.5, 0.6),
        "CHINA": (16000, 9.0, 0.6),
        "SEA": (14500, 7.2, 0.6),
        "SOUTH AMERICA": (14000, 7.0, 0.6),
    }

    base, coefficient, power = region_params.get(region.upper(), (15000, 8.0, 0.6))

    # Formula: baseMMR - coefficient * ln(x) * x^power
    estimated_mmr = base - coefficient * math.log(x) * (x ** power)

    return max(5630, int(round(estimated_mmr)))  # Minimum immortal MMR


if __name__ == '__main__':
    # Test the functions
    print("=== Rank Conversion Tests ===")
    test_cases = [
        (0, "Uncalibrated"),
        (500, "Herald"),
        (1500, "Guardian"),
        (2500, "Crusader"),
        (3500, "Archon"),
        (4000, "Legend"),
        (4500, "Ancient"),
        (5000, "Divine"),
        (6000, "Immortal"),
    ]

    for mmr, expected_name in test_cases:
        rank_tier = mmr_to_rank_tier(mmr)
        rank_detail = get_rank_detail(mmr)
        print(f"MMR: {mmr:5d} -> {rank_detail['rank_title']:20s} (tier {rank_tier})")

    print("\n=== Immortal Leaderboard Tests ===")
    for rank in [1, 10, 100, 500, 1000]:
        mmr = estimate_immortal_mmr(rank, "EUROPE")
        print(f"Leaderboard #{rank:4d} -> ~{mmr} MMR")
