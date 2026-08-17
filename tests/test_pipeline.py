"""
Unit Tests for Data Transformation (tests/test_pipeline.py)
"""

import pandas as pd
import pytest
from src.transformation import DataTransformer


@pytest.fixture
def sample_raw_data():
    """Provides a controlled 5-day dummy DataFrame for testing."""
    return pd.DataFrame({
        "date": ["2026-08-10", "2026-08-11", "2026-08-12", "2026-08-13", "2026-08-14"],
        "open": [100.0, 102.0, 101.0, 105.0, 107.0],
        "high": [103.0, 104.0, 103.0, 108.0, 109.0],
        "low": [99.0, 101.0, 100.0, 104.0, 106.0],
        "close": [100.0, 105.0, 100.0, 110.0, 120.0],
        "volume": [1000, 1200, 1100, 1500, 1800],
        "symbol": ["TEST", "TEST", "TEST", "TEST", "TEST"]
    })


def test_transformer_output_shape(sample_raw_data):
    """Verify that transformation adds the expected feature columns."""
    transformer = DataTransformer(sma_window=3, rsi_window=3)
    transformed_df = transformer.process_data(sample_raw_data)

    assert transformed_df is not None
    assert len(transformed_df) == 5
    assert "daily_return" in transformed_df.columns
    assert "sma_3" in transformed_df.columns
    assert "rsi_3" in transformed_df.columns


def test_daily_return_calculation(sample_raw_data):
    """Verify that percentage returns are computed accurately."""
    transformer = DataTransformer(sma_window=3, rsi_window=3)
    transformed_df = transformer.process_data(sample_raw_data)

    # Day 2 close went from 100 to 105 -> 5% increase (0.05)
    expected_day2_return = (105.0 - 100.0) / 100.0
    assert pytest.approx(transformed_df.loc[1, "daily_return"], 0.001) == expected_day2_return


def test_empty_dataframe_handling():
    """Verify transformer handles empty inputs without crashing."""
    transformer = DataTransformer()
    result = transformer.process_data(pd.DataFrame())
    assert result is None