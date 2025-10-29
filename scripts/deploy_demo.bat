@echo off
REM i-Voto Demo Deployment Script (Windows)
REM This script backs up the current database and deploys the system with Docker

setlocal enabledelayedexpansion

echo 🚀 i-Voto Demo Deployment Script
echo ==================================
echo.

REM Configuration
set DB_CONTAINER_NAME=zk-voto-db-simple
set DB_USER=root
set DB_NAME=ivoto
set BACKUP_DIR=.\database_backups
set TIMESTAMP=%date:~-4%%date:~3,2%%date:~0,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set TIMESTAMP=%TIMESTAMP: =0%
set BACKUP_FILE=%BACKUP_DIR%\ivoto_backup_%TIMESTAMP%.sql
set DOCKER_COMPOSE_FILE=docker-compose.simple.yml

REM Check if Docker is running
echo 📦 Checking Docker...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker first.
    pause
    exit /b 1
)
echo ✅ Docker is running
echo.

REM Stop any existing containers
echo 🛑 Stopping existing containers...
docker-compose -f %DOCKER_COMPOSE_FILE% down -v
echo.

REM Check if database container exists
docker ps -a --format "{{.Names}}" | findstr /C:"%DB_CONTAINER_NAME%" >nul 2>&1
if %errorlevel% equ 0 (
    echo 🔍 Found existing database container
    
    REM Start the container temporarily to backup
    echo 🔄 Starting database container for backup...
    docker start %DB_CONTAINER_NAME% >nul 2>&1
    if %errorlevel% neq 0 (
        docker-compose -f %DOCKER_COMPOSE_FILE% up -d db
    )
    
    REM Wait for database to be ready
    echo ⏳ Waiting for database to be ready...
    timeout /t 5 /nobreak >nul
    
    REM Create backup directory
    if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"
    
    REM Backup database
    echo 💾 Creating database backup...
    docker exec %DB_CONTAINER_NAME% pg_dump -U %DB_USER% %DB_NAME% > "%BACKUP_FILE%" 2>nul
    if %errorlevel% neq 0 (
        echo ⚠️  Could not backup from container. This might be a fresh database.
    ) else (
        if exist "%BACKUP_FILE%" (
            for %%A in ("%BACKUP_FILE%") do set SIZE=%%~zA
            if !SIZE! gtr 0 (
                echo ✅ Database backed up to: %BACKUP_FILE%
            ) else (
                echo ⚠️  Backup file is empty. This might be the first deployment.
            )
        )
    )
    echo.
    
    REM Stop the container before rebuilding
    docker stop %DB_CONTAINER_NAME% >nul 2>&1
) else (
    echo ⚠️  No existing database container found. This appears to be a fresh deployment.
    echo.
)

REM Build and start services
echo 🔨 Building Docker containers...
docker-compose -f %DOCKER_COMPOSE_FILE% build
if %errorlevel% neq 0 (
    echo ❌ Failed to build containers
    pause
    exit /b 1
)
echo.

echo 🚀 Starting services...
docker-compose -f %DOCKER_COMPOSE_FILE% up -d
if %errorlevel% neq 0 (
    echo ❌ Failed to start services
    pause
    exit /b 1
)
echo.

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 15 /nobreak >nul

REM Wait for database to be healthy
echo 💾 Waiting for database to be ready...
set /a ATTEMPT=0
set /a MAX_ATTEMPTS=30
:wait_db
docker exec %DB_CONTAINER_NAME% pg_isready -U %DB_USER% >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Database is ready
    goto db_ready
)
set /a ATTEMPT+=1
if !ATTEMPT! geq !MAX_ATTEMPTS! (
    echo ❌ Database failed to start
    pause
    exit /b 1
)
echo    Attempt !ATTEMPT!/!MAX_ATTEMPTS!...
timeout /t 2 /nobreak >nul
goto wait_db

:db_ready

REM Restore database if backup exists
if exist "%BACKUP_FILE%" (
    for %%A in ("%BACKUP_FILE%") do set SIZE=%%~zA
    if !SIZE! gtr 0 (
        echo.
        echo 📥 Restoring database from backup...
        echo    Source: %BACKUP_FILE%
        
        REM Wait a bit more for database to be fully ready
        timeout /t 5 /nobreak >nul
        
        REM Restore database
        docker exec -i %DB_CONTAINER_NAME% psql -U %DB_USER% -d postgres -c "DROP DATABASE IF EXISTS %DB_NAME%;" >nul 2>&1
        docker exec -i %DB_CONTAINER_NAME% psql -U %DB_USER% -d postgres -c "CREATE DATABASE %DB_NAME%;" >nul 2>&1
        
        type "%BACKUP_FILE%" | docker exec -i %DB_CONTAINER_NAME% psql -U %DB_USER% %DB_NAME% >nul 2>&1
        if %errorlevel% equ 0 (
            echo ✅ Database restored successfully
        ) else (
            echo ⚠️  Could not restore database. Starting with fresh database.
        )
        echo.
    )
)

REM Wait for Ganache to be ready
echo ⛓️  Waiting for Ganache blockchain to be ready...
timeout /t 5 /nobreak >nul

REM Wait for backend to be ready
echo 🔧 Waiting for backend API to be ready...
set /a ATTEMPT=0
set /a MAX_ATTEMPTS=30
:wait_backend
curl -s http://localhost:8000/docs >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Backend API is ready
    goto backend_ready
)
set /a ATTEMPT+=1
if !ATTEMPT! geq !MAX_ATTEMPTS! (
    echo ⚠️  Backend API may not be ready yet. Continuing anyway...
    goto backend_ready
)
echo    Attempt !ATTEMPT!/!MAX_ATTEMPTS!...
timeout /t 2 /nobreak >nul
goto wait_backend

:backend_ready

REM Check service status
echo.
echo 📊 Service Status:
echo ==================
docker-compose -f %DOCKER_COMPOSE_FILE% ps
echo.

REM Display connection information
echo.
echo ✅ i-Voto Demo Deployment Complete!
echo.
echo 🌐 Access URLs:
echo    Frontend:     http://localhost:3000
echo    Backend API:  http://localhost:8000
echo    API Docs:     http://localhost:8000/docs
echo    Ganache RPC:  http://localhost:8545
echo.
echo 📁 Database Backup Location: %BACKUP_DIR%\
if exist "%BACKUP_FILE%" (
    echo    Latest Backup: %BACKUP_FILE%
)
echo.
echo 📚 Next Steps:
echo    1. Configure MetaMask ^(see DEPLOYMENT.md^)
echo    2. Import Ganache accounts using private keys
echo    3. Access frontend at http://localhost:3000
echo.
echo 🛑 To stop the system:
echo    docker-compose -f %DOCKER_COMPOSE_FILE% down
echo.
echo 💾 To restore from a specific backup:
echo    Use the restore script or manually restore using:
echo    type ^<backup_file^> ^| docker exec -i %DB_CONTAINER_NAME% psql -U %DB_USER% %DB_NAME%
echo.

pause

