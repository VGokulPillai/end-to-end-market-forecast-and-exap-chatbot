"""Unit tests for extraction_service regex pre-extraction."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.extraction_service import _regex_pre_extract


class TestRegexPreExtract:
    def test_dimension_pattern(self):
        result = _regex_pre_extract("The door is 2100mm x 926mm x 44mm")
        assert result["height_mm"] == 2100.0
        assert result["width_mm"] == 926.0
        assert result["thickness_mm"] == 44.0

    def test_dimension_meters(self):
        result = _regex_pre_extract("Door dimensions 2.1m x 0.926m")
        assert result["height_mm"] == 2100.0
        assert result["width_mm"] == 926.0

    def test_individual_dimensions(self):
        result = _regex_pre_extract("height: 2040mm, width: 900mm, thickness: 54mm")
        assert result["height_mm"] == 2040.0
        assert result["width_mm"] == 900.0
        assert result["thickness_mm"] == 54.0

    def test_fire_rating(self):
        result = _regex_pre_extract("This is an FD30 door")
        assert result["fire_rating_minutes"] == 30

    def test_fire_rating_fd60(self):
        result = _regex_pre_extract("FD60 rated fire door")
        assert result["fire_rating_minutes"] == 60

    def test_single_leaf(self):
        result = _regex_pre_extract("single leaf door")
        assert result["leaf_count"] == 1

    def test_double_leaf(self):
        result = _regex_pre_extract("double leaf door")
        assert result["leaf_count"] == 2

    def test_empty_string(self):
        result = _regex_pre_extract("")
        assert result == {}

    def test_no_dimensions(self):
        result = _regex_pre_extract("I need help with my fire door")
        assert "height_mm" not in result
        assert "width_mm" not in result

    def test_mixed_content(self):
        result = _regex_pre_extract(
            "I want to increase an FD30 single leaf door from 2040mm x 926mm to height 2100mm"
        )
        assert result["fire_rating_minutes"] == 30
        assert result["leaf_count"] == 1
        # Should pick up the dimension pattern
        assert "height_mm" in result or "width_mm" in result
