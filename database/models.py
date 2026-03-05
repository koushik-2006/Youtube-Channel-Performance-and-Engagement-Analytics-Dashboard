from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database.db_connection import Base


class Channel(Base):
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, index=True)
    channel_id = Column(String, unique=True, index=True)
    channel_name = Column(String, index=True)
    subscribers = Column(Integer, index=True)
    total_views = Column(Integer, index=True)
    total_videos = Column(Integer)
    description = Column(String)
    published_at = Column(DateTime)
    country = Column(String)
    custom_url = Column(String)


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String, unique=True, index=True)
    channel_id = Column(String, ForeignKey("channels.channel_id"))
    title = Column(String)
    description = Column(String)
    published_date = Column(DateTime, index=True)
    duration_seconds = Column(Integer, index=True)
    views = Column(Integer, index=True)
    likes = Column(Integer, index=True)
    comments = Column(Integer)
    thumbnail_url = Column(String)
