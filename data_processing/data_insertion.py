from sqlalchemy.orm import Session
from database.db_connection import SessionLocal
from database.models import Channel, Video
from data_processing.channel_extractor import extract_channel_data
from data_processing.video_extractor import get_channel_videos
from datetime import datetime
import pandas as pd
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_db_session():
    """
    Dependency to get a database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_channel_exists(session: Session, channel_id: str) -> bool:
    """
    Check if a channel already exists in the database.
    """
    return session.query(Channel).filter(Channel.channel_id == channel_id).first() is not None

def upsert_channel(session: Session, channel_data: dict, channel_id: str):
    """
    Insert or update channel data in the database.
    """
    existing_channel = session.query(Channel).filter(Channel.channel_id == channel_id).first()
    
    # Parse published_at if it's a string, assuming 'YYYY-MM-DD' from format_date in youtube_api
    # If it's already a datetime, keep it. If 'N/A', handle it.
    published_at_val = channel_data.get("Published At")
    if isinstance(published_at_val, str) and published_at_val != "N/A":
        try:
             # Basic check, though youtube_api format_date returns YYYY-MM-DD
            published_at_val = datetime.strptime(published_at_val, "%Y-%m-%d")
        except ValueError:
            published_at_val = None
    elif published_at_val == "N/A":
        published_at_val = None

    if existing_channel:
        # Update existing channel
        existing_channel.channel_name = channel_data.get("Channel Name")
        existing_channel.subscribers = channel_data.get("Subscribers")
        existing_channel.total_views = channel_data.get("Total Views")
        existing_channel.total_videos = channel_data.get("Total Videos")
        existing_channel.description = channel_data.get("Description")
        existing_channel.country = channel_data.get("Country")
        existing_channel.custom_url = channel_data.get("Custom URL")
        # existing_channel.published_at = published_at_val # Usually doesn't change
        print(f"Updated channel: {channel_data.get('Channel Name')}")
    else:
        # Insert new channel
        new_channel = Channel(
            channel_id=channel_id,
            channel_name=channel_data.get("Channel Name"),
            subscribers=channel_data.get("Subscribers"),
            total_views=channel_data.get("Total Views"),
            total_videos=channel_data.get("Total Videos"),
            description=channel_data.get("Description"),
            published_at=published_at_val,
            country=channel_data.get("Country"),
            custom_url=channel_data.get("Custom URL")
        )
        session.add(new_channel)
        print(f"Inserted new channel: {channel_data.get('Channel Name')}")
    try:
        session.commit()
        logger.info(f"Successfully upserted channel: {channel_data.get('Channel Name')}")
    except Exception as e:
        session.rollback()
        logger.error(f"Error upserting channel {channel_id}: {str(e)}")
        raise e

def insert_video_data(session: Session, video_df: pd.DataFrame, channel_id: str):
    """
    Insert video metadata and statistics into the database.
    Prevents duplicates and applies updates if necessary (though requirements say 'insert').
    For simplicity and robustness, we will update stats if video exists.
    """
    if video_df.empty:
        print("No video data to insert.")
        return

    for _, row in video_df.iterrows():
        video_id = row["Video ID"]
        existing_video = session.query(Video).filter(Video.video_id == video_id).first()
        
        # Parse dates
        pub_date = row["Published Date"]
        # pandas to_datetime might return Timestamp, which works with SQLAlchemy often, 
        # but let's ensure it's compatible.
        try:
            if pd.isna(pub_date):
                pub_date = None
            else:
                 # Check if it's already a datetime object (common with pd.to_datetime)
                if isinstance(pub_date, pd.Timestamp):
                     pub_date = pub_date.to_pydatetime()
        except Exception:
             pub_date = None
            
        if existing_video:
            # Update stats
            existing_video.views = row["Views"]
            existing_video.likes = row["Likes"]
            existing_video.comments = row["Comments"]
            existing_video.title = row["Title"] # Title might change
            existing_video.description = row["Description"]
            existing_video.thumbnail_url = row["Thumbnail URL"]
            # print(f"Updated video: {video_id}") # Verbose
        else:
            # Insert new video
            new_video = Video(
                video_id=video_id,
                channel_id=channel_id,
                title=row["Title"],
                description=row["Description"],
                published_date=pub_date,
                duration_seconds=row["Duration (seconds)"],
                views=row["Views"],
                likes=row["Likes"],
                comments=row["Comments"],
                thumbnail_url=row["Thumbnail URL"]
            )
            session.add(new_video)
            # print(f"Inserted video: {video_id}") # Verbose
            
    try:
        session.commit()
        logger.info(f"Processed {len(video_df)} videos for channel {channel_id}.")
    except Exception as e:
        session.rollback()
        logger.error(f"Error inserting video data for channel {channel_id}: {str(e)}")
        raise e
    
    return len(video_df)

def store_channel_data(channel_id: str):
    """
    Orchestrates the entire process: fetch channel, fetch videos, store everything.
    Returns a dictionary with status and details.
    """
    session = SessionLocal()
    result = {
        "status": "error",
        "message": "",
        "channel_name": "",
        "videos_processed": 0
    }
    
    try:
        # 1. Fetch and Upsert Channel
        print(f"Fetching data for channel ID: {channel_id}...")
        channel_df = extract_channel_data(channel_id)
        
        if channel_df is None or channel_df.empty:
            result["message"] = f"Could not fetch data for channel ID: {channel_id}"
            return result
        
        # Convert first row to dict
        channel_data = channel_df.iloc[0].to_dict()
        result["channel_name"] = channel_data.get("Channel Name", "Unknown")
        
        upsert_channel(session, channel_data, channel_id)

        # 2. Fetch and Insert Videos
        print(f"Fetching videos for channel ID: {channel_id}...")
        
        # We need to make sure get_channel_videos works correctly
        videos_df = get_channel_videos(channel_id)
        
        if videos_df is not None and not videos_df.empty:
            count = insert_video_data(session, videos_df, channel_id)
            result["videos_processed"] = count
        else:
            print("No videos found or error fetching videos.")
            
        result["status"] = "success"
        result["message"] = "Data storage completed successfully."

    except Exception as e:
        session.rollback()
        result["message"] = f"An error occurred during data storage: {e}"
        print(result["message"])
    finally:
        session.close()
        
    return result

if __name__ == "__main__":
    # Example usage for testing
    pass
