import pandas as pd
from app.youtube_api import get_channel_details

def extract_channel_data(channel_id):
    try:
        data = get_channel_details(channel_id)

        if not data:
            return None

        df = pd.DataFrame([data])
        return df

    except Exception as e:
        print("Error while extracting channel data:", e)
        return None
