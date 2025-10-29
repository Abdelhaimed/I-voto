"""
Completely isolated test that doesn't import the main application.
This test runs without any dependencies on the main codebase.
"""

import pytest
import os

def test_python_basics():
    """Test basic Python functionality."""
    assert 1 + 1 == 2
    assert "hello" + " " + "world" == "hello world"
    assert len([1, 2, 3]) == 3

def test_imports():
    """Test that we can import basic Python modules."""
    import sys
    import os
    import json
    import datetime
    assert sys.version_info.major >= 3
    assert os.name is not None
    assert json.dumps({"test": "value"}) == '{"test": "value"}'
    assert datetime.datetime.now() is not None

def test_environment():
    """Test environment variables."""
    # These should be set by Docker
    assert os.getenv("DB_USER") is not None
    assert os.getenv("DB_PASSWORD") is not None
    assert os.getenv("DB_HOST") is not None
    assert os.getenv("DB_PORT") is not None
    assert os.getenv("DB_NAME") is not None

def test_pytest_functionality():
    """Test that pytest is working correctly."""
    assert True
    assert pytest.__version__ is not None

def test_data_structures():
    """Test various data structures."""
    # List operations
    test_list = [1, 2, 3, 4, 5]
    assert len(test_list) == 5
    assert 3 in test_list
    assert 6 not in test_list
    assert test_list[0] == 1
    assert test_list[-1] == 5
    
    # Dictionary operations
    test_dict = {"key1": "value1", "key2": "value2"}
    assert "key1" in test_dict
    assert test_dict["key1"] == "value1"
    assert len(test_dict) == 2
    
    # Set operations
    test_set = {1, 2, 3, 4, 5}
    assert len(test_set) == 5
    assert 3 in test_set
    assert 6 not in test_set

def test_string_operations():
    """Test string operations."""
    test_string = "Hello, World!"
    assert len(test_string) == 13
    assert test_string.upper() == "HELLO, WORLD!"
    assert test_string.lower() == "hello, world!"
    assert test_string.split(", ") == ["Hello", "World!"]

def test_math_operations():
    """Test mathematical operations."""
    assert 2 ** 3 == 8
    assert 10 / 2 == 5.0
    assert 10 // 3 == 3
    assert 10 % 3 == 1
    assert abs(-5) == 5
    assert max(1, 2, 3) == 3
    assert min(1, 2, 3) == 1

def test_control_structures():
    """Test control structures."""
    # If-else
    x = 5
    if x > 3:
        result = "greater"
    else:
        result = "smaller"
    assert result == "greater"
    
    # Loops
    numbers = []
    for i in range(3):
        numbers.append(i)
    assert numbers == [0, 1, 2]
    
    # List comprehension
    squares = [x**2 for x in range(5)]
    assert squares == [0, 1, 4, 9, 16]

def test_exception_handling():
    """Test exception handling."""
    try:
        result = 10 / 0
    except ZeroDivisionError:
        result = "error"
    assert result == "error"
    
    # Test that we can raise and catch exceptions
    with pytest.raises(ValueError):
        raise ValueError("Test error")

def test_file_operations():
    """Test file operations."""
    # Test that we can work with temporary files
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("test content")
        temp_file = f.name
    
    # Read the file back
    with open(temp_file, 'r') as f:
        content = f.read()
    assert content == "test content"
    
    # Clean up
    os.unlink(temp_file)
