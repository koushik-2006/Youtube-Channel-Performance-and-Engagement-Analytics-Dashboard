from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite database file (will be created automatically)
DATABASE_URL = "sqlite:///youtube_analytics.db"

# Create engine
engine = create_engine(
    DATABASE_URL,
    echo=True  # shows SQL queries in terminal (good for learning)
)

# Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

# Base class for models
Base = declarative_base()
