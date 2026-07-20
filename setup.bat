@echo off
chcp 65001 >nul
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║  M.O.N.O v3.0 - Modular Operational Neural Orchestrator      ║
echo ║  Complete Setup for Windows                                  ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://python.org
echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ⚠️  Could not create venv, installing globally...
    goto install_packages
)

echo ✅ Virtual environment created
echo.

REM Activate and install
call venv\Scripts\activate.bat

:install_packages
echo 📦 Installing packages (this may take 5-10 minutes)...
echo Some packages like dlib and face-recognition may take a while...
pip install --upgrade pip
pip install -r requirements.txt

if errorlevel 1 (
    echo ⚠️  Some packages failed to install. MONO will work with reduced features.
    echo You can retry later with: pip install -r requirements.txt
)

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║  ✅ Setup Complete!                                           ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
echo 🚀 QUICK START:
echo    python mono.py --mode text        (Text interface)
echo    python mono.py --mode voice       (Voice control)
echo    python mono.py --mode gui         (Jarvis HUD)
echo    python mono.py --mode mobile      (Mobile companion server)
echo.
echo 📱 MOBILE APP:
echo    1. Run: python mono.py --mode mobile
echo    2. Open browser on phone: http://YOUR_PC_IP:5000
echo.
echo 🔑 OPTIONAL: Set API keys for enhanced AI:
echo    set OPENAI_API_KEY=your_key
echo    set ANTHROPIC_API_KEY=your_key
echo    set GOOGLE_API_KEY=your_key
echo.
echo 📖 Type 'help' in MONO for all commands
echo.
pause
