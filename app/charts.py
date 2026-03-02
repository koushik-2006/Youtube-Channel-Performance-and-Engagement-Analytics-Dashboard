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

def render_video_distribution_pie(df):
    """
    Render a pie chart showing video distribution by upload year or month.
    """
    if df.empty:
        return None

    # Ensure 'Published Date' is datetime
    if not pd.api.types.is_datetime64_any_dtype(df['Published Date']):
        df['Published Date'] = pd.to_datetime(df['Published Date'])
    
    # Extract year for distribution
    df['Upload Year'] = df['Published Date'].dt.year.astype(str)
    
    # Count videos per year
    year_counts = df['Upload Year'].value_counts().reset_index()
    year_counts.columns = ['Upload Year', 'Count']
    
    fig = px.pie(
        year_counts,
        values='Count',
        names='Upload Year',
        title="Video Upload Distribution by Year",
        template="plotly_white",
        hole=0.3
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig

def render_upload_frequency_heatmap(df):
    """
    Render a heatmap showing video upload frequency across days of the week and months.
    """
    if df.empty:
        return None

    if not pd.api.types.is_datetime64_any_dtype(df['Published Date']):
        df['Published Date'] = pd.to_datetime(df['Published Date'])

    df['Day of Week'] = df['Published Date'].dt.day_name()
    df['Month'] = df['Published Date'].dt.month_name()

    # Define category orders to keep days and months in chronological order
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    months_order = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

    heatmap_data = df.groupby(['Day of Week', 'Month']).size().reset_index(name='Count')
    
    # Pivot for heatmap
    heatmap_matrix = heatmap_data.pivot(index='Day of Week', columns='Month', values='Count').fillna(0)
    
    # Reindex to force order, dropping any missing rows/cols gracefully by maintaining the index template
    heatmap_matrix = heatmap_matrix.reindex(index=days_order)
    # Reindex columns based on the intersection of what we ordered and what exists
    existing_months = [m for m in months_order if m in heatmap_matrix.columns]
    heatmap_matrix = heatmap_matrix[existing_months]

    fig = px.imshow(
        heatmap_matrix,
        labels=dict(x="Month", y="Day of Week", color="Uploads"),
        x=heatmap_matrix.columns,
        y=heatmap_matrix.index,
        title="Upload Frequency Heatmap",
        template="plotly_white",
        color_continuous_scale="Blues",
        aspect="auto"
    )
    
    return fig

def render_view_count_distribution(df):
    """
    Render a histogram displaying view count distribution.
    """
    if df.empty:
        return None

    fig = px.histogram(
        df,
        x="Views",
        nbins=30,
        title="View Count Distribution",
        template="plotly_white",
        color_discrete_sequence=["#2ca02c"],
        log_y=True # Use log scale for Y as views can be highly skewed
    )
    
    fig.update_layout(
        xaxis_title="Views",
        yaxis_title="Frequency (Log Scale)"
    )
    
    return fig

def render_metrics_over_time(df):
    """
    Render a multi-line chart comparing engagement metrics (views, likes, comments) over time.
    """
    if df.empty:
        return None

    df = df.sort_values("Published Date")
    
    # We could plot all 3, but views will dwarf likes/comments. Let's melt and use log_y or secondary y
    melted_df = df.melt(id_vars=["Published Date", "Title", "Channel Name"] if "Channel Name" in df.columns else ["Published Date", "Title"], value_vars=["Views", "Likes", "Comments"],
                        var_name="Metric", value_name="Count")
    
    color_col = "Channel Name" if "Channel Name" in df.columns else "Metric"
    title_suffix = " (Colored by Channel)" if "Channel Name" in df.columns else " (Colored by Metric)"

    fig = px.line(
        melted_df,
        x="Published Date",
        y="Count",
        color="Metric",
        title="Engagement Metrics Over Time",
        template="plotly_white",
        hover_name="Title",
        log_y=True # Log scale because Views vs Comments magnitude difference
    )
    
    fig.update_layout(
        xaxis_title="Date Published",
        yaxis_title="Count (Log Scale)",
        hovermode="x unified"
    )
    return fig

def render_engagement_funnel(df):
    """
    Render a funnel chart showing content performance drop-off from views to likes to comments.
    """
    if df.empty:
        return None

    # Calculate total sums for the funnel
    total_views = df['Views'].sum()
    total_likes = df['Likes'].sum()
    total_comments = df['Comments'].sum()
    
    funnel_data = pd.DataFrame([
        dict(Stage="Views", Count=total_views),
        dict(Stage="Likes", Count=total_likes),
        dict(Stage="Comments", Count=total_comments)
    ])
    
    fig = px.funnel(
        funnel_data,
        x='Count',
        y='Stage',
        title="Overall Engagement Funnel (Views → Likes → Comments)",
        template="plotly_white"
    )
    
    return fig
