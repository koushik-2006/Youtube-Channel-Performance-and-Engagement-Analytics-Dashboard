import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render_views_over_time(df):
    """
    Render a line chart of views over time (Published Date)
    """
    if df.empty:
        return None
        
    df = df.sort_values("Published Date")
    
    fig = px.line(
        df, 
        x="Published Date", 
        y="Views", 
        title="Video Views Over Time",
        markers=True,
        template="plotly_white"
    )
    
    fig.update_layout(
        xaxis_title="Date Published",
        yaxis_title="Views",
        hovermode="x unified"
    )
    
    return fig

def render_engagement_metrics(df):
    """
    Render a scatter plot of Views vs Likes
    """
    if df.empty:
        return None
        
    fig = px.scatter(
        df,
        x="Views",
        y="Likes",
        size="Comments",
        hover_name="Title",
        title="Engagement: Views vs Likes (Size = Comments)",
        template="plotly_white",
        color_discrete_sequence=["#FF0000"] # YouTube Red
    )
    
    return fig

def render_video_duration_dist(df):
    """
    Render a histogram of video durations
    """
    if df.empty:
        return None
        
    # Convert seconds to minutes for better readability
    df["Duration (min)"] = df["Duration (seconds)"] / 60
    
    fig = px.histogram(
        df,
        x="Duration (min)",
        nbins=20,
        title="Video Duration Distribution",
        template="plotly_white",
        color_discrete_sequence=["#282828"]
    )
    
    fig.update_layout(
        xaxis_title="Duration (minutes)",
        yaxis_title="Count"
    )
    
    return fig

def render_top_videos(df, metric="Views", top_n=10):
    """
    Render a bar chart of top N videos by a specific metric
    """
    if df.empty:
        return None
        
    top_videos = df.sort_values(metric, ascending=False).head(top_n)
    
    fig = px.bar(
        top_videos,
        x=metric,
        y="Title",
        orientation="h",
        title=f"Top {top_n} Videos by {metric}",
        template="plotly_white",
        color=metric,
        color_continuous_scale="Viridis"
    )
    
    fig.update_layout(
        yaxis={'categoryorder':'total ascending'}
    )
    
    return fig
