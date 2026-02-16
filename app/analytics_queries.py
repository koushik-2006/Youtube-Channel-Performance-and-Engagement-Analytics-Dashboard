from sqlalchemy import func, desc, extract
from sqlalchemy.orm import Session
from database.models import Video, Channel
from database.db_connection import SessionLocal
import pandas as pd

def get_db_session():
    session = SessionLocal()
    try:
        return session
    finally:
        session.close() # careful, if we return session we shouldn't close it immediately if we use it outside. 
        # Actually better to use context manager in the functions themselves.

def get_top_10_videos(channel_id: str):
    """
    Returns the top 10 most viewed videos for a given channel.
    """
    session = SessionLocal()
    try:
        videos = session.query(Video)\
            .filter(Video.channel_id == channel_id)\
            .order_by(desc(Video.views))\
            .limit(10)\
            .all()
        
        data = [{
            "Title": v.title,
            "Views": v.views,
            "Likes": v.likes,
            "Comments": v.comments,
            "Published Data": v.published_date
        } for v in videos]
        
        return pd.DataFrame(data)
    finally:
        session.close()

def get_avg_duration(channel_id: str):
    """
    Calculates the average video duration for a channel.
    """
    session = SessionLocal()
    try:
        result = session.query(func.avg(Video.duration_seconds))\
            .filter(Video.channel_id == channel_id)\
            .scalar()
        return round(result, 2) if result else 0
    finally:
        session.close()

def get_engagement_rate_videos(channel_id: str):
    """
    Calculates engagement rate (likes + comments / views) for each video.
    Returns DataFrame with top engagement videos.
    """
    session = SessionLocal()
    try:
        # We can calculate this in Python or SQL. SQL is more efficient for sorting.
        # (likes + comments) / NULLIF(views, 0) * 100
        
        stmt = session.query(
            Video.title,
            Video.views,
            Video.likes,
            Video.comments,
            ((Video.likes + Video.comments) * 100.0 / func.nullif(Video.views, 0)).label('engagement_rate')
        ).filter(Video.channel_id == channel_id)\
         .order_by(desc('engagement_rate'))
        
        results = stmt.all()
        
        data = [{
            "Title": r.title,
            "Views": r.views,
            "Likes": r.likes,
            "Comments": r.comments,
            "Engagement Rate (%)": round(r.engagement_rate, 2) if r.engagement_rate else 0
        } for r in results]
        
        return pd.DataFrame(data)
    finally:
        session.close()

def get_posting_frequency(channel_id: str):
    """
    Analyzes posting frequency (videos per year/month/day).
    For simplicity, let's do monthly frequency.
    """
    session = SessionLocal()
    try:
        # SQLite uses strftime
        # We want to group by Year-Month
        
        # Note: 'published_date' is DateTime.
        # SQLAlchemy extract('year', ...) works generally.
        
        results = session.query(
            func.strftime('%Y-%m', Video.published_date).label('month_year'),
            func.count(Video.id).label('video_count')
        ).filter(Video.channel_id == channel_id)\
         .group_by('month_year')\
         .order_by('month_year').all()
            
        data = [{"Month": r.month_year, "Videos": r.video_count} for r in results]
        return pd.DataFrame(data)
    finally:
        session.close()

def get_overall_channel_stats(channel_id: str):
    """
    Returns aggregated stats for verification or summary.
    """
    session = SessionLocal()
    try:
        res = session.query(
            func.sum(Video.views).label('total_views'),
            func.sum(Video.likes).label('total_likes'),
            func.sum(Video.comments).label('total_comments'),
            func.count(Video.id).label('total_videos')
        ).filter(Video.channel_id == channel_id).first()
        
        if res:
             return {
                 "Total Views": res.total_views,
                 "Total Likes": res.total_likes,
                 "Total Comments": res.total_comments,
                 "Total Videos": res.total_videos
             }
        return {}
    finally:
        session.close()
