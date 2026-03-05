import pandas as pd
import streamlit as st
from sqlalchemy.orm import Session
from database.db_connection import SessionLocal
from database.models import Channel, Video

def get_db_session():
    """
    Get a database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@st.cache_data(ttl=600)
def get_stored_channels():
    """
    Fetch all channels stored in the database.
    
    Returns:
        list: A list of Channel objects.
    """
    session = SessionLocal()
    try:
        channels = session.query(Channel).all()
        return [
            {
                "id": c.channel_id, 
                "name": c.channel_name,
                "total_videos": c.total_videos
            } 
            for c in channels
        ]
    except Exception as e:
        print(f"Error fetching channels: {e}")
        return []
    finally:
        session.close()

@st.cache_data(ttl=600)
def get_channel_data_from_db(channel_id):
    """
    Fetch channel details from the database.
    
    Args:
        channel_id (str): The YouTube channel ID.
        
    Returns:
        dict: Channel metadata or None if not found.
    """
    session = SessionLocal()
    try:
        channel = session.query(Channel).filter(Channel.channel_id == channel_id).first()
        if channel:
            return {
                "Channel Name": channel.channel_name,
                "Subscribers": channel.subscribers,
                "Total Views": channel.total_views,
                "Total Videos": channel.total_videos,
                "Description": channel.description,
                "Country": channel.country,
                "Custom URL": channel.custom_url,
                "Published At": channel.published_at
            }
        return None
    except Exception as e:
        print(f"Error fetching channel data: {e}")
        return None
    finally:
        session.close()

@st.cache_data(ttl=300)
def get_videos_dataframe(channel_id, search_term=None):
    """
    Fetch all videos for a channel and return as a Pandas DataFrame,
    optionally filtering by search_term.
    """
    session = SessionLocal()
    try:
        query = session.query(Video).filter(Video.channel_id == channel_id)
        
        if search_term:
            search_pattern = f"%{search_term}%"
            query = query.filter(
                (Video.title.ilike(search_pattern)) | 
                (Video.description.ilike(search_pattern))
            )
            
        videos = query.all()
        
        if not videos:
            return pd.DataFrame()
            
        data = []
        for v in videos:
            data.append({
                "Title": v.title,
                "Published Date": v.published_date,
                "Views": v.views,
                "Likes": v.likes,
                "Comments": v.comments,
                "Duration (seconds)": v.duration_seconds,
                "Thumbnail": v.thumbnail_url
            })
            
        return pd.DataFrame(data)
    except Exception as e:
        print(f"Error fetching videos: {e}")
        return pd.DataFrame()
    finally:
        session.close()

def get_database_averages():
    """
    Fetch database-wide averages for benchmarking.
    """
    from sqlalchemy import func
    session = SessionLocal()
    try:
        # Calculate averages based on all stored channels
        res = session.query(
            func.avg(Channel.subscribers).label('avg_subscribers'),
            func.avg(Channel.total_views).label('avg_views'),
            func.avg(Channel.total_videos).label('avg_videos')
        ).first()
        
        # Calculate average views per video across the whole database
        video_views_res = session.query(func.avg(Video.views).label('avg_video_views')).first()
        
        return {
            "Avg Subscribers": int(res.avg_subscribers) if res.avg_subscribers else 0,
            "Avg Total Views": int(res.avg_views) if res.avg_views else 0,
            "Avg Total Videos": int(res.avg_videos) if res.avg_videos else 0,
            "Avg Views per Video": int(video_views_res.avg_video_views) if video_views_res.avg_video_views else 0
        }
    except Exception as e:
        print(f"Error fetching database averages: {e}")
        return {}
    finally:
        session.close()
