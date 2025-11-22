"""
Dota 2 Rank Checker - Streamlit App
Shows ranks of all players in a spectated game using GSI.
"""

import streamlit as st
import pandas as pd
from typing import List, Dict, Any, Optional
import time
from datetime import datetime

# Import our modules
from gsi_server import start_gsi_server_thread, game_state
from rank_fetcher import get_rank_fetcher
from rank_utils import get_rank_detail, get_rank_title
from rank_predictor import RankPredictor


# Page configuration
st.set_page_config(
    page_title="Dota 2 Rank Checker",
    page_icon="🎮",
    layout="wide",
    initial_sidebar_state="expanded"
)


def initialize_gsi_server():
    """Initialize the GSI server if not already running"""
    if 'gsi_server_started' not in st.session_state:
        try:
            start_gsi_server_thread(host='localhost', port=8765)
            st.session_state.gsi_server_started = True
            st.session_state.gsi_start_time = datetime.now()
        except Exception as e:
            st.error(f"Failed to start GSI server: {e}")
            st.session_state.gsi_server_started = False


def initialize_fetcher():
    """Initialize the rank fetcher"""
    if 'rank_fetcher' not in st.session_state:
        steam_api_key = st.session_state.get('steam_api_key', None)
        st.session_state.rank_fetcher = get_rank_fetcher(steam_api_key)
        st.session_state.rank_predictor = RankPredictor(st.session_state.rank_fetcher)


def fetch_player_rank(account_id: int, fetcher, predictor) -> Dict[str, Any]:
    """
    Fetch rank information for a player.

    Args:
        account_id: Steam32 account ID
        fetcher: RankFetcher instance
        predictor: RankPredictor instance

    Returns:
        Dictionary with player rank info
    """
    try:
        # Get rank tier from API
        rank_tier = fetcher.get_rank_tier(account_id)
        leaderboard_rank = fetcher.get_leaderboard_rank(account_id)
        player_name = fetcher.get_player_profile(account_id)

        # Check if player is calibrated
        if rank_tier and rank_tier > 0:
            # Calibrated player
            rank_detail = get_rank_detail(None, rank_tier, leaderboard_rank)
            return {
                'account_id': account_id,
                'name': player_name or f"Player {account_id}",
                'rank_title': rank_detail['rank_title'],
                'mmr': rank_detail['mmr'],
                'is_calibrated': True,
                'confidence': 100,
                'leaderboard_rank': leaderboard_rank
            }
        else:
            # Uncalibrated - predict rank
            prediction = predictor.predict_rank(account_id)
            rank_detail = prediction['rank_detail']

            return {
                'account_id': account_id,
                'name': player_name or f"Player {account_id}",
                'rank_title': f"{rank_detail['rank_title']} (est.)",
                'mmr': prediction['predicted_mmr'],
                'is_calibrated': False,
                'confidence': prediction['confidence'],
                'prediction_method': prediction['method'],
                'reasons': prediction['reasons']
            }

    except Exception as e:
        return {
            'account_id': account_id,
            'name': f"Player {account_id}",
            'rank_title': "Error",
            'mmr': 0,
            'is_calibrated': False,
            'confidence': 0,
            'error': str(e)
        }


def process_game_data(game_data: Dict[str, Any]) -> pd.DataFrame:
    """
    Process game data and fetch ranks for all players.

    Args:
        game_data: Game state data from GSI

    Returns:
        DataFrame with player ranks
    """
    fetcher = st.session_state.rank_fetcher
    predictor = st.session_state.rank_predictor

    players = game_data.get('players', [])

    if not players:
        return pd.DataFrame()

    # Fetch rank for each player
    player_ranks = []

    for player in players:
        account_id = player.get('account_id')
        if account_id:
            rank_info = fetch_player_rank(account_id, fetcher, predictor)
            rank_info['team'] = player.get('team', 'Unknown')
            rank_info['hero_id'] = player.get('hero_id')
            player_ranks.append(rank_info)

    # Create DataFrame
    if player_ranks:
        df = pd.DataFrame(player_ranks)
        # Reorder columns
        columns = ['team', 'name', 'rank_title', 'mmr', 'confidence']
        df = df[columns]
        return df
    else:
        return pd.DataFrame()


def display_player_table(df: pd.DataFrame):
    """Display players in separate tables for each team"""
    if df.empty:
        st.info("No players detected. Make sure you're spectating a game in Dota 2.")
        return

    # Separate teams
    radiant_df = df[df['team'] == 'Radiant'].copy()
    dire_df = df[df['team'] == 'Dire'].copy()

    # Calculate team averages
    radiant_avg = radiant_df['mmr'].mean() if not radiant_df.empty else 0
    dire_avg = dire_df['mmr'].mean() if not dire_df.empty else 0

    # Create columns for side-by-side display
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🟢 Radiant")
        if not radiant_df.empty:
            # Remove team column for display
            display_radiant = radiant_df.drop('team', axis=1)
            st.dataframe(display_radiant, use_container_width=True, hide_index=True)
            st.metric("Average MMR", f"{int(radiant_avg)}")
        else:
            st.info("No Radiant players detected")

    with col2:
        st.subheader("🔴 Dire")
        if not dire_df.empty:
            # Remove team column for display
            display_dire = dire_df.drop('team', axis=1)
            st.dataframe(display_dire, use_container_width=True, hide_index=True)
            st.metric("Average MMR", f"{int(dire_avg)}")
        else:
            st.info("No Dire players detected")

    # Show MMR difference
    if not radiant_df.empty and not dire_df.empty:
        mmr_diff = abs(radiant_avg - dire_avg)
        favored = "Radiant" if radiant_avg > dire_avg else "Dire"
        st.info(f"**MMR Advantage:** {favored} (+{int(mmr_diff)} MMR)")


def sidebar_settings():
    """Render sidebar with settings and info"""
    st.sidebar.title("⚙️ Settings")

    # Steam API Key (optional)
    steam_key = st.sidebar.text_input(
        "Steam API Key (Optional)",
        type="password",
        help="Enter your Steam API key for additional features"
    )
    if steam_key:
        st.session_state.steam_api_key = steam_key

    st.sidebar.markdown("---")

    # GSI Server Status
    st.sidebar.subheader("🔌 GSI Server Status")
    if st.session_state.get('gsi_server_started'):
        st.sidebar.success("✅ Running on localhost:8765")
        if 'gsi_start_time' in st.session_state:
            uptime = datetime.now() - st.session_state.gsi_start_time
            st.sidebar.text(f"Uptime: {uptime.seconds // 60}m {uptime.seconds % 60}s")
    else:
        st.sidebar.error("❌ Not Running")

    # Last update info
    current_game = game_state.get()
    if current_game and game_state.last_update:
        time_since = (datetime.now() - game_state.last_update).seconds
        st.sidebar.text(f"Last update: {time_since}s ago")
    else:
        st.sidebar.text("Waiting for game data...")

    st.sidebar.markdown("---")

    # Refresh interval
    refresh_interval = st.sidebar.slider(
        "Auto-refresh interval (seconds)",
        min_value=5,
        max_value=60,
        value=10,
        step=5
    )
    st.session_state.refresh_interval = refresh_interval

    # Manual refresh button
    if st.sidebar.button("🔄 Refresh Now"):
        st.rerun()

    st.sidebar.markdown("---")

    # Installation instructions
    with st.sidebar.expander("📖 Installation Guide"):
        st.markdown("""
        **How to set up GSI:**

        1. Copy `gamestate_integration_rankchecker.cfg` to:
           ```
           <Dota 2>/game/dota/cfg/gamestate_integration/
           ```

        2. Start this Streamlit app

        3. Launch Dota 2 and spectate a game

        4. Player ranks will appear automatically!

        **Note:** For accurate predictions, the app needs to fetch data from OpenDota API, which may take a few seconds per player.
        """)

    # About section
    with st.sidebar.expander("ℹ️ About"):
        st.markdown("""
        **Dota 2 Rank Checker**

        This app uses Game State Integration (GSI) to detect players in your spectated games and displays their ranks.

        **Features:**
        - Real-time rank detection
        - Predictions for uncalibrated players
        - Team average MMR calculation
        - Auto-refresh

        **Data Sources:**
        - OpenDota API
        - Steam Web API (optional)
        """)


def main():
    """Main application"""
    st.title("🎮 Dota 2 Rank Checker")
    st.markdown("View player ranks in real-time while spectating Dota 2 games")

    # Initialize
    initialize_gsi_server()
    initialize_fetcher()

    # Sidebar
    sidebar_settings()

    # Get current game state
    current_game = game_state.get()

    if current_game:
        st.success("✅ Game detected! Fetching player ranks...")

        # Process and display player data
        with st.spinner("Loading player ranks..."):
            df = process_game_data(current_game)
            display_player_table(df)

        # Show last update time
        if game_state.last_update:
            st.caption(f"Last updated: {game_state.last_update.strftime('%H:%M:%S')}")

    else:
        st.info("👀 Waiting for game data from Dota 2...")
        st.markdown("""
        **To get started:**
        1. Make sure you've installed the GSI config file (see sidebar)
        2. Launch Dota 2
        3. Watch or spectate a game
        4. Player ranks will appear here automatically!
        """)

    # Auto-refresh
    refresh_interval = st.session_state.get('refresh_interval', 10)
    time.sleep(refresh_interval)
    st.rerun()


if __name__ == "__main__":
    main()
