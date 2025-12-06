"""Tests for flow parser."""

import pytest
from pathlib import Path

from tableau_lineage.parser import FlowParser
from tableau_lineage.models import Flow


class TestFlowParser:
    """Tests for FlowParser class."""

    def test_parser_initialization(self):
        """Test parser initialization."""
        # This would need an actual flow file
        # For now, just test the class structure
        assert FlowParser is not None

    def test_parse_invalid_file(self):
        """Test parsing with invalid file path."""
        with pytest.raises(FileNotFoundError):
            parser = FlowParser("/nonexistent/file.tfl")

    # Add more tests here with actual flow files
