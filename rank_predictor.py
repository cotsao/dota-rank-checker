"""
Rank Predictor Module
Predicts ranks for uncalibrated players using match history analysis.
"""

from typing import Optional, Dict, Any, List
from rank_fetcher import RankFetcher
from rank_utils import mmr_to_rank_tier, get_rank_detail
import statistics


class RankPredictor:
    """Predicts player ranks based on match history and performance metrics"""

    def __init__(self, rank_fetcher: RankFetcher):
        self.fetcher = rank_fetcher

    def predict_rank(self, account_id: int) -> Dict[str, Any]:
        """
        Predict rank for an uncalibrated player.

        Args:
            account_id: Steam32 account ID

        Returns:
            Dictionary with:
            - predicted_mmr: Estimated MMR
            - confidence: Confidence score (0-100)
            - rank_detail: Full rank details
            - method: Which prediction method was used
            - reasons: List of factors considered
        """
        # First, check if player has OpenDota MMR estimate
        mmr_estimate = self.fetcher.get_mmr_estimate(account_id)

        # Get match history for additional analysis
        matches = self.fetcher.get_player_matches(account_id, limit=50)

        # Get win/loss stats
        wl_data = self.fetcher.get_player_wl(account_id)

        # Start with baseline prediction
        predicted_mmr = None
        confidence = 0
        method = "Unknown"
        reasons = []

        # Method 1: OpenDota MMR Estimate (most reliable)
        if mmr_estimate and mmr_estimate > 0:
            predicted_mmr = mmr_estimate
            confidence = 70  # Base confidence
            method = "OpenDota Estimate"
            reasons.append(f"OpenDota estimate: {mmr_estimate} MMR")

            # Adjust confidence based on available data
            if matches and len(matches) >= 20:
                confidence = min(85, confidence + 15)
                reasons.append(f"Based on {len(matches)} recent matches")

        # Method 2: Match History Analysis (if no estimate available)
        elif matches and len(matches) >= 10:
            analysis = self._analyze_matches(matches)
            predicted_mmr = analysis['estimated_mmr']
            confidence = analysis['confidence']
            method = "Match History Analysis"
            reasons.extend(analysis['reasons'])

        # Method 3: Win Rate Heuristic (fallback)
        elif wl_data:
            win_rate = wl_data['win'] / (wl_data['win'] + wl_data['lose'])
            predicted_mmr = self._estimate_from_winrate(win_rate)
            confidence = 40  # Low confidence
            method = "Win Rate Heuristic"
            reasons.append(f"Win rate: {win_rate:.1%} ({wl_data['win']}W-{wl_data['lose']}L)")

        # Method 4: Default estimate (no data)
        else:
            predicted_mmr = 2000  # Average player MMR
            confidence = 20
            method = "Default (No Data)"
            reasons.append("Insufficient data for accurate prediction")

        # Get rank details for the predicted MMR
        rank_detail = get_rank_detail(predicted_mmr)

        return {
            'predicted_mmr': predicted_mmr,
            'confidence': confidence,
            'rank_detail': rank_detail,
            'method': method,
            'reasons': reasons
        }

    def _analyze_matches(self, matches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze match history to estimate MMR.

        Args:
            matches: List of match dictionaries from OpenDota

        Returns:
            Dictionary with estimated_mmr, confidence, and reasons
        """
        if not matches:
            return {'estimated_mmr': 2000, 'confidence': 20, 'reasons': ['No matches available']}

        # Extract features from matches
        total_matches = len(matches)
        wins = sum(1 for m in matches if self._is_win(m))
        win_rate = wins / total_matches if total_matches > 0 else 0.5

        # Calculate average KDA
        kdas = []
        for match in matches:
            kills = match.get('kills', 0)
            deaths = match.get('deaths', 1)  # Avoid division by zero
            assists = match.get('assists', 0)
            kda = (kills + assists) / deaths if deaths > 0 else kills + assists
            kdas.append(kda)

        avg_kda = statistics.mean(kdas) if kdas else 2.0

        # Calculate average opponent skill (if available)
        avg_rank_tiers = []
        for match in matches:
            if 'average_rank' in match and match['average_rank']:
                avg_rank_tiers.append(match['average_rank'])

        avg_opponent_tier = statistics.mean(avg_rank_tiers) if avg_rank_tiers else None

        # Estimate MMR based on features
        reasons = []

        # Base estimate from win rate
        base_mmr = 1000 + (win_rate - 0.5) * 2000  # Range: 0-3000
        reasons.append(f"Win rate: {win_rate:.1%} in last {total_matches} games")

        # Adjust based on KDA
        kda_adjustment = (avg_kda - 2.0) * 200  # +/- 200 MMR per KDA point difference
        base_mmr += kda_adjustment
        reasons.append(f"Average KDA: {avg_kda:.2f}")

        # Adjust based on opponent skill (if available)
        if avg_opponent_tier:
            from rank_utils import rank_tier_to_mmr
            opponent_mmr = rank_tier_to_mmr(int(avg_opponent_tier))
            # Weight opponent skill heavily
            base_mmr = base_mmr * 0.4 + opponent_mmr * 0.6
            reasons.append(f"Playing against ~{opponent_mmr} MMR opponents")

        # Clamp to reasonable range
        estimated_mmr = int(max(0, min(8000, base_mmr)))

        # Calculate confidence based on data quality
        confidence = 50  # Base confidence for match analysis

        if total_matches >= 30:
            confidence += 15
        if avg_opponent_tier is not None:
            confidence += 10
        if 0.45 <= win_rate <= 0.55:
            confidence += 5  # More confident if win rate is balanced

        confidence = min(75, confidence)  # Cap at 75% for match analysis

        return {
            'estimated_mmr': estimated_mmr,
            'confidence': confidence,
            'reasons': reasons
        }

    def _is_win(self, match: Dict[str, Any]) -> bool:
        """
        Determine if the player won the match.

        Args:
            match: Match dictionary

        Returns:
            True if player won, False otherwise
        """
        # player_slot 0-4 = Radiant, 128-132 = Dire
        # radiant_win = True means Radiant won
        player_slot = match.get('player_slot', 0)
        is_radiant = player_slot < 128
        radiant_win = match.get('radiant_win', False)

        return (is_radiant and radiant_win) or (not is_radiant and not radiant_win)

    def _estimate_from_winrate(self, win_rate: float) -> int:
        """
        Simple MMR estimate based on win rate.

        Args:
            win_rate: Win rate (0.0 - 1.0)

        Returns:
            Estimated MMR
        """
        # Assume 50% win rate = 2000 MMR (average)
        # Each 5% win rate difference = ~500 MMR
        base_mmr = 2000
        adjustment = (win_rate - 0.5) * 10000

        estimated_mmr = int(base_mmr + adjustment)

        # Clamp to reasonable range
        return max(0, min(8000, estimated_mmr))


def predict_player_rank(account_id: int, rank_fetcher: RankFetcher) -> Dict[str, Any]:
    """
    Convenience function to predict a player's rank.

    Args:
        account_id: Steam32 account ID
        rank_fetcher: RankFetcher instance

    Returns:
        Prediction dictionary
    """
    predictor = RankPredictor(rank_fetcher)
    return predictor.predict_rank(account_id)
