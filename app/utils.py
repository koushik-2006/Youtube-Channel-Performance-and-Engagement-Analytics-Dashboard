import pandas as pd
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

def get_stored_channels():
    """
    Fetch all channels stored in the database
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

def get_channel_data_from_db(channel_id):
    """
    Fetch channel details from the database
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

def get_videos_dataframe(channel_id):
    """
    Fetch all videos for a channel and return as a Pandas DataFrame
    """
    session = SessionLocal()
    try:
        videos = session.query(Video).filter(Video.channel_id == channel_id).all()
        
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
