"""
Rank Fetcher Module
Fetches player ranks and MMR from OpenDota API and Steam Web API.
"""

import requests
from typing import Optional, Dict, Any, List
from functools import lru_cache
from datetime import datetime, timedelta
import os


class RankFetcher:
    """Fetches player rank data from OpenDota and Steam APIs"""

    def __init__(self, steam_api_key: Optional[str] = None):
        self.steam_api_key = steam_api_key or os.getenv('STEAM_API_KEY')
        self.opendota_base_url = 'https://api.opendota.com/api'
        self.steam_base_url = 'https://api.steampowered.com'

        # Cache settings
        self.cache = {}
        self.cache_duration = timedelta(minutes=10)

        # Rate limiting
        self.last_request_time = {}
        self.min_request_interval = 1.0  # seconds between requests

    def get_player_data(self, account_id: int) -> Optional[Dict[str, Any]]:
        """
        Fetch player data from OpenDota API.

        Args:
            account_id: Steam32 account ID (32-bit)

        Returns:
            Dictionary with player data or None if failed
        """
        # Check cache first
        cache_key = f"player_{account_id}"
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if datetime.now() - cached_time < self.cache_duration:
                return cached_data

        # Rate limiting
        self._wait_for_rate_limit('opendota')

        try:
            url = f"{self.opendota_base_url}/players/{account_id}"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()

                # Cache the result
                self.cache[cache_key] = (data, datetime.now())
                return data
            elif response.status_code == 404:
                print(f"[Rank Fetcher] Player {account_id} not found")
                return None
            else:
                print(f"[Rank Fetcher] Error fetching player {account_id}: {response.status_code}")
                return None

        except requests.RequestException as e:
            print(f"[Rank Fetcher] Request failed for player {account_id}: {e}")
            return None

    def get_player_wl(self, account_id: int) -> Optional[Dict[str, int]]:
        """
        Fetch player win/loss stats from OpenDota.

        Args:
            account_id: Steam32 account ID

        Returns:
            Dictionary with 'win' and 'lose' counts or None
        """
        cache_key = f"wl_{account_id}"
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if datetime.now() - cached_time < self.cache_duration:
                return cached_data

        self._wait_for_rate_limit('opendota')

        try:
            url = f"{self.opendota_base_url}/players/{account_id}/wl"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                self.cache[cache_key] = (data, datetime.now())
                return data
            else:
                return None

        except requests.RequestException as e:
            print(f"[Rank Fetcher] WL fetch failed for player {account_id}: {e}")
            return None

    def get_player_matches(self, account_id: int, limit: int = 20) -> Optional[List[Dict[str, Any]]]:
        """
        Fetch recent matches for a player from OpenDota.

        Args:
            account_id: Steam32 account ID
            limit: Number of recent matches to fetch

        Returns:
            List of match dictionaries or None
        """
        cache_key = f"matches_{account_id}_{limit}"
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if datetime.now() - cached_time < self.cache_duration:
                return cached_data

        self._wait_for_rate_limit('opendota')

        try:
            url = f"{self.opendota_base_url}/players/{account_id}/matches"
            params = {'limit': limit}
            response = requests.get(url, params=params, timeout=10)

            if response.status_code == 200:
                data = response.json()
                self.cache[cache_key] = (data, datetime.now())
                return data
            else:
                return None

        except requests.RequestException as e:
            print(f"[Rank Fetcher] Matches fetch failed for player {account_id}: {e}")
            return None

    def get_rank_tier(self, account_id: int) -> Optional[int]:
        """
        Get the rank tier for a player (0-80).

        Args:
            account_id: Steam32 account ID

        Returns:
            Rank tier (0=uncalibrated, 11=Herald I, 80=Immortal) or None
        """
        player_data = self.get_player_data(account_id)
        if player_data:
            return player_data.get('rank_tier')
        return None

    def get_mmr_estimate(self, account_id: int) -> Optional[int]:
        """
        Get the estimated MMR for a player from OpenDota.

        Args:
            account_id: Steam32 account ID

        Returns:
            Estimated MMR or None
        """
        player_data = self.get_player_data(account_id)
        if player_data:
            return player_data.get('mmr_estimate', {}).get('estimate')
        return None

    def get_leaderboard_rank(self, account_id: int) -> Optional[int]:
        """
        Get the leaderboard rank for an Immortal player.

        Args:
            account_id: Steam32 account ID

        Returns:
            Leaderboard rank (1-5000+) or None if not on leaderboard
        """
        player_data = self.get_player_data(account_id)
        if player_data:
            return player_data.get('leaderboard_rank')
        return None

    def get_player_profile(self, account_id: int) -> Optional[str]:
        """
        Get the player's Steam profile name.

        Args:
            account_id: Steam32 account ID

        Returns:
            Player name or None
        """
        player_data = self.get_player_data(account_id)
        if player_data and 'profile' in player_data:
            return player_data['profile'].get('personaname')
        return None

    def _wait_for_rate_limit(self, api_name: str):
        """Implement simple rate limiting"""
        import time

        if api_name in self.last_request_time:
            elapsed = time.time() - self.last_request_time[api_name]
            if elapsed < self.min_request_interval:
                time.sleep(self.min_request_interval - elapsed)

        self.last_request_time[api_name] = time.time()

    def clear_cache(self):
        """Clear all cached data"""
        self.cache.clear()


# Singleton instance
_fetcher_instance: Optional[RankFetcher] = None


def get_rank_fetcher(steam_api_key: Optional[str] = None) -> RankFetcher:
    """Get or create the singleton RankFetcher instance"""
    global _fetcher_instance
    if _fetcher_instance is None:
        _fetcher_instance = RankFetcher(steam_api_key)
    return _fetcher_instance
