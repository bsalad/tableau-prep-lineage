"""Pytest configuration and fixtures."""

import pytest
from pathlib import Path


@pytest.fixture
def sample_flow_dir():
    """Get path to sample flow files."""
    return Path(__file__).parent / "fixtures" / "sample_flows"


@pytest.fixture
def temp_output_dir(tmp_path):
    """Create a temporary output directory."""
    return tmp_path / "output"
