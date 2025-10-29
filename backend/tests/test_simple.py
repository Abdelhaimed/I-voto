"""
Simple test to verify the basic test infrastructure works without any complex dependencies.
"""

import pytest
import os

def test_basic_imports():
    """Test that basic modules can be imported."""
    try:
        from fastapi import FastAPI
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        assert True
    except ImportError as e:
        pytest.fail(f"Failed to import basic modules: {e}")

def test_environment_variables():
    """Test that environment variables are set."""
    assert os.getenv("DB_USER") is not None
    assert os.getenv("DB_PASSWORD") is not None
    assert os.getenv("DB_HOST") is not None
    assert os.getenv("DB_PORT") is not None
    assert os.getenv("DB_NAME") is not None

def test_pytest_working():
    """Test that pytest is working correctly."""
    assert True

def test_simple_math():
    """Test basic functionality."""
    assert 1 + 1 == 2
    assert "hello" + " " + "world" == "hello world"

def test_list_operations():
    """Test list operations."""
    test_list = [1, 2, 3, 4, 5]
    assert len(test_list) == 5
    assert 3 in test_list
    assert 6 not in test_list

def test_dict_operations():
    """Test dictionary operations."""
    test_dict = {"key1": "value1", "key2": "value2"}
    assert "key1" in test_dict
    assert test_dict["key1"] == "value1"
    assert len(test_dict) == 2
