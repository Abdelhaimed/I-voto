@echo off
REM Test runner script for zk-voto project (Windows)
REM This script provides various options for running tests

setlocal enabledelayedexpansion

REM Default values
set VERBOSE=false
set COVERAGE=false
set FAST=false
set DOCKER=false
set LOCAL=true
set CLEAN=false
set TEST_TYPE=all

REM Parse command line arguments
:parse_args
if "%~1"=="" goto :end_parse
if "%~1"=="-h" goto :show_help
if "%~1"=="--help" goto :show_help
if "%~1"=="-v" set VERBOSE=true
if "%~1"=="--verbose" set VERBOSE=true
if "%~1"=="-c" set COVERAGE=true
if "%~1"=="--coverage" set COVERAGE=true
if "%~1"=="-f" set FAST=true
if "%~1"=="--fast" set FAST=true
if "%~1"=="-d" set DOCKER=true & set LOCAL=false
if "%~1"=="--docker" set DOCKER=true & set LOCAL=false
if "%~1"=="-l" set LOCAL=true & set DOCKER=false
if "%~1"=="--local" set LOCAL=true & set DOCKER=false
if "%~1"=="--clean" set CLEAN=true
if "%~1"=="unit" set TEST_TYPE=unit
if "%~1"=="integration" set TEST_TYPE=integration
if "%~1"=="blockchain" set TEST_TYPE=blockchain
if "%~1"=="all" set TEST_TYPE=all
shift
goto :parse_args
:end_parse

REM Show help
if "%1"=="-h" goto :show_help
if "%1"=="--help" goto :show_help

:show_help
echo Usage: %0 [OPTIONS] [TEST_TYPE]
echo.
echo OPTIONS:
echo   -h, --help              Show this help message
echo   -v, --verbose           Run tests in verbose mode
echo   -c, --coverage          Run tests with coverage report
echo   -f, --fast              Run tests in parallel (faster)
echo   -d, --docker            Run tests in Docker containers
echo   -l, --local             Run tests locally (default)
echo   --clean                 Clean up test containers and volumes
echo.
echo TEST_TYPE:
echo   unit                    Run only unit tests
echo   integration             Run only integration tests
echo   blockchain              Run only blockchain tests
echo   all                     Run all tests (default)
echo.
echo EXAMPLES:
echo   %0                      # Run all tests locally
echo   %0 -d unit              # Run unit tests in Docker
echo   %0 -c integration       # Run integration tests with coverage
echo   %0 -f all               # Run all tests in parallel
echo   %0 --clean              # Clean up test environment
goto :end

REM Cleanup function
:cleanup
echo [INFO] Cleaning up test environment...
docker-compose -f docker-compose.test.yml down -v --remove-orphans 2>nul
docker-compose down -v --remove-orphans 2>nul
docker volume rm zk-voto_test_postgres_data 2>nul
docker volume rm zk-voto_ganache_data 2>nul
docker volume rm zk-voto_postgres_data 2>nul
docker volume rm zk-voto_ganache_data 2>nul
docker rmi zk-voto-backend 2>nul
docker rmi zk-voto_test-backend 2>nul
echo [SUCCESS] Cleanup completed
goto :end

REM Run local tests
:run_local_tests
echo [INFO] Running tests locally...

REM Check if virtual environment exists
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo [INFO] Installing dependencies...
pip install -r backend\requirements.txt
pip install -r backend\tests\requirements-test.txt

REM Install additional test dependencies
if "%COVERAGE%"=="true" (
    pip install pytest-cov
)

if "%FAST%"=="true" (
    pip install pytest-xdist
)

REM Set up environment variables
set DATABASE_URL=postgresql://root:hama123*@localhost:5432/ivoto_test
set GANACHE_URL=http://localhost:8545
set PYTHONPATH=%CD%\backend

REM Build pytest command
set PYTEST_CMD=pytest

if "%VERBOSE%"=="true" (
    set PYTEST_CMD=%PYTEST_CMD% -v
)

if "%COVERAGE%"=="true" (
    set PYTEST_CMD=%PYTEST_CMD% --cov=backend --cov-report=html --cov-report=term
)

if "%FAST%"=="true" (
    set PYTEST_CMD=%PYTEST_CMD% -n auto
)

REM Add test directory based on test type
if "%TEST_TYPE%"=="unit" (
    set PYTEST_CMD=%PYTEST_CMD% backend\tests\unit\
) else if "%TEST_TYPE%"=="integration" (
    set PYTEST_CMD=%PYTEST_CMD% backend\tests\integration\
) else if "%TEST_TYPE%"=="blockchain" (
    set PYTEST_CMD=%PYTEST_CMD% backend\tests\blockchain\
) else (
    set PYTEST_CMD=%PYTEST_CMD% backend\tests\
)

REM Run tests
echo [INFO] Executing: %PYTEST_CMD%
%PYTEST_CMD%

echo [SUCCESS] Local tests completed
goto :end

REM Run Docker tests
:run_docker_tests
echo [INFO] Running tests in Docker...

REM Build test images
echo [INFO] Building test images...
docker-compose -f docker-compose.test.yml build

REM Run tests based on type
if "%TEST_TYPE%"=="unit" (
    echo [INFO] Running unit tests...
    docker-compose -f docker-compose.test.yml run --rm unit-tests
) else if "%TEST_TYPE%"=="integration" (
    echo [INFO] Running integration tests...
    docker-compose -f docker-compose.test.yml run --rm integration-tests
) else if "%TEST_TYPE%"=="blockchain" (
    echo [INFO] Running blockchain tests...
    docker-compose -f docker-compose.test.yml run --rm blockchain-tests
) else (
    echo [INFO] Running all tests...
    docker-compose -f docker-compose.test.yml run --rm test-backend
)

echo [SUCCESS] Docker tests completed
goto :end

REM Main execution
:main
if "%CLEAN%"=="true" (
    call :cleanup
    goto :end
)

echo [INFO] Starting test execution...
echo [INFO] Test type: %TEST_TYPE%
if "%LOCAL%"=="true" (
    echo [INFO] Mode: Local
) else (
    echo [INFO] Mode: Docker
)
echo [INFO] Verbose: %VERBOSE%
echo [INFO] Coverage: %COVERAGE%
echo [INFO] Fast: %FAST%

if "%LOCAL%"=="true" (
    call :run_local_tests
) else (
    call :run_docker_tests
)

echo [SUCCESS] All tests completed successfully!

:end
endlocal
