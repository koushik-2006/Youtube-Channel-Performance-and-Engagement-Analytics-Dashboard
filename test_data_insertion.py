from database.init_db import init_database
from data_processing.data_insertion import store_channel_data
from database.db_connection import SessionLocal
from database.models import Channel, Video
import time

# 1. Initialize Database
print("Initializing database...")
init_database()

# 2. Test with Multiple Channels
# Included some popular channels for testing
CHANNEL_IDS = [
    "UC9pRPRlo6wIOakEOi_2RWwA", # Example from previous test
    "UC_x5XG1OV2P6uZZ5FSM9Ttw", # Google Developers
    "UC29ju8bIPH5as8OGnQzwJyA"  # Traversy Media (Tech/Coding)
]

print(f"\n--- Testing Insertion for {len(CHANNEL_IDS)} Channels ---")

for channel_id in CHANNEL_IDS:
    print(f"\nProcessing Channel ID: {channel_id}")
    store_channel_data(channel_id)
    # Be nice to the API
    time.sleep(1) 

# 3. Verify Data
print("\n--- Verifying Data in Database ---")
db = SessionLocal()
try:
    total_channels = db.query(Channel).count()
    total_videos = db.query(Video).count()
    
    print(f"Total Channels in DB: {total_channels}")
    print(f"Total Videos in DB: {total_videos}")
    
    for channel_id in CHANNEL_IDS:
        channel = db.query(Channel).filter(Channel.channel_id == channel_id).first()
        if channel:
            vid_count = db.query(Video).filter(Video.channel_id == channel_id).count()
            print(f"✅ Channel '{channel.channel_name}' -> {vid_count} videos stored.")
        else:
            print(f"❌ Channel ID {channel_id} NOT found.")

    # Test Idempotency (Run again for first channel)
    print("\n--- Testing Idempotency (Re-running first channel) ---")
    first_id = CHANNEL_IDS[0]
    store_channel_data(first_id)
    
    count_after = db.query(Video).filter(Video.channel_id == first_id).count()
    print(f"Video count after re-run: {count_after} (Should be same as before or slightly higher if new videos published)")

except Exception as e:
    print(f"❌ Error verifying data: {e}")
finally:
    db.close()
