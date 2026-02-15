from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database.db_connection import Base


class Channel(Base):
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(String, unique=True, index=True)
    channel_name = Column(String)
    subscribers = Column(Integer)
    total_views = Column(Integer)
    total_videos = Column(Integer)
    description = Column(String)
    published_at = Column(DateTime)   # ✅ changed
    country = Column(String)
    custom_url = Column(String)


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String, unique=True, index=True)
    channel_id = Column(String, ForeignKey("channels.channel_id"))
    title = Column(String)
    description = Column(String)
    published_date = Column(DateTime)
    duration_seconds = Column(Integer)
    views = Column(Integer)
    likes = Column(Integer)
    comments = Column(Integer)
    thumbnail_url = Column(String)
