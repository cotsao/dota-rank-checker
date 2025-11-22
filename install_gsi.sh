#!/bin/bash
# Install GSI config file to Dota 2

set -e

echo "🎮 Dota 2 GSI Config Installer"
echo "======================================"
echo ""

GSI_FILE="gamestate_integration_rankchecker.cfg"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_FILE="$SCRIPT_DIR/$GSI_FILE"

# Check if source file exists
if [ ! -f "$SOURCE_FILE" ]; then
    echo "❌ Error: $GSI_FILE not found in current directory"
    exit 1
fi

echo "✓ Found GSI config file: $SOURCE_FILE"
echo ""

# Detect platform and set Dota 2 directory
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    DOTA_DIR="$HOME/Library/Application Support/Steam/steamapps/common/dota 2 beta/game/dota/cfg/gamestate_integration"
    PLATFORM="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    DOTA_DIR="$HOME/.steam/steam/steamapps/common/dota 2 beta/game/dota/cfg/gamestate_integration"
    PLATFORM="Linux"
else
    echo "❌ Unsupported platform: $OSTYPE"
    echo ""
    echo "For Windows, manually copy the file to:"
    echo "C:\\Program Files (x86)\\Steam\\steamapps\\common\\dota 2 beta\\game\\dota\\cfg\\gamestate_integration\\"
    echo ""
    echo "Source file location:"
    echo "$SOURCE_FILE"
    exit 1
fi

echo "Platform: $PLATFORM"
echo "Target directory: $DOTA_DIR"
echo ""

# Create directory if it doesn't exist
if [ ! -d "$DOTA_DIR" ]; then
    echo "📁 Creating gamestate_integration directory..."
    mkdir -p "$DOTA_DIR"

    if [ $? -ne 0 ]; then
        echo "❌ Failed to create directory. You may need to create it manually:"
        echo "   mkdir -p \"$DOTA_DIR\""
        exit 1
    fi
    echo "✓ Directory created"
else
    echo "✓ Directory exists"
fi

# Copy the file
echo ""
echo "📋 Copying GSI config file..."
cp "$SOURCE_FILE" "$DOTA_DIR/"

if [ $? -eq 0 ]; then
    echo "✓ GSI config installed successfully!"
    echo ""
    echo "Installation complete! 🎉"
    echo ""
    echo "Next steps:"
    echo "1. Start the Streamlit app: ./run.sh"
    echo "2. Launch Dota 2"
    echo "3. Spectate a game"
    echo "4. Watch player ranks appear in the app!"
else
    echo "❌ Failed to copy file"
    echo ""
    echo "Please manually copy:"
    echo "  FROM: $SOURCE_FILE"
    echo "  TO: $DOTA_DIR/$GSI_FILE"
    exit 1
fi
