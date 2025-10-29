# Testing Guide for zk-voto

This document provides comprehensive information about testing the zk-voto project, including unit tests, integration tests, and blockchain tests with Ganache.

## Table of Contents

- [Overview](#overview)
- [Test Structure](#test-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Test Types](#test-types)
- [Running Tests](#running-tests)
- [Test Configuration](#test-configuration)
- [Docker Testing](#docker-testing)
- [Ganache Integration](#ganache-integration)
- [Coverage Reports](#coverage-reports)
- [Troubleshooting](#troubleshooting)

## Overview

The zk-voto project includes comprehensive testing infrastructure with:

- **Unit Tests**: Test individual services and models in isolation
- **Integration Tests**: Test API endpoints and database operations
- **Blockchain Tests**: Test smart contract interactions with Ganache
- **Docker Support**: Run tests in isolated containers
- **Coverage Reports**: Track test coverage and identify gaps

## Test Structure

```
backend/tests/
├── conftest.py                 # Pytest configuration and fixtures
├── pytest.ini                 # Pytest settings
├── requirements-test.txt       # Test dependencies
├── setup_test_db.py           # Database setup for tests
├── unit/                      # Unit tests
│   ├── test_organization_service.py
│   ├── test_election_service.py
│   └── test_vote_token_service.py
├── integration/               # Integration tests
│   ├── test_organization_api.py
│   ├── test_election_api.py
│   └── test_vote_token_api.py
└── blockchain/                # Blockchain tests
    └── test_ganache_integration.py
```

## Prerequisites

### Required Software

- **Python 3.8+**: For running tests locally
- **Docker & Docker Compose**: For containerized testing
- **PostgreSQL**: For database testing (via Docker)
- **Node.js**: For blockchain testing tools

### Required Services

- **PostgreSQL**: Test database
- **Ganache**: Local blockchain for testing

## Quick Start

### 1. Setup Test Environment

**Linux/macOS:**
```bash
chmod +x scripts/setup_test_env.sh
./scripts/setup_test_env.sh
```

**Windows:**
```cmd
scripts\setup_test_env.bat
```

### 2. Run All Tests

**Linux/macOS:**
```bash
./scripts/run_tests.sh
```

**Windows:**
```cmd
scripts\run_tests.bat
```

## Test Types

### Unit Tests

Test individual components in isolation using mocks and fixtures.

**Location**: `backend/tests/unit/`

**Examples**:
- Service layer business logic
- Model validation
- Utility functions
- Error handling

**Run unit tests only**:
```bash
./scripts/run_tests.sh unit
```

### Integration Tests

Test API endpoints and database interactions with real database connections.

**Location**: `backend/tests/integration/`

**Examples**:
- API endpoint responses
- Database CRUD operations
- Authentication flows
- Data validation

**Run integration tests only**:
```bash
./scripts/run_tests.sh integration
```

### Blockchain Tests

Test smart contract interactions using Ganache local blockchain.

**Location**: `backend/tests/blockchain/`

**Examples**:
- Ganache connection
- Account management
- Transaction sending
- Contract deployment
- Time manipulation

**Run blockchain tests only**:
```bash
./scripts/run_tests.sh blockchain
```

## Running Tests

### Local Testing

Run tests on your local machine with Python virtual environment:

```bash
# Run all tests
./scripts/run_tests.sh -l

# Run with coverage
./scripts/run_tests.sh -c

# Run in verbose mode
./scripts/run_tests.sh -v

# Run in parallel (faster)
./scripts/run_tests.sh -f
```

### Docker Testing

Run tests in isolated Docker containers:

```bash
# Run all tests in Docker
./scripts/run_tests.sh -d

# Run specific test type in Docker
./scripts/run_tests.sh -d unit
./scripts/run_tests.sh -d integration
./scripts/run_tests.sh -d blockchain
```

### Manual Testing

You can also run tests manually:

```bash
# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate.bat  # Windows

# Set environment variables
export DATABASE_URL="postgresql://root:hama123*@localhost:5432/ivoto_test"
export GANACHE_URL="http://localhost:8545"

# Run tests
pytest backend/tests/ -v
```

## Test Configuration

### Pytest Configuration

The `backend/tests/pytest.ini` file contains:

- Test discovery patterns
- Output formatting
- Markers for test categorization
- Coverage settings
- Warning filters

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://root:hama123*@localhost:5432/ivoto_test` |
| `GANACHE_URL` | Ganache blockchain URL | `http://localhost:8545` |
| `PYTHONPATH` | Python path for imports | `./backend` |

### Test Markers

Use pytest markers to categorize tests:

```python
@pytest.mark.unit
def test_organization_creation():
    pass

@pytest.mark.integration
def test_api_endpoint():
    pass

@pytest.mark.blockchain
def test_ganache_connection():
    pass
```

## Docker Testing

### Test Services

The `docker-compose.test.yml` defines several test services:

- **test-db**: PostgreSQL database for testing
- **ganache**: Local blockchain for testing
- **test-backend**: Main test runner
- **unit-tests**: Unit tests only
- **integration-tests**: Integration tests only
- **blockchain-tests**: Blockchain tests only

### Running Specific Docker Tests

```bash
# Run only unit tests
docker-compose -f docker-compose.test.yml run --rm unit-tests

# Run only integration tests
docker-compose -f docker-compose.test.yml run --rm integration-tests

# Run only blockchain tests
docker-compose -f docker-compose.test.yml run --rm blockchain-tests

# Run all tests
docker-compose -f docker-compose.test.yml run --rm test-backend
```

## Ganache Integration

### Ganache Configuration

Ganache is configured with:

- **Network ID**: 1337
- **Gas Limit**: 6,721,975
- **Gas Price**: 20 Gwei
- **Accounts**: 10 test accounts
- **Balance**: 100 ETH per account
- **Deterministic**: Same accounts every time

### Ganache Features Tested

- Connection verification
- Account management
- Transaction sending
- Block mining
- Time manipulation
- Snapshot/revert functionality

### Using Ganache in Tests

```python
import pytest
from web3 import Web3

@pytest.fixture
def ganache_url():
    return "http://localhost:8545"

@pytest.fixture
def web3(ganache_url):
    return Web3(Web3.HTTPProvider(ganache_url))

def test_ganache_connection(web3):
    assert web3.is_connected()
```

## Coverage Reports

### Generate Coverage Report

```bash
# Run tests with coverage
./scripts/run_tests.sh -c

# Coverage report will be generated in:
# - Terminal output
# - HTML report: htmlcov/index.html
```

### Coverage Configuration

Coverage is configured in `pytest.ini`:

- **Source**: All Python files in backend
- **Exclude**: Tests, migrations, cache files
- **Format**: HTML and terminal reports
- **Threshold**: Configurable coverage requirements

## Troubleshooting

### Common Issues

#### 1. Database Connection Issues

**Problem**: Tests fail with database connection errors

**Solution**:
```bash
# Check if database is running
docker-compose -f docker-compose.test.yml ps test-db

# Restart database
docker-compose -f docker-compose.test.yml restart test-db

# Check database logs
docker-compose -f docker-compose.test.yml logs test-db
```

#### 2. Ganache Connection Issues

**Problem**: Blockchain tests fail with connection errors

**Solution**:
```bash
# Check if Ganache is running
docker-compose -f docker-compose.test.yml ps ganache

# Restart Ganache
docker-compose -f docker-compose.test.yml restart ganache

# Check Ganache logs
docker-compose -f docker-compose.test.yml logs ganache
```

#### 3. Port Conflicts

**Problem**: Ports 5432, 5433, or 8545 are already in use

**Solution**:
```bash
# Check what's using the ports
netstat -tulpn | grep :5432
netstat -tulpn | grep :8545

# Kill processes using the ports
sudo kill -9 <PID>

# Or change ports in docker-compose.test.yml
```

#### 4. Permission Issues

**Problem**: Permission denied when running scripts

**Solution**:
```bash
# Make scripts executable
chmod +x scripts/*.sh

# Or run with bash
bash scripts/run_tests.sh
```

#### 5. Docker Build Issues

**Problem**: Docker build fails

**Solution**:
```bash
# Clean Docker cache
docker system prune -a

# Rebuild without cache
docker-compose -f docker-compose.test.yml build --no-cache
```

### Debug Mode

Run tests in debug mode for more verbose output:

```bash
# Enable debug logging
export PYTEST_LOG_LEVEL=DEBUG
./scripts/run_tests.sh -v
```

### Clean Environment

Reset the test environment:

```bash
# Clean up everything
./scripts/run_tests.sh --clean

# Or manually
docker-compose -f docker-compose.test.yml down -v
docker system prune -a
```

## Best Practices

### Writing Tests

1. **Use descriptive test names**: `test_create_organization_success()`
2. **Follow AAA pattern**: Arrange, Act, Assert
3. **Use fixtures for common setup**: Database sessions, test data
4. **Mock external dependencies**: Database, APIs, blockchain
5. **Test edge cases**: Error conditions, boundary values
6. **Keep tests independent**: Each test should be able to run alone

### Test Organization

1. **Group related tests**: Use classes for related test methods
2. **Use markers**: Categorize tests with pytest markers
3. **Separate concerns**: Unit, integration, and blockchain tests
4. **Use fixtures**: Share common test setup across tests

### Performance

1. **Use parallel execution**: `pytest -n auto` for faster tests
2. **Mock expensive operations**: Database, network calls
3. **Use test database**: Separate from development database
4. **Clean up resources**: Properly close connections, clean data

## Contributing

When adding new tests:

1. Follow the existing test structure
2. Add appropriate markers
3. Update this documentation if needed
4. Ensure tests pass in both local and Docker environments
5. Add tests for new features and bug fixes

## Support

For testing-related issues:

1. Check this documentation
2. Review test logs
3. Check Docker container logs
4. Verify environment setup
5. Create an issue with detailed error information
