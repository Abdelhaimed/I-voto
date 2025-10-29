#!/bin/bash

# Test runner script for zk-voto project
# This script provides various options for running tests

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to show usage
show_usage() {
    echo "Usage: $0 [OPTIONS] [TEST_TYPE]"
    echo ""
    echo "OPTIONS:"
    echo "  -h, --help              Show this help message"
    echo "  -v, --verbose           Run tests in verbose mode"
    echo "  -c, --coverage          Run tests with coverage report"
    echo "  -f, --fast              Run tests in parallel (faster)"
    echo "  -d, --docker            Run tests in Docker containers"
    echo "  -l, --local             Run tests locally (default)"
    echo "  --clean                 Clean up test containers and volumes"
    echo ""
    echo "TEST_TYPE:"
    echo "  unit                    Run only unit tests"
    echo "  integration             Run only integration tests"
    echo "  blockchain              Run only blockchain tests"
    echo "  all                     Run all tests (default)"
    echo ""
    echo "EXAMPLES:"
    echo "  $0                      # Run all tests locally"
    echo "  $0 -d unit              # Run unit tests in Docker"
    echo "  $0 -c integration       # Run integration tests with coverage"
    echo "  $0 -f all               # Run all tests in parallel"
    echo "  $0 --clean              # Clean up test environment"
}

# Default values
VERBOSE=false
COVERAGE=false
FAST=false
DOCKER=false
LOCAL=true
CLEAN=false
TEST_TYPE="all"

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_usage
            exit 0
            ;;
        -v|--verbose)
            VERBOSE=true
            shift
            ;;
        -c|--coverage)
            COVERAGE=true
            shift
            ;;
        -f|--fast)
            FAST=true
            shift
            ;;
        -d|--docker)
            DOCKER=true
            LOCAL=false
            shift
            ;;
        -l|--local)
            LOCAL=true
            DOCKER=false
            shift
            ;;
        --clean)
            CLEAN=true
            shift
            ;;
        unit|integration|blockchain|all)
            TEST_TYPE="$1"
            shift
            ;;
        *)
            print_error "Unknown option: $1"
            show_usage
            exit 1
            ;;
    esac
done

# Function to clean up test environment
cleanup() {
    print_status "Cleaning up test environment..."
    
    # Stop and remove test containers
    docker-compose -f docker-compose.test.yml down -v --remove-orphans 2>/dev/null || true
    docker-compose down -v --remove-orphans 2>/dev/null || true
    
    # Remove test volumes
    docker volume rm zk-voto_test_postgres_data 2>/dev/null || true
    docker volume rm zk-voto_ganache_data 2>/dev/null || true
    docker volume rm zk-voto_postgres_data 2>/dev/null || true
    docker volume rm zk-voto_ganache_data 2>/dev/null || true
    
    # Remove test images
    docker rmi zk-voto-backend 2>/dev/null || true
    docker rmi zk-voto_test-backend 2>/dev/null || true
    
    print_success "Cleanup completed"
}

# Function to run tests locally
run_local_tests() {
    print_status "Running tests locally..."
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        print_status "Creating virtual environment..."
        python -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    print_status "Installing dependencies..."
    pip install -r backend/requirements.txt
    pip install -r backend/tests/requirements-test.txt
    
    # Install additional test dependencies
    if [ "$COVERAGE" = true ]; then
        pip install pytest-cov
    fi
    
    if [ "$FAST" = true ]; then
        pip install pytest-xdist
    fi
    
    # Set up environment variables
    export DATABASE_URL="postgresql://root:hama123*@localhost:5432/ivoto_test"
    export GANACHE_URL="http://localhost:8545"
    export PYTHONPATH="${PWD}/backend"
    
    # Build pytest command
    PYTEST_CMD="pytest"
    
    if [ "$VERBOSE" = true ]; then
        PYTEST_CMD="$PYTEST_CMD -v"
    fi
    
    if [ "$COVERAGE" = true ]; then
        PYTEST_CMD="$PYTEST_CMD --cov=backend --cov-report=html --cov-report=term"
    fi
    
    if [ "$FAST" = true ]; then
        PYTEST_CMD="$PYTEST_CMD -n auto"
    fi
    
    # Add test directory based on test type
    case $TEST_TYPE in
        unit)
            PYTEST_CMD="$PYTEST_CMD backend/tests/unit/"
            ;;
        integration)
            PYTEST_CMD="$PYTEST_CMD backend/tests/integration/"
            ;;
        blockchain)
            PYTEST_CMD="$PYTEST_CMD backend/tests/blockchain/"
            ;;
        all)
            PYTEST_CMD="$PYTEST_CMD backend/tests/"
            ;;
    esac
    
    # Run tests
    print_status "Executing: $PYTEST_CMD"
    eval $PYTEST_CMD
    
    print_success "Local tests completed"
}

# Function to run tests in Docker
run_docker_tests() {
    print_status "Running tests in Docker..."
    
    # Build test images
    print_status "Building test images..."
    docker-compose -f docker-compose.test.yml build
    
    # Run tests based on type
    case $TEST_TYPE in
        unit)
            print_status "Running unit tests..."
            docker-compose -f docker-compose.test.yml run --rm unit-tests
            ;;
        integration)
            print_status "Running integration tests..."
            docker-compose -f docker-compose.test.yml run --rm integration-tests
            ;;
        blockchain)
            print_status "Running blockchain tests..."
            docker-compose -f docker-compose.test.yml run --rm blockchain-tests
            ;;
        all)
            print_status "Running all tests..."
            docker-compose -f docker-compose.test.yml run --rm test-backend
            ;;
    esac
    
    print_success "Docker tests completed"
}

# Main execution
if [ "$CLEAN" = true ]; then
    cleanup
    exit 0
fi

print_status "Starting test execution..."
print_status "Test type: $TEST_TYPE"
print_status "Mode: $([ "$LOCAL" = true ] && echo "Local" || echo "Docker")"
print_status "Verbose: $VERBOSE"
print_status "Coverage: $COVERAGE"
print_status "Fast: $FAST"

if [ "$LOCAL" = true ]; then
    run_local_tests
else
    run_docker_tests
fi

print_success "All tests completed successfully!"

