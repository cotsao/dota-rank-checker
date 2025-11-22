"""
GSI (Game State Integration) HTTP Server for Dota 2
Receives real-time game data from Dota 2 client and extracts player information.
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import threading
from typing import Optional, Dict, List, Any
from datetime import datetime


class GameState:
    """Shared game state accessible by the Streamlit app"""
    def __init__(self):
        self.current_game: Optional[Dict[str, Any]] = None
        self.last_update: Optional[datetime] = None
        self.lock = threading.Lock()

    def update(self, game_data: Dict[str, Any]):
        """Thread-safe update of game state"""
        with self.lock:
            self.current_game = game_data
            self.last_update = datetime.now()

    def get(self) -> Optional[Dict[str, Any]]:
        """Thread-safe retrieval of game state"""
        with self.lock:
            return self.current_game


# Global game state instance
game_state = GameState()


class GSIHandler(BaseHTTPRequestHandler):
    """HTTP request handler for GSI payloads from Dota 2"""

    def do_POST(self):
        """Handle POST requests from Dota 2 GSI"""
        try:
            # Read the content length and body
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self.send_response(400)
                self.end_headers()
                return

            # Parse JSON payload
            body = self.rfile.read(content_length)
            payload = json.loads(body.decode('utf-8'))

            # Verify auth token if present
            auth = payload.get('auth', {})
            if auth.get('token') != 'rank_checker_secure_token_123':
                self.send_response(403)
                self.end_headers()
                return

            # Extract player data from the payload
            players = self._extract_players(payload)

            if players:
                game_data = {
                    'players': players,
                    'map': payload.get('map', {}),
                    'provider': payload.get('provider', {}),
                    'timestamp': datetime.now().isoformat()
                }

                # Update global game state
                game_state.update(game_data)

                print(f"[GSI] Updated game state: {len(players)} players")

            # Send success response
            self.send_response(200)
            self.end_headers()

        except json.JSONDecodeError as e:
            print(f"[GSI] JSON decode error: {e}")
            self.send_response(400)
            self.end_headers()
        except Exception as e:
            print(f"[GSI] Error processing request: {e}")
            self.send_response(500)
            self.end_headers()

    def _extract_players(self, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract player information from GSI payload.
        Handles both spectating (all 10 players) and playing (current player).
        """
        players = []

        # Check if we're in a game with player data
        map_data = payload.get('map', {})
        if not map_data:
            return players

        # Extract all players from the map data (when spectating)
        # In spectator mode, all players are visible
        player_data = payload.get('player', {})

        # Try to get all players from the current team and enemy team
        # GSI provides different data structures depending on game state

        # Method 1: When spectating, players might be in 'allplayers' or similar
        # We'll parse from the player field which contains team info
        if 'team2' in player_data or 'team3' in player_data:
            # team2 = Radiant, team3 = Dire
            for team_key in ['team2', 'team3']:
                if team_key in player_data:
                    team_data = player_data[team_key]
                    for player_id, player_info in team_data.items():
                        if isinstance(player_info, dict) and 'accountid' in player_info:
                            players.append({
                                'account_id': player_info.get('accountid'),
                                'player_slot': player_info.get('player_slot'),
                                'team': 'Radiant' if team_key == 'team2' else 'Dire',
                                'hero_id': player_info.get('heroid'),
                                'name': player_info.get('name', 'Unknown')
                            })

        # Method 2: Single player data (when playing, not spectating)
        elif 'accountid' in player_data:
            players.append({
                'account_id': player_data.get('accountid'),
                'player_slot': player_data.get('player_slot'),
                'team': player_data.get('team_name', 'Unknown'),
                'hero_id': player_data.get('heroid'),
                'name': player_data.get('name', 'Unknown')
            })

        return players

    def log_message(self, format, *args):
        """Suppress default HTTP server logging"""
        pass


def start_gsi_server(host: str = 'localhost', port: int = 8765):
    """
    Start the GSI HTTP server in the current thread.
    This function blocks until the server is stopped.
    """
    server = HTTPServer((host, port), GSIHandler)
    print(f"[GSI] Server started on {host}:{port}")
    print(f"[GSI] Waiting for Dota 2 game data...")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[GSI] Server stopped by user")
    finally:
        server.server_close()


def start_gsi_server_thread(host: str = 'localhost', port: int = 8765) -> threading.Thread:
    """
    Start the GSI server in a background thread.
    Returns the thread object.
    """
    server_thread = threading.Thread(
        target=start_gsi_server,
        args=(host, port),
        daemon=True,
        name="GSI-Server"
    )
    server_thread.start()
    return server_thread


if __name__ == '__main__':
    # Run server directly for testing
    start_gsi_server()
