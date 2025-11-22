@echo off
REM Install GSI config file to Dota 2 (Windows)

echo.
echo 🎮 Dota 2 GSI Config Installer
echo ======================================
echo.

set GSI_FILE=gamestate_integration_rankchecker.cfg
set SOURCE_FILE=%~dp0%GSI_FILE%

REM Check if source file exists
if not exist "%SOURCE_FILE%" (
    echo ❌ Error: %GSI_FILE% not found in current directory
    pause
    exit /b 1
)

echo ✓ Found GSI config file: %SOURCE_FILE%
echo.

REM Default Steam installation path
set "DOTA_DIR=C:\Program Files (x86)\Steam\steamapps\common\dota 2 beta\game\dota\cfg\gamestate_integration"

REM Check if default path exists
if not exist "%DOTA_DIR%" (
    echo ⚠️  Default Dota 2 directory not found at:
    echo    %DOTA_DIR%
    echo.
    echo Please enter your Dota 2 installation path:
    echo Example: C:\Games\Steam\steamapps\common\dota 2 beta\game\dota\cfg\gamestate_integration
    echo.
    set /p "DOTA_DIR=Path: "
)

echo.
echo Target directory: %DOTA_DIR%
echo.

REM Create directory if it doesn't exist
if not exist "%DOTA_DIR%" (
    echo 📁 Creating gamestate_integration directory...
    mkdir "%DOTA_DIR%" 2>nul

    if errorlevel 1 (
        echo ❌ Failed to create directory. Please create it manually:
        echo    mkdir "%DOTA_DIR%"
        pause
        exit /b 1
    )
    echo ✓ Directory created
) else (
    echo ✓ Directory exists
)

REM Copy the file
echo.
echo 📋 Copying GSI config file...
copy /Y "%SOURCE_FILE%" "%DOTA_DIR%\" >nul

if errorlevel 1 (
    echo ❌ Failed to copy file
    echo.
    echo Please manually copy:
    echo   FROM: %SOURCE_FILE%
    echo   TO: %DOTA_DIR%\%GSI_FILE%
    pause
    exit /b 1
)

echo ✓ GSI config installed successfully!
echo.
echo Installation complete! 🎉
echo.
echo Next steps:
echo 1. Start the Streamlit app: run.bat
echo 2. Launch Dota 2
echo 3. Spectate a game
echo 4. Watch player ranks appear in the app!
echo.
pause
