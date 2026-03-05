from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite database file (will be created automatically)
DATABASE_URL = "sqlite:///youtube_analytics.db"

# Create engine
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Set to False for production performance
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
    pool_recycle=1800
)

# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

# Base class for models
Base = declarative_base()
