#!/bin/bash

# Setup script for test environment
# This script sets up the test environment for zk-voto project

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are available"
}

# Check if Python is installed
check_python() {
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3 first."
        exit 1
    fi
    
    print_success "Python 3 is available"
}

# Setup local Python environment
setup_python_env() {
    print_status "Setting up Python environment..."
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        print_status "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip
    print_status "Upgrading pip..."
    pip install --upgrade pip
    
    # Install dependencies
    print_status "Installing Python dependencies..."
    pip install -r backend/requirements.txt
    pip install -r backend/tests/requirements-test.txt
    
    print_success "Python environment setup completed"
}

# Setup Docker environment
setup_docker_env() {
    print_status "Setting up Docker environment..."
    
    # Build test images
    print_status "Building Docker images..."
    docker-compose -f docker-compose.test.yml build
    
    print_success "Docker environment setup completed"
}

# Setup database
setup_database() {
    print_status "Setting up test database..."
    
    # Start database service
    print_status "Starting database service..."
    docker-compose -f docker-compose.test.yml up -d test-db
    
    # Wait for database to be ready
    print_status "Waiting for database to be ready..."
    sleep 10
    
    # Setup test database
    print_status "Setting up test database schema..."
    docker-compose -f docker-compose.test.yml run --rm test-backend python tests/setup_test_db.py
    
    print_success "Database setup completed"
}

# Setup Ganache
setup_ganache() {
    print_status "Setting up Ganache blockchain..."
    
    # Start Ganache service
    print_status "Starting Ganache service..."
    docker-compose -f docker-compose.test.yml up -d ganache
    
    # Wait for Ganache to be ready
    print_status "Waiting for Ganache to be ready..."
    sleep 10
    
    print_success "Ganache setup completed"
}

# Run basic tests
run_basic_tests() {
    print_status "Running basic tests to verify setup..."
    
    # Run unit tests
    print_status "Running unit tests..."
    docker-compose -f docker-compose.test.yml run --rm unit-tests
    
    print_success "Basic tests completed successfully"
}

# Main setup function
main() {
    print_status "Starting test environment setup..."
    
    # Check prerequisites
    check_docker
    check_python
    
    # Setup environments
    setup_python_env
    setup_docker_env
    
    # Setup services
    setup_database
    setup_ganache
    
    # Run basic tests
    run_basic_tests
    
    print_success "Test environment setup completed successfully!"
    print_status "You can now run tests using:"
    print_status "  ./scripts/run_tests.sh                    # Run all tests locally"
    print_status "  ./scripts/run_tests.sh -d                 # Run all tests in Docker"
    print_status "  ./scripts/run_tests.sh unit               # Run only unit tests"
    print_status "  ./scripts/run_tests.sh integration        # Run only integration tests"
    print_status "  ./scripts/run_tests.sh blockchain         # Run only blockchain tests"
}

# Run main function
main "$@"
