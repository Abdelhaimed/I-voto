@echo off
REM ZK-Voto Frontend Setup Script for Windows

echo 🚀 Setting up ZK-Voto Frontend...

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js is not installed. Please install Node.js 18+ first.
    pause
    exit /b 1
)

echo ✅ Node.js detected
node --version

REM Install dependencies
echo 📦 Installing dependencies...
call npm install

REM Create .env file if it doesn't exist
if not exist .env (
    echo 📝 Creating .env file...
    (
        echo # API Configuration
        echo VITE_API_BASE=http://127.0.0.1:8000
        echo.
        echo # Blockchain Configuration
        echo VITE_CHAIN_ID=1337
    ) > .env
    echo ✅ Created .env file
) else (
    echo ✅ .env file already exists
)

echo.
echo 🎉 Setup complete!
echo.
echo Next steps:
echo 1. Make sure your backend is running on http://127.0.0.1:8000
echo 2. Make sure Ganache is running on http://127.0.0.1:7545
echo 3. Run 'npm run dev' to start the development server
echo 4. Open http://localhost:5173 in your browser
echo.
echo Happy voting! 🗳️
pause
