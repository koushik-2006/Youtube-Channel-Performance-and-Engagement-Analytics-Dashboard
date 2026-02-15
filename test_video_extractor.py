from data_processing.video_extractor import get_channel_videos

CHANNEL_ID = "UC9pRPRlo6wIOakEOi_2RWwA"

df = get_channel_videos(CHANNEL_ID)

print(df.head())
print("Total videos fetched:", len(df))
print("CSV saved at: data/video_data.csv")
