import pytest
import pandas as pd
from data_processing.metrics import calculate_engagement_rate, enhance_video_dataframe

def test_calculate_engagement_rate():
    assert calculate_engagement_rate(100, 10, 5) == 15.0
    assert calculate_engagement_rate(0, 10, 5) == 0.0
    assert calculate_engagement_rate(1000, 0, 0) == 0.0

def test_enhance_video_dataframe():
    df = pd.DataFrame({
        "Views": [100, 200],
        "Likes": [10, 20],
        "Comments": [5, 10],
        "Published Date": ["2023-01-01 12:00:00", "2023-01-02 15:00:00"],
        "Duration (seconds)": [30, 700]
    })
    
    enhanced = enhance_video_dataframe(df)
    
    assert "Engagement Rate (%)" in enhanced.columns
    assert "Performance Score" in enhanced.columns
    assert "Duration Category" in enhanced.columns
    assert enhanced.iloc[0]["Duration Category"] == "Short (<1m)"
    assert enhanced.iloc[1]["Duration Category"] == "Long (>10m)"
    assert enhanced.iloc[0]["Engagement Rate (%)"] == 15.0
