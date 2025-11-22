# 🎮 Dota 2 Rank Checker

A Streamlit web application that shows the ranks of all 10 players in real-time while you're spectating Dota 2 games. Uses Game State Integration (GSI) to receive live game data and the OpenDota API to fetch player ranks.

## ✨ Features

- **Real-time rank detection** - Automatically shows ranks as you spectate games
- **Uncalibrated player predictions** - Uses match history analysis to estimate ranks for uncalibrated players
- **Team comparison** - Displays Radiant vs Dire with average MMR and team advantage
- **Auto-refresh** - Continuously updates as game data changes
- **Confidence scores** - Shows prediction confidence for uncalibrated players
- **Clean UI** - Simple, easy-to-read table format with team colors

## 📋 Requirements

- Python 3.10+
- [Poetry](https://python-poetry.org/) (for package management)
- Dota 2 installed
- Internet connection (for OpenDota API)
- Optional: Steam Web API key (for additional features)

## 🚀 Installation

### 1. Install Poetry (if not already installed)

```bash
# macOS / Linux / WSL
curl -sSL https://install.python-poetry.org | python3 -

# Windows (PowerShell)
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
```

Or follow the official guide: https://python-poetry.org/docs/#installation

### 2. Clone or Download the Repository

```bash
cd dota_rank_checker
```

### 3. Install Dependencies with Poetry

```bash
# Install all dependencies and create virtual environment
poetry install

# Or install only production dependencies (no dev tools)
poetry install --only main
```

### 4. Set Up Game State Integration

Copy the GSI configuration file to your Dota 2 directory:

**Windows:**
```
Copy gamestate_integration_rankchecker.cfg to:
C:\Program Files (x86)\Steam\steamapps\common\dota 2 beta\game\dota\cfg\gamestate_integration\
```

**macOS:**
```bash
cp gamestate_integration_rankchecker.cfg ~/Library/Application\ Support/Steam/steamapps/common/dota\ 2\ beta/game/dota/cfg/gamestate_integration/
```

**Linux:**
```bash
cp gamestate_integration_rankchecker.cfg ~/.steam/steam/steamapps/common/dota\ 2\ beta/game/dota/cfg/gamestate_integration/
```

> **Note:** Create the `gamestate_integration` folder if it doesn't exist.

### 5. Run the Application

**Option 1: Using Poetry run**
```bash
poetry run streamlit run streamlit_app.py
```

**Option 2: Activate virtual environment first**
```bash
# Activate the Poetry virtual environment
poetry shell

# Then run directly
streamlit run streamlit_app.py
```

**Option 3: Using the installed Poetry script (coming soon)**
```bash
poetry run dota-rank-checker
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage

1. **Start the Streamlit app** - Run the command above
2. **Launch Dota 2**
3. **Watch or spectate a game** - Works with:
   - Live games from the Watch tab
   - Professional matches
   - Friend games you're spectating
   - Downloaded replays (with spectator data)
4. **View ranks automatically** - The app will detect players and show their ranks

### Understanding the Display

The app shows two tables side-by-side:

**🟢 Radiant Team**
- Player names
- Rank titles (e.g., "Ancient III", "Divine V")
- MMR values
- Confidence scores (for predictions)

**🔴 Dire Team**
- Same information as Radiant
- Team average MMR shown below each table
- MMR advantage indicator at the bottom

### Rank Predictions

For uncalibrated players (no visible rank), the app will show:
- **Estimated rank** with "(est.)" label
- **Confidence score** (0-100%)
- **Prediction method** used (hover for details)

Predictions are based on:
1. OpenDota MMR estimates (most reliable)
2. Match history analysis (win rate, KDA, opponents)
3. Win rate heuristics (fallback)
4. Default estimate (if no data available)

## 🔧 Configuration

### Optional: Steam Web API Key

For additional features, you can add a Steam Web API key:

1. Get your key from: https://steamcommunity.com/dev/apikey
2. Enter it in the sidebar settings
3. Or set as environment variable: `export STEAM_API_KEY=your_key_here`

### Adjusting Refresh Rate

Use the sidebar slider to change how often the app checks for updates (5-60 seconds).

### GSI Server Port

By default, the GSI server runs on `localhost:8765`. To change this, edit `streamlit_app.py`:

```python
start_gsi_server_thread(host='localhost', port=YOUR_PORT)
```

And update the port in `gamestate_integration_rankchecker.cfg`:

```
"uri" "http://localhost:YOUR_PORT/"
```

## 🏗️ Architecture

### How It Works

```
Dota 2 Client (GSI) → HTTP Server → Game State → Streamlit UI
                                          ↓
                                    OpenDota API
                                          ↓
                                    Rank Prediction
```

1. **GSI Module** (`gsi_server.py`) - Receives real-time game data from Dota 2
2. **Rank Fetcher** (`rank_fetcher.py`) - Fetches player data from OpenDota API
3. **Rank Utils** (`rank_utils.py`) - Converts between rank tiers, MMR, and rank names
4. **Rank Predictor** (`rank_predictor.py`) - Predicts ranks for uncalibrated players
5. **Streamlit App** (`streamlit_app.py`) - Main UI that ties everything together

### File Structure

```
dota_rank_checker/
├── streamlit_app.py                          # Main Streamlit application
├── gsi_server.py                             # GSI HTTP server
├── rank_fetcher.py                           # OpenDota API client
├── rank_utils.py                             # Rank conversion utilities
├── rank_predictor.py                         # Uncalibrated rank predictor
├── test_rank_utils.py                        # Test script for rank conversions
├── gamestate_integration_rankchecker.cfg     # GSI config for Dota 2
├── pyproject.toml                            # Poetry configuration & dependencies
├── poetry.lock                               # Locked dependency versions (generated)
├── requirements.txt                          # Legacy pip requirements (kept for reference)
├── .env.example                              # Environment variables template
├── .gitignore                                # Git ignore patterns
└── README.md                                 # This file
```

## 🐛 Troubleshooting

### "Waiting for game data"

- Make sure the GSI config file is in the correct location
- Restart Dota 2 after copying the config file
- Check that the app shows "GSI Server Running" in the sidebar
- Verify you're actually spectating a game (not in menu)

### "Player ranks not loading"

- Check your internet connection
- OpenDota API may be rate-limited (wait 30 seconds)
- Some players have private profiles (will show as "Unknown")

### "Error fetching player data"

- OpenDota API might be temporarily down
- Try refreshing after a few seconds
- Check the console/terminal for detailed error messages

### GSI Server Won't Start

- Port 8765 might be in use - change the port in both the config file and `streamlit_app.py`
- Check firewall settings

## 🔒 Privacy & Data

- **No data is stored** - All requests are made in real-time
- **Public API only** - Uses publicly available OpenDota API
- **No login required** - Works without Steam login
- **Cache duration** - API responses cached for 10 minutes to reduce requests

## 🧪 Development

### Running Tests

```bash
# Run the rank conversion test
poetry run python test_rank_utils.py

# Run pytest (when tests are added)
poetry run pytest

# Run with coverage
poetry run pytest --cov
```

### Code Formatting & Linting

```bash
# Format code with Black
poetry run black .

# Sort imports with isort
poetry run isort .

# Lint with flake8
poetry run flake8 .

# Type checking with mypy
poetry run mypy .
```

### Adding Dependencies

```bash
# Add a production dependency
poetry add package-name

# Add a development dependency
poetry add --group dev package-name

# Update dependencies
poetry update

# Show installed packages
poetry show
```

### Managing Virtual Environment

```bash
# Activate the virtual environment
poetry shell

# Deactivate (when inside shell)
exit

# Show environment info
poetry env info

# Remove the virtual environment
poetry env remove python
```

## 🤝 Contributing

Contributions welcome! Here's how to get started:

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/dota-rank-checker.git`
3. Install dependencies: `poetry install`
4. Create a feature branch: `git checkout -b feature-name`
5. Make your changes
6. Format code: `poetry run black . && poetry run isort .`
7. Run tests: `poetry run python test_rank_utils.py`
8. Commit and push: `git commit -am "Add feature" && git push origin feature-name`
9. Open a Pull Request

### Ideas for Improvements

- [ ] Add hero icons and images
- [ ] Show player's most played heroes
- [ ] Track rank changes over time
- [ ] Export game data to CSV
- [ ] Support for multiple regions
- [ ] Dark mode theme
- [ ] Discord bot integration
- [ ] Add proper unit tests with pytest
- [ ] Add CI/CD pipeline

## 📝 License

This project is for educational purposes. Dota 2 is a trademark of Valve Corporation.

## 🙏 Acknowledgments

- **OpenDota API** - For providing free Dota 2 player data
- **Dotabod** - Inspiration for GSI integration and rank system
- **Valve** - For Dota 2 and Game State Integration

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Ensure all dependencies are installed
3. Verify GSI config file location
4. Check console output for error messages

---

**Enjoy tracking ranks! Good luck, have fun! 🎮**
