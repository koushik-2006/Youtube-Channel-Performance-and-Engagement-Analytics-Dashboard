import os
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from dotenv import load_dotenv
from datetime import datetime

# Load API key from .env
load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")


def get_youtube_client():
    """
    Creates and returns a YouTube API client with proper error handling
    
    Returns:
        Resource: YouTube API client object
        
    Raises:
        ValueError: If API key is not found in environment variables
    """
    if not API_KEY:
        raise ValueError(
            "API key not found. Please check your .env file and ensure "
            "YOUTUBE_API_KEY is set correctly."
        )

    try:
        return build(
            serviceName="youtube",
            version="v3",
            developerKey=API_KEY
        )
    except Exception as e:
        raise Exception(f"Failed to create YouTube client: {str(e)}")


def get_channel_details(channel_id):
    """
    Fetch comprehensive channel details using YouTube Data API v3
    
    Args:
        channel_id (str): The unique YouTube Channel ID
        
    Returns:
        dict: Dictionary containing channel information, or None if error occurs
        
    Example:
        >>> get_channel_details("UC_x5XG1OV2P6uZZ5FSM9Ttw")
        {
            'Channel Name': 'Google Developers',
            'Subscribers': 2340000,
            'Total Views': 234000000,
            'Total Videos': 5678,
            'Description': 'Channel description...',
            'Published At': '2007-08-23',
            'Country': 'US',
            'Custom URL': '@googledevelopers'
        }
    """
    try:
        # Get YouTube client
        youtube = get_youtube_client()

        # Make API request
        request = youtube.channels().list(
            part="snippet,statistics,brandingSettings",
            id=channel_id
        )

        response = request.execute()

        # Check if channel exists
        if not response.get("items"):
            print(f"No channel found with ID: {channel_id}")
            return None

        # Extract channel data
        item = response["items"][0]
        snippet = item.get("snippet", {})
        statistics = item.get("statistics", {})
        branding = item.get("brandingSettings", {})

        # Parse and format data
        channel_data = {
            "Channel Name": snippet.get("title", "N/A"),
            "Subscribers": int(statistics.get("subscriberCount", 0)),
            "Total Views": int(statistics.get("viewCount", 0)),
            "Total Videos": int(statistics.get("videoCount", 0)),
            "Description": snippet.get("description", "No description available")[:200] + "...",
            "Published At": format_date(snippet.get("publishedAt", "")),
            "Country": snippet.get("country", "N/A"),
            "Custom URL": snippet.get("customUrl", "N/A")
        }

        return channel_data

    except HttpError as e:
        # Handle YouTube API specific errors
        error_reason = e.error_details[0].get("reason", "unknown") if e.error_details else "unknown"
        
        if e.resp.status == 400:
            print(f"Bad Request: Invalid Channel ID format - {channel_id}")
        elif e.resp.status == 403:
            print("API quota exceeded or invalid API key")
        elif e.resp.status == 404:
            print(f"Channel not found: {channel_id}")
        else:
            print(f"YouTube API Error [{e.resp.status}]: {error_reason}")
        
        return None

    except ValueError as e:
        # Handle missing API key
        print(f"Configuration Error: {str(e)}")
        return None

    except Exception as e:
        # Handle any other unexpected errors
        print(f"Unexpected error while fetching channel details: {str(e)}")
        return None


def format_date(date_string):
    """
    Format ISO 8601 date string to readable format
    
    Args:
        date_string (str): ISO 8601 formatted date string
        
    Returns:
        str: Formatted date string (YYYY-MM-DD) or original string if parsing fails
    """
    try:
        if not date_string:
            return "N/A"
        
        # Parse ISO 8601 format
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d")
    
    except Exception:
        return date_string if date_string else "N/A"


def validate_api_key():
    """
    Validate that the API key is present and potentially working
    
    Returns:
        tuple: (bool, str) - (is_valid, message)
    """
    if not API_KEY:
        return False, "API key not found in environment variables"
    
    if len(API_KEY) < 20:
        return False, "API key appears to be invalid (too short)"
    
    try:
        # Try to create a client as a basic validation
        get_youtube_client()
        return True, "API key format is valid"
    except Exception as e:
        return False, f"API key validation failed: {str(e)}"


# Optional: Function to get multiple channels at once
def get_multiple_channels(channel_ids):
    """
    Fetch details for multiple channels in a single API call
    
    Args:
        channel_ids (list): List of YouTube Channel IDs
        
    Returns:
        list: List of channel data dictionaries
    """
    try:
        youtube = get_youtube_client()
        
        # YouTube API allows up to 50 IDs per request
        channel_ids_str = ",".join(channel_ids[:50])
        
        request = youtube.channels().list(
            part="snippet,statistics",
            id=channel_ids_str
        )
        
        response = request.execute()
        
        channels = []
        for item in response.get("items", []):
            snippet = item.get("snippet", {})
            statistics = item.get("statistics", {})
            
            channels.append({
                "Channel Name": snippet.get("title", "N/A"),
                "Subscribers": int(statistics.get("subscriberCount", 0)),
                "Total Views": int(statistics.get("viewCount", 0)),
                "Total Videos": int(statistics.get("videoCount", 0))
            })
        
        return channels
    
    except Exception as e:
        print(f"Error fetching multiple channels: {str(e)}")
        return []