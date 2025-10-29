@echo off
echo 🚀 Starting ZK-Voto Simple Frontend System...
echo ==============================================

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker first.
    pause
    exit /b 1
)

REM Stop any existing containers
echo 🛑 Stopping existing containers...
docker-compose -f docker-compose.simple.yml down

REM Build and start services
echo 🔨 Building and starting services...
docker-compose -f docker-compose.simple.yml up --build -d

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check service status
echo 📊 Service Status:
docker-compose -f docker-compose.simple.yml ps

echo.
echo ✅ ZK-Voto Simple Frontend System is running!
echo.
echo 🌐 Frontend: http://localhost:3000
echo 🔧 Backend API: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo ⛓️  Ganache: http://localhost:7545
echo.
echo 🎯 Open http://localhost:3000 in your browser to start voting!
echo.
echo To stop the system: docker-compose -f docker-compose.simple.yml down
pause
