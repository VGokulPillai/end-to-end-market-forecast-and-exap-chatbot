"""Unit tests for normalization_service."""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.normalization_service import (
    normalize_area_to_m2,
    normalize_fire_rating,
    normalize_length_to_mm,
    parse_numeric,
)


class TestNormalizeLengthToMm:
    def test_mm_value(self):
        assert normalize_length_to_mm("2100mm") == 2100.0

    def test_mm_with_space(self):
        assert normalize_length_to_mm("926 mm") == 926.0

    def test_meters(self):
        assert normalize_length_to_mm("2.1m") == 2100.0

    def test_cm(self):
        assert normalize_length_to_mm("210cm") == 2100.0

    def test_inches(self):
        result = normalize_length_to_mm("36inches")
        assert abs(result - 914.4) < 0.1

    def test_feet(self):
        result = normalize_length_to_mm("7ft")
        assert abs(result - 2133.6) < 0.1

    def test_decimal_mm(self):
        assert normalize_length_to_mm("44.5mm") == 44.5

    def test_plain_number(self):
        assert normalize_length_to_mm("2100") == 2100.0

    def test_empty(self):
        assert normalize_length_to_mm("") is None

    def test_none(self):
        assert normalize_length_to_mm(None) is None


class TestNormalizeFireRating:
    def test_fd30(self):
        assert normalize_fire_rating("FD30") == 30

    def test_fd60(self):
        assert normalize_fire_rating("FD60") == 60

    def test_fd120(self):
        assert normalize_fire_rating("FD120") == 120

    def test_minutes(self):
        assert normalize_fire_rating("30 minutes") == 30

    def test_hours(self):
        assert normalize_fire_rating("1.5 hours") == 90

    def test_e_classification(self):
        assert normalize_fire_rating("E30") == 30

    def test_ei_classification(self):
        assert normalize_fire_rating("EI60") == 60

    def test_plain_number(self):
        assert normalize_fire_rating("30") == 30

    def test_empty(self):
        assert normalize_fire_rating("") is None


class TestNormalizeAreaToM2:
    def test_m2(self):
        assert normalize_area_to_m2("1.5 m2") == 1.5

    def test_mm2(self):
        result = normalize_area_to_m2("1500000 mm2")
        assert abs(result - 1.5) < 0.001

    def test_cm2(self):
        result = normalize_area_to_m2("15000 cm2")
        assert abs(result - 1.5) < 0.001

    def test_empty(self):
        assert normalize_area_to_m2("") is None


class TestParseNumeric:
    def test_simple_int(self):
        assert parse_numeric("2100") == 2100.0

    def test_with_units(self):
        assert parse_numeric("2100mm") == 2100.0

    def test_decimal(self):
        assert parse_numeric("2.1m") == 2.1

    def test_empty(self):
        assert parse_numeric("") is None
