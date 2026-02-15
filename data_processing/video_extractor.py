import pandas as pd
from app.youtube_api import get_youtube_client
import isodate


def get_channel_videos(channel_id):
    youtube = get_youtube_client()

    # STEP 1: Get uploads playlist ID
    channel_request = youtube.channels().list(
        part="contentDetails",
        id=channel_id
    )
    channel_response = channel_request.execute()

    if not channel_response["items"]:
        return pd.DataFrame()

    uploads_playlist_id = (
        channel_response["items"][0]
        ["contentDetails"]["relatedPlaylists"]["uploads"]
    )

    # STEP 2: Get all video IDs with pagination
    video_ids = []
    next_page_token = None

    while True:
        playlist_request = youtube.playlistItems().list(
            part="contentDetails,snippet",
            playlistId=uploads_playlist_id,
            maxResults=50,
            pageToken=next_page_token
        )
        playlist_response = playlist_request.execute()

        for item in playlist_response["items"]:
            video_ids.append(item["contentDetails"]["videoId"])

        next_page_token = playlist_response.get("nextPageToken")
        if not next_page_token:
            break

    # STEP 3: Fetch video details in batches
    video_data = []

    for i in range(0, len(video_ids), 50):
        video_request = youtube.videos().list(
            part="snippet,statistics,contentDetails",
            id=",".join(video_ids[i:i + 50])
        )
        video_response = video_request.execute()

        for video in video_response["items"]:
            snippet = video.get("snippet", {})
            stats = video.get("statistics", {})
            details = video.get("contentDetails", {})

            duration_iso = details.get("duration", "PT0S")
            duration_seconds = int(
                isodate.parse_duration(duration_iso).total_seconds()
            )

            video_data.append({
                "Video ID": video.get("id", ""),
                "Title": snippet.get("title", ""),
                "Description": snippet.get("description", ""),
                "Published Date": snippet.get("publishedAt", ""),
                "Duration (seconds)": duration_seconds,
                "Views": int(stats.get("viewCount", 0)),
                "Likes": int(stats.get("likeCount", 0)),
                "Comments": int(stats.get("commentCount", 0)),
                "Thumbnail URL": snippet.get("thumbnails", {})
                                   .get("high", {})
                                   .get("url", "")
            })

    # STEP 4: Create DataFrame
    df = pd.DataFrame(video_data)

    # STEP 5: Data type conversion
    df["Published Date"] = pd.to_datetime(
        df["Published Date"], errors="coerce"
    )

    # STEP 6: Save CSV
    df.to_csv("data/video_data.csv", index=False)

    return df
