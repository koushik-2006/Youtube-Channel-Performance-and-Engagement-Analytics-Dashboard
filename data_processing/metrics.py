import pandas as pd
from datetime import datetime

def calculate_engagement_rate(views, likes, comments):
    """
    Calculates the engagement rate percentage.
    
    Args:
        views (int): Number of views.
        likes (int): Number of likes.
        comments (int): Number of comments.
        
    Returns:
        float: Calculated engagement rate ((Likes + Comments) / Views) * 100.
    """
    if views == 0:
        return 0.0
    return ((likes + comments) / views) * 100

def get_channel_metrics(channel_data, video_df):
    """
    Calculates aggregated metrics for the channel.
    """
    if video_df.empty:
        return {}

    total_views = channel_data.get("Total Views", 0)
    subscribers = channel_data.get("Subscribers", 0)
    
    # Avoid division by zero
    avg_views_per_video = video_df['Views'].mean() if not video_df.empty else 0
    
    # Subscriber-to-View Ratio (Views / Subscribers) -> How many times subs watched or virality?
    # Or Subscribers / Views. 
    # Let's do Views per Subscriber (Virality/Activity)
    views_per_sub = total_views / subscribers if subscribers > 0 else 0
    
    return {
        "Avg Views per Video": avg_views_per_video,
        "Views per Subscriber": views_per_sub,
    }

def calculate_content_performance_score(row):
    """
    Calculates a custom performance score for a video.
    Formula: (Views * 1) + (Likes * 5) + (Comments * 10)
    Normalized by something? Or just raw score.
    Let's does a raw weighted engagement score.
    """
    return (row['Views'] * 1) + (row['Likes'] * 5) + (row['Comments'] * 10)

def enhance_video_dataframe(video_df):
    """
    Adds derived metrics to the video DataFrame.
    """
    if video_df.empty:
        return video_df
    
    # Engagement Rate (Vectorized)
    video_df['Engagement Rate (%)'] = ((video_df['Likes'] + video_df['Comments']) / video_df['Views'].replace(0, 1)) * 100
    
    # Performance Score (Vectorized: (Views * 1) + (Likes * 5) + (Comments * 10))
    video_df['Performance Score'] = video_df['Views'] + (video_df['Likes'] * 5) + (video_df['Comments'] * 10)
    
    # Date transforms (Vectorized)
    if 'Published Date' in video_df.columns:
        video_df['Published Date'] = pd.to_datetime(video_df['Published Date'])
        video_df['Day of Week'] = video_df['Published Date'].dt.day_name()
        video_df['Hour of Day'] = video_df['Published Date'].dt.hour
        video_df['Month'] = video_df['Published Date'].dt.month_name()
    
    # Content Category (Proxy: Duration)
    # < 60s = Short, > 600s = Long, else Medium
    def categorize_duration(secs):
        if secs < 60: return "Short (<1m)"
        if secs > 600: return "Long (>10m)"
        return "Medium (1-10m)"
    
    video_df['Duration Category'] = video_df['Duration (seconds)'].apply(categorize_duration)
    
    return video_df

def get_optimal_posting_times(video_df):
    """
    Identifies optimal day and hour based on median views.
    """
    if video_df.empty:
        return None, None
    
    video_df = enhance_video_dataframe(video_df)
    
    # Best Day
    day_stats = video_df.groupby('Day of Week')['Views'].median().sort_values(ascending=False)
    best_day = day_stats.index[0] if not day_stats.empty else "N/A"
    
    # Best Hour
    hour_stats = video_df.groupby('Hour of Day')['Views'].median().sort_values(ascending=False)
    best_hour = hour_stats.index[0] if not hour_stats.empty else "N/A"
    
    return best_day, best_hour

def compare_video_to_benchmark(video_row, channel_avg_views, channel_avg_engagement):
    """
    Compares a single video against channel averages.
    """
    views_diff = video_row['Views'] - channel_avg_views
    eng_diff = video_row['Engagement Rate (%)'] - channel_avg_engagement
    
    return {
        "Views vs Avg": views_diff,
        "Engagement vs Avg": eng_diff,
        "Performance": "Above Average" if views_diff > 0 else "Below Average"
    }
