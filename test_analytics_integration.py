import unittest
from datetime import datetime, timedelta
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base, Channel, Video
from app.analytics_queries import (
    get_top_10_videos,
    get_avg_duration,
    get_engagement_rate_videos,
    get_posting_frequency
)
from data_processing.metrics import (
    get_channel_metrics,
    get_optimal_posting_times,
    enhance_video_dataframe
)
import database.db_connection

# Mock DB Connection to use in-memory SQLite for testing
engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Patch the SessionLocal in the modules
# Since we import SessionLocal inside the functions in analytics_queries, we need to patch it there.
# But analytics_queries imports SessionLocal from database.db_connection
# We can patch database.db_connection.SessionLocal

from unittest.mock import patch

class TestAnalytics(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        Base.metadata.create_all(bind=engine)
        
    def setUp(self):
        self.session = TestingSessionLocal()
        # Seed data
        self.channel_id = "UC_TEST_123"
        self.channel = Channel(
            channel_id=self.channel_id,
            channel_name="Test Channel",
            subscribers=1000,
            total_views=50000,
            total_videos=5,
            description="Test Description",
            country="US"
        )
        self.session.add(self.channel)
        
        # Add Videos
        # Video 1: High views, long duration
        self.v1 = Video(
            video_id="v1", channel_id=self.channel_id, title="Video 1",
            views=10000, likes=500, comments=50, duration_seconds=600,
            published_date=datetime(2023, 1, 1, 10, 0, 0) # Sunday
        )
        # Video 2: Low views, short duration
        self.v2 = Video(
            video_id="v2", channel_id=self.channel_id, title="Video 2",
            views=100, likes=10, comments=1, duration_seconds=30,
            published_date=datetime(2023, 1, 2, 12, 0, 0) # Monday
        )
        self.session.add_all([self.v1, self.v2])
        self.session.commit()

    def tearDown(self):
        self.session.close()
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

    @patch('app.analytics_queries.SessionLocal')
    def test_get_top_10_videos(self, mock_session):
        mock_session.return_value = self.session
        df = get_top_10_videos(self.channel_id)
        self.assertEqual(len(df), 2)
        self.assertEqual(df.iloc[0]['Title'], "Video 1") # Most viewed
        
    @patch('app.analytics_queries.SessionLocal')
    def test_get_avg_duration(self, mock_session):
        mock_session.return_value = self.session
        avg = get_avg_duration(self.channel_id)
        # (600 + 30) / 2 = 315
        self.assertEqual(avg, 315.0)

    @patch('app.analytics_queries.SessionLocal')
    def test_engagement_rate(self, mock_session):
        mock_session.return_value = self.session
        df = get_engagement_rate_videos(self.channel_id)
        # V1: (500+50)/10000 = 0.055 -> 5.5%
        # V2: (10+1)/100 = 0.11 -> 11.0%
        
        # Sort desc by engagement rate
        self.assertEqual(df.iloc[0]['Title'], "Video 2")
        self.assertEqual(df.iloc[0]['Engagement Rate (%)'], 11.0)
        
    def test_metrics_logic(self):
        # Test Metrics Calculation (Pure Python, no DB mock needed usually, but we pass dictionaries)
        channel_data = {"Subscribers": 1000, "Total Views": 10100}
        video_df = pd.DataFrame([{
            "Views": 10000, "Likes": 500, "Comments": 50, "Duration (seconds)": 600, "Published Date": "2023-01-01"
        }, {
            "Views": 100, "Likes": 10, "Comments": 1, "Duration (seconds)": 30, "Published Date": "2023-01-02"
        }])
        
        metrics = get_channel_metrics(channel_data, video_df)
        self.assertEqual(metrics["Avg Views per Video"], 5050.0)
        self.assertEqual(metrics["Views per Subscriber"], 10.1)
        
    def test_posting_times(self):
        video_df = pd.DataFrame([
            {"Views": 100, "Duration (seconds)": 60, "published_at": None, "Published Date": datetime(2023, 1, 1, 10, 0, 0)}, # Sunday 10am
            {"Views": 200, "Duration (seconds)": 60, "published_at": None, "Published Date": datetime(2023, 1, 8, 10, 0, 0)}, # Sunday 10am
            {"Views": 50, "Duration (seconds)": 60, "published_at": None, "Published Date": datetime(2023, 1, 2, 12, 0, 0)} # Monday 12pm
        ])
        # enhance expects 'Likes' and 'Comments' for other functions called inside, but optimally just date/views
        video_df['Likes'] = 0
        video_df['Comments'] = 0
        
        best_day, best_hour = get_optimal_posting_times(video_df)
        self.assertEqual(best_day, "Sunday") # Higher median or count? We used median views.
        # Sunday: median of 100, 200 = 150
        # Monday: median of 50 = 50
        self.assertEqual(best_hour, 10)

if __name__ == '__main__':
    unittest.main()
