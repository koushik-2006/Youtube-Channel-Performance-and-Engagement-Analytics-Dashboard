import pandas as pd
from sqlalchemy.orm import Session
from datetime import datetime

from database.db_connection import engine
from database.models import Channel, Video


def load_data():
    print("Loading CSV files...")

    channel_df = pd.read_csv("data/channel_data.csv")
    video_df = pd.read_csv("data/video_data.csv")

    session = Session(bind=engine)

    try:
        # ===============================
        # INSERT CHANNEL DATA
        # ===============================
        for _, row in channel_df.iterrows():
            channel = Channel(
                channel_id=row["Custom URL"],  # ✅ stable unique value
                channel_name=row["Channel Name"],
                subscribers=int(row["Subscribers"]),
                total_views=int(row["Total Views"]),
                total_videos=int(row["Total Videos"]),
                description=row["Description"],
                published_at=pd.to_datetime(row["Published At"]),
                country=row["Country"],
                custom_url=row["Custom URL"]
            )
            session.merge(channel)

        session.commit()
        print("Channel data inserted successfully!")

        # Get channel_id for FK reference
        channel_id_fk = channel_df.iloc[0]["Custom URL"]

        # ===============================
        # INSERT VIDEO DATA
        # ===============================
        for _, row in video_df.iterrows():
            video = Video(
                video_id=row["Video ID"],
                channel_id=channel_id_fk,  # ✅ correct FK
                title=row["Title"],
                description=row["Description"],
                published_date=pd.to_datetime(row["Published Date"], errors="coerce"),
                duration_seconds=int(row["Duration (seconds)"]),
                views=int(row["Views"]),
                likes=int(row["Likes"]),
                comments=int(row["Comments"]),
                thumbnail_url=row["Thumbnail URL"]
            )
            session.merge(video)

        session.commit()
        print("Video data inserted successfully!")

    except Exception as e:
        session.rollback()
        print("Error while loading data:", e)

    finally:
        session.close()


if __name__ == "__main__":
    load_data()
