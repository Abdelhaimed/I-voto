@echo off
REM Setup script for test environment (Windows)
REM This script sets up the test environment for zk-voto project

setlocal enabledelayedexpansion

REM Check if Docker is installed
:check_docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed. Please install Docker first.
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose first.
    exit /b 1
)

echo [SUCCESS] Docker and Docker Compose are available
goto :check_python

REM Check if Python is installed
:check_python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed. Please install Python first.
    exit /b 1
)

echo [SUCCESS] Python is available
goto :setup_python_env

REM Setup local Python environment
:setup_python_env
echo [INFO] Setting up Python environment...

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo [INFO] Installing Python dependencies...
pip install -r backend\requirements.txt
pip install -r backend\tests\requirements-test.txt

echo [SUCCESS] Python environment setup completed
goto :setup_docker_env

REM Setup Docker environment
:setup_docker_env
echo [INFO] Setting up Docker environment...

REM Build test images
echo [INFO] Building Docker images...
docker-compose -f docker-compose.test.yml build

echo [SUCCESS] Docker environment setup completed
goto :setup_database

REM Setup database
:setup_database
echo [INFO] Setting up test database...

REM Start database service
echo [INFO] Starting database service...
docker-compose -f docker-compose.test.yml up -d test-db

REM Wait for database to be ready
echo [INFO] Waiting for database to be ready...
timeout /t 10 /nobreak >nul

REM Setup test database
echo [INFO] Setting up test database schema...
docker-compose -f docker-compose.test.yml run --rm test-backend python tests/setup_test_db.py

echo [SUCCESS] Database setup completed
goto :setup_ganache

REM Setup Ganache
:setup_ganache
echo [INFO] Setting up Ganache blockchain...

REM Start Ganache service
echo [INFO] Starting Ganache service...
docker-compose -f docker-compose.test.yml up -d ganache

REM Wait for Ganache to be ready
echo [INFO] Waiting for Ganache to be ready...
timeout /t 10 /nobreak >nul

echo [SUCCESS] Ganache setup completed
goto :run_basic_tests

REM Run basic tests
:run_basic_tests
echo [INFO] Running basic tests to verify setup...

REM Run unit tests
echo [INFO] Running unit tests...
docker-compose -f docker-compose.test.yml run --rm unit-tests

echo [SUCCESS] Basic tests completed successfully
goto :main_end

REM Main setup function
:main
echo [INFO] Starting test environment setup...

REM Check prerequisites
call :check_docker
call :check_python

REM Setup environments
call :setup_python_env
call :setup_docker_env

REM Setup services
call :setup_database
call :setup_ganache

REM Run basic tests
call :run_basic_tests

echo [SUCCESS] Test environment setup completed successfully!
echo [INFO] You can now run tests using:
echo [INFO]   scripts\run_tests.bat                    # Run all tests locally
echo [INFO]   scripts\run_tests.bat -d                 # Run all tests in Docker
echo [INFO]   scripts\run_tests.bat unit               # Run only unit tests
echo [INFO]   scripts\run_tests.bat integration        # Run only integration tests
echo [INFO]   scripts\run_tests.bat blockchain         # Run only blockchain tests

:main_end
endlocal
