"""Unit tests untuk transform module"""
import pytest
import pandas as pd
from utils.transform import (clean_price, clean_rating, clean_colors, 
    clean_size, clean_gender, remove_invalid_products, transform_data)

class TestCleanPrice:
    def test_clean_price_valid(self):
        assert clean_price("$50", 16000) == 800000.0
    
    def test_clean_price_none(self):
        assert clean_price(None) is None
    
    def test_clean_price_invalid(self):
        with pytest.raises(ValueError):
            clean_price("invalid")

class TestCleanRating:
    def test_clean_rating_valid(self):
        assert clean_rating("4.5 / 5") == 4.5
    
    def test_clean_rating_none(self):
        assert clean_rating(None) is None
    
    def test_clean_rating_out_of_range(self):
        assert clean_rating("10") is None

class TestCleanColors:
    def test_clean_colors_valid(self):
        assert clean_colors("3 Colors") == 3
    
    def test_clean_colors_none(self):
        assert clean_colors(None) is None

class TestCleanSize:
    def test_clean_size_valid(self):
        assert clean_size("Size: M") == "M"
    
    def test_clean_size_none(self):
        assert clean_size(None) is None

class TestCleanGender:
    def test_clean_gender_valid(self):
        assert clean_gender("Gender: Male") == "Male"
    
    def test_clean_gender_none(self):
        assert clean_gender(None) is None

class TestRemoveInvalidProducts:
    def test_remove_invalid_products(self):
        df = pd.DataFrame({'Title': ['P1', 'Unknown Product', 'P2'], 'Price': [1,2,3]})
        result = remove_invalid_products(df)
        assert len(result) == 2

class TestTransformData:
    def test_transform_data_success(self):
        raw = [{'Title': 'P1', 'Price': '$50', 'Rating': '4.5', 'Colors': '3 Colors',
                'Size': 'Size: M', 'Gender': 'Gender: Male', 'Timestamp': '2024-01-01 10:00:00'}]
        result = transform_data(raw)
        assert len(result) == 1
        assert result['Price'].dtype == float
