@echo off
REM ZK-Voto Development Environment Startup Script for Windows

echo 🚀 Starting ZK-Voto Development Environment...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker first.
    pause
    exit /b 1
)

echo ✅ Docker is running

REM Stop any existing containers
echo 🛑 Stopping existing containers...
docker-compose -f docker-compose.dev.yml down

REM Build and start services
echo 🔨 Building and starting services...
docker-compose -f docker-compose.dev.yml up --build -d

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check service health
echo 🔍 Checking service health...

REM Check database
docker-compose -f docker-compose.dev.yml exec -T db pg_isready -U root -d ivoto >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Database is ready
) else (
    echo ❌ Database is not ready
)

REM Check Ganache
docker-compose -f docker-compose.dev.yml exec -T ganache nc -z localhost 8545 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Ganache is ready
) else (
    echo ❌ Ganache is not ready
)

REM Check backend
curl -s http://localhost:8000/ >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Backend is ready
) else (
    echo ❌ Backend is not ready
)

REM Check frontend
curl -s http://localhost:5173/ >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Frontend is ready
) else (
    echo ❌ Frontend is not ready
)

echo.
echo 🎉 Development environment is starting up!
echo.
echo Services:
echo   📊 Database:     http://localhost:5432
echo   ⛓️  Ganache:      http://localhost:8545
echo   🔧 Backend API:  http://localhost:8000
echo   🌐 Frontend:     http://localhost:5173
echo   📚 API Docs:     http://localhost:8000/docs
echo.
echo To view logs:
echo   docker-compose -f docker-compose.dev.yml logs -f
echo.
echo To stop services:
echo   docker-compose -f docker-compose.dev.yml down
echo.
echo Happy coding! 🚀
pause
