import streamlit as st
import pandas as pd
import re
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.youtube_api import get_channel_details
from data_processing.data_insertion import store_channel_data
from app.utils import get_stored_channels, get_channel_data_from_db, get_videos_dataframe
from app.charts import (
    render_views_over_time, 
    render_video_duration_dist, 
    render_engagement_metrics,
    render_top_videos,
    render_video_distribution_pie,
    render_upload_frequency_heatmap,
    render_view_count_distribution,
    render_metrics_over_time,
    render_engagement_funnel
)
from app.analytics_queries import (
    get_top_10_videos,
    get_avg_duration,
    get_engagement_rate_videos,
    get_posting_frequency
)
from data_processing.metrics import (
    get_channel_metrics,
    get_optimal_posting_times,
    enhance_video_dataframe
)
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="YouTube Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
    }
    .main-header p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.9;
    }
    .info-box {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        text-align: center;
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
        margin: 0.5rem 0;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #6c757d;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .channel-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .channel-name {
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
    }
    </style>
""", unsafe_allow_html=True)

# Helper functions
def validate_channel_id(channel_id):
    if not channel_id:
        return False, "Channel ID cannot be empty"
    channel_id = channel_id.strip()
    pattern = r'^UC[\w-]{22}$'
    if re.match(pattern, channel_id):
        return True, "Valid format"
    else:
        return False, "Invalid Channel ID format. Channel IDs should start with 'UC' and be 24 characters long."

def format_number(num):
    if num >= 1_000_000_000:
        return f"{num / 1_000_000_000:.2f}B"
    elif num >= 1_000_000:
        return f"{num / 1_000_000:.2f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.2f}K"
    else:
        return str(num)

# Sidebar Navigation
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1384/1384060.png", width=50) # YouTube Icon
    st.title("Navigation")
    page = st.radio("Go to:", ["Home (Fetch Data)", "Dashboard (Analytics)"])
    st.markdown("---")
    st.markdown("### About")
    st.info("This dashboard allows you to fetch YouTube channel data and analyze performance metrics.")

# --- HOME PAGE ---
# --- HOME PAGE ---
if page == "Home (Fetch Data)":
    # Header Section
    st.markdown("""
        <div class="main-header">
            <h1>📊 YouTube Analytics Dashboard</h1>
            <p>Unlock insights from any YouTube channel with ease</p>
        </div>
    """, unsafe_allow_html=True)

    # Instructions Section
    st.markdown("""
        <div class="info-box">
            <h3>🚀 Getting Started</h3>
            <p><strong>How to use this dashboard:</strong></p>
            <ol>
                <li>Find the YouTube Channel ID (e.g., from channel URL)</li>
                <li>Enter the Channel ID below</li>
                <li>Fetch data and <strong>Save to Database</strong> for detailed analysis</li>
            </ol>
        </div>
    """, unsafe_allow_html=True)

    # Input Section
    st.markdown("### 🔍 Enter Channel Details")
    col1, col2 = st.columns([3, 1])

    with col1:
        channel_id_input = st.text_input(
            "YouTube Channel ID",
            placeholder="e.g., UC_x5XG1OV2P6uZZ5FSM9Ttw",
            help="Enter the unique YouTube Channel ID (starts with 'UC')"
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        fetch_button = st.button("🚀 Fetch Channel Data", use_container_width=True)

    # Session State for fetched data
    if 'fetched_data' not in st.session_state:
        st.session_state.fetched_data = None

    if fetch_button:
        is_valid, message = validate_channel_id(channel_id_input)
        
        if not is_valid:
            st.error(f"❌ {message}")
        else:
            with st.spinner("🔄 Fetching channel data... Please wait."):
                data = get_channel_details(channel_id_input)
            
            if data:
                st.session_state.fetched_data = data
                st.success("✅ Channel data fetched successfully!")
            else:
                st.error("❌ Failed to fetch channel data. Please check the Channel ID.")

    # Display Fetched Data
    if st.session_state.fetched_data:
        data = st.session_state.fetched_data
        
        # Channel Header Card
        st.markdown(f"""
            <div class="channel-header">
                <h2 class="channel-name">📺 {data['Channel Name']}</h2>
            </div>
        """, unsafe_allow_html=True)
        
        # Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Subscribers", format_number(data['Subscribers']), f"{data['Subscribers']:,}")
        with col2:
            st.metric("Total Views", format_number(data['Total Views']), f"{data['Total Views']:,}")
        with col3:
            st.metric("Total Videos", format_number(data['Total Videos']), f"{data['Total Videos']:,}")

        # Save to DB Button
        st.markdown("---")
        st.markdown("### 💾 Save to Database")
        st.markdown("Store this channel's data to perform detailed analytics.")
        
        if st.button("📥 Process & Store Data", type="primary"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # Step 1: Initialization
                status_text.text("⏳ Initializing storage process...")
                progress_bar.progress(10)
                
                cid = channel_id_input if channel_id_input else data.get('channel_id', '') # Fallback? we don't have id in data dict usually, rely on input
                # Actually get_channel_details doesn't return ID in the dict, so we must rely on input
                
                if cid:
                    # Step 2: Call the orchestrator
                    status_text.text(f"📥 Fetching videos and storing data for '{data['Channel Name']}'...")
                    progress_bar.progress(30)
                    
                    # Store data
                    result = store_channel_data(cid)
                    
                    progress_bar.progress(90)
                    
                    if result["status"] == "success":
                        progress_bar.progress(100)
                        status_text.text("✅ Complete!")
                        st.success(f"""
                            **Success!** 
                            - **Channel:** {result['channel_name']}
                            - **Videos Processed:** {result['videos_processed']}
                            - **Status:** Data securely stored in database.
                        """)
                        st.balloons()
                    else:
                        status_text.text("❌ Error")
                        st.error(f"Failed to store data: {result['message']}")
                else:
                    st.error("⚠️ Channel ID is missing. Please fetch again.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

    # Recently Analyzed Channels
    st.markdown("---")
    st.markdown("### 🕒 Recently Saved Channels")
    recent_channels = get_stored_channels()
    if recent_channels:
        # Show last 5
        for ch in recent_channels[-5:]:
             st.markdown(f"- **{ch['name']}** ({ch['total_videos']} videos)")
    else:
        st.info("No channels saved yet.")

# --- DASHBOARD PAGE ---
elif page == "Dashboard (Analytics)":
    st.title("📈 Analytics Dashboard")
    
    # 1. Select Channel
    stored_channels = get_stored_channels()
    
    if not stored_channels:
        st.warning("⚠️ No channels found in database. Go to 'Home' to fetch and save some channels first.")
    else:
        # Create a mapping for dropdown
        channel_options = {f"{c['name']} ({c['id']})": c['id'] for c in stored_channels}
        
        selected_options = st.multiselect(
            "Select Channel(s) to Analyze", 
            list(channel_options.keys()), 
            default=[list(channel_options.keys())[0]] if channel_options else None
        )
        
        selected_channel_ids = [channel_options[opt] for opt in selected_options]
        
        if not selected_channel_ids:
            st.warning("Please select at least one channel to view analytics.")
        else:
            # 2. Load Channel Data
            all_channel_data = []
            all_video_dfs = []
            
            for cid in selected_channel_ids:
                c_data = get_channel_data_from_db(cid)
                v_df = get_videos_dataframe(cid)
                
                if c_data:
                    c_data['Channel ID'] = cid
                    all_channel_data.append(c_data)
                
                if not v_df.empty:
                    v_df['Channel ID'] = cid
                    v_df['Channel Name'] = c_data['Channel Name'] if c_data else "Unknown"
                    all_video_dfs.append(v_df)
            
            if all_channel_data:
                # Aggregate/Combine Data
                video_df = pd.concat(all_video_dfs, ignore_index=True) if all_video_dfs else pd.DataFrame()
                
                # --- Date filtering ---
                st.markdown("### 📅 Filter Data by Date Range")
                
                if not video_df.empty:
                    video_df['Published Date'] = pd.to_datetime(video_df['Published Date'])
                    min_date = video_df['Published Date'].min().date()
                    max_date = video_df['Published Date'].max().date()
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        start_date = st.date_input("Start Date", min_date, min_value=min_date, max_value=max_date)
                    with col2:
                        end_date = st.date_input("End Date", max_date, min_value=min_date, max_value=max_date)
                        
                    # Apply filter
                    mask = (video_df['Published Date'].dt.date >= start_date) & (video_df['Published Date'].dt.date <= end_date)
                    video_df = video_df.loc[mask]

                # Calculate Metrics (For the first selected channel to show overview, or an aggregate)
                # We'll show aggregate metrics for the selection
                total_subs = sum(c['Subscribers'] for c in all_channel_data)
                total_views = sum(c['Total Views'] for c in all_channel_data)
                total_videos = sum(c['Total Videos'] for c in all_channel_data)
                
                enhanced_df = enhance_video_dataframe(video_df)
                
                # We'll use the first channel's specific properties for optimal posting to keep it simple,
                # or compute across all if multiselected. enhance_video_dataframe works on the whole df.
                best_day, best_hour = get_optimal_posting_times(enhanced_df)
                
                # Calculate aggregated avg duration
                avg_duration = enhanced_df['Duration (seconds)'].mean() if not enhanced_df.empty else 0
                avg_duration_formatted = f"{avg_duration:.2f}"

                # Display Key Metrics
                st.markdown("### 🔑 Aggregate Metrics")
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Total Subscribers", format_number(total_subs))
                col2.metric("Total Views", format_number(total_views))
                col3.metric("Total Video Count", format_number(total_videos))
                col4.metric("Avg Duration (s)", avg_duration_formatted)
                
                col1, col2, col3, col4 = st.columns(4)
                avg_views_per_video = video_df['Views'].mean() if not video_df.empty else 0
                views_per_sub = total_views / total_subs if total_subs > 0 else 0
                col1.metric("Avg Views/Video", format_number(avg_views_per_video))
                col2.metric("Views per Sub", f"{views_per_sub:.2f}")
                col3.metric("Optimal Day", best_day)
                col4.metric("Optimal Hour", f"{best_hour}:00" if best_hour != "N/A" else "N/A")

                st.markdown("---")
                
                # 3. Charts
                if not video_df.empty:
                    tab1, tab2, tab3, tab4 = st.tabs(["🚀 Overview", "📊 Engagement", "⏱️ Content Strategy", "🏆 Top Content"])
                    
                    with tab1:
                        st.header("Views Over Time")
                        st.plotly_chart(render_views_over_time(video_df), use_container_width=True)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.header("Upload Year Distribution")
                            st.plotly_chart(render_video_distribution_pie(video_df), use_container_width=True)
                        with col2:
                            st.header("View Count Distribution")
                            st.plotly_chart(render_view_count_distribution(video_df), use_container_width=True)
                        
                    with tab2:
                        st.header("Metrics Comparison Over Time")
                        st.plotly_chart(render_metrics_over_time(video_df), use_container_width=True)

                        st.header("Engagement Analysis")
                        st.plotly_chart(render_engagement_metrics(video_df), use_container_width=True)
                        
                        st.header("Engagement Funnel")
                        st.plotly_chart(render_engagement_funnel(video_df), use_container_width=True)
                        
                        st.header("Engagement Rate Distribution")
                        if 'Engagement Rate (%)' in enhanced_df.columns:
                            fig_eng = px.histogram(enhanced_df, x="Engagement Rate (%)", nbins=20, title="Distribution of Engagement Rates")
                            st.plotly_chart(fig_eng, use_container_width=True)
                        
                    with tab3:
                        st.header("Video Upload Frequency")
                        st.plotly_chart(render_upload_frequency_heatmap(video_df), use_container_width=True)

                        st.header("Video Duration Distribution")
                        st.plotly_chart(render_video_duration_dist(video_df), use_container_width=True)
                        
                        st.header("Best Posting Times")
                        st.info(f"Based on your data, the best time to post is on **{best_day}** around **{best_hour}:00**.")
                        
                    with tab4:
                        st.header("Top 10 Most Viewed Videos")
                        st.plotly_chart(render_top_videos(video_df, metric="Views", top_n=10), use_container_width=True)

                        st.header("Highest Engagement Videos")
                        # Recalculate top engagement based on current filtered df
                        top_eng_videos = enhanced_df.sort_values(by="Engagement Rate (%)", ascending=False).head(10)
                        st.plotly_chart(render_top_videos(top_eng_videos, metric="Engagement Rate (%)", top_n=10), use_container_width=True)

                else:
                    st.info("No video data available for the selected parameters.")
            else:
                st.error("Could not load data for the selected channel(s).")
