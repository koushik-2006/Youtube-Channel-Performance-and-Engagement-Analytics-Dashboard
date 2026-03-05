import streamlit as st
import pandas as pd
import json
import io
import re
import sys
import os
from datetime import datetime

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.youtube_api import get_channel_details
from data_processing.data_insertion import store_channel_data
from app.utils import get_stored_channels, get_channel_data_from_db, get_videos_dataframe, get_database_averages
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
    get_posting_frequency,
    get_leaderboard_stats
)
from data_processing.metrics import (
    get_channel_metrics,
    get_optimal_posting_times,
    enhance_video_dataframe
)
from app.reporting import generate_excel_report, generate_pdf_report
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
    page = st.radio("Go to:", ["Home (Fetch Data)", "Dashboard (Analytics)", "Help & FAQ"])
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
            help="Enter the 24-character unique YouTube Channel ID starting with 'UC'"
        )

    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        fetch_button = st.button("🚀 Fetch Data", use_container_width=True, help="Retrieve channel metadata from YouTube API")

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
        
        if st.button("📥 Process & Store Data", type="primary", use_container_width=True):
            with st.status("🛠️ Processing Data...", expanded=True) as status:
                try:
                    cid = channel_id_input.strip()
                    
                    status.write("🔍 Extracting channel metadata...")
                    result = store_channel_data(cid)
                    
                    if result["status"] == "success":
                        status.update(label="✅ Data Processing Complete!", state="complete", expanded=False)
                        st.success(f"**{result['channel_name']}** data stored successfully!")
                        st.balloons()
                    else:
                        status.update(label="❌ Processing Failed", state="error")
                        st.error(result["message"])
                except Exception as e:
                    status.update(label="‼️ Unexpected Error", state="error")
                    st.error(f"Error: {e}")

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
        
        # Initialize filter state
        if 'filter_search' not in st.session_state: st.session_state.filter_search = ""
        if 'filter_views' not in st.session_state: st.session_state.filter_views = (0, 10000000)
        if 'filter_engagement' not in st.session_state: st.session_state.filter_engagement = (0.0, 100.0)
        if 'filter_duration' not in st.session_state: st.session_state.filter_duration = ["Short (<1m)", "Medium (1-10m)", "Long (>10m)"]

        if not selected_channel_ids:
            st.warning("Please select at least one channel to view analytics.")
        else:
            # Task 14: Search and Filter Section
            with st.expander("🔍 Advanced Search & Filters", expanded=False):
                col1, col2 = st.columns(2)
                with col1:
                    st.session_state.filter_search = st.text_input("Search Videos (Title/Description)", value=st.session_state.filter_search, placeholder="Enter keyword...")
                with col2:
                    if st.button("🔄 Clear Filters"):
                        st.session_state.filter_search = ""
                        st.session_state.filter_views = (0, 10000000)
                        st.session_state.filter_engagement = (0.0, 100.0)
                        st.session_state.filter_duration = ["Short (<1m)", "Medium (1-10m)", "Long (>10m)"]
                        st.rerun()

                c1, c2, c3 = st.columns(3)
                with c1:
                    st.session_state.filter_views = st.slider("View Count Range", 0, 10000000, st.session_state.filter_views, step=1000)
                with c2:
                    st.session_state.filter_engagement = st.slider("Engagement Rate (%)", 0.0, 100.0, st.session_state.filter_engagement)
                with c3:
                    st.session_state.filter_duration = st.multiselect("Duration Category", ["Short (<1m)", "Medium (1-10m)", "Long (>10m)"], default=st.session_state.filter_duration)

            # 2. Load Channel Data
            all_channel_data = []
            all_video_dfs = []
            
            for cid in selected_channel_ids:
                c_data = get_channel_data_from_db(cid)
                # Use SQL search filter
                v_df = get_videos_dataframe(cid, search_term=st.session_state.filter_search)
                
                if c_data:
                    c_data['Channel ID'] = cid
                    all_channel_data.append(c_data)
                
                if not v_df.empty:
                    v_df['Channel ID'] = cid
                    v_df['Channel Name'] = c_data['Channel Name'] if c_data else "Unknown"
                    all_video_dfs.append(v_df)
            
            if all_channel_data:
                # Combine and Apply Visual Filters
                video_df = pd.concat(all_video_dfs, ignore_index=True) if all_video_dfs else pd.DataFrame()
                
                if not video_df.empty:
                    video_df = enhance_video_dataframe(video_df)
                    # Apply Client side filters
                    video_df = video_df[
                        (video_df['Views'] >= st.session_state.filter_views[0]) & 
                        (video_df['Views'] <= st.session_state.filter_views[1]) &
                        (video_df['Engagement Rate (%)'] >= st.session_state.filter_engagement[0]) &
                        (video_df['Engagement Rate (%)'] <= st.session_state.filter_engagement[1]) &
                        (video_df['Duration Category'].isin(st.session_state.filter_duration))
                    ]
                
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
                col1.metric("Total Subscribers", format_number(total_subs), help="Combined subscriber count of selected channels")
                col2.metric("Total Views", format_number(total_views), help="Lifetime views across all selected channels")
                col3.metric("Total Videos", format_number(total_videos), help="Total number of videos uploaded")
                col4.metric("Avg Duration (s)", avg_duration_formatted, help="Average video length in seconds")
                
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
                    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
                        "🚀 Overview", "📊 Engagement", "⏱️ Content Strategy", 
                        "🏆 Top Content", "🆚 Comparison", "📈 Leaderboard", "📋 Reporting"
                    ])
                    
                    with tab1:
                        # Video Search Data Table
                        st.header("🔍 Filtered Video Results")
                        st.dataframe(video_df.drop(columns=['Thumbnail']) if 'Thumbnail' in video_df.columns else video_df, use_container_width=True)
                        csv = video_df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Export Results as CSV", data=csv, file_name="youtube_analytics_filtered.csv", mime="text/csv")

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

                    with tab5:
                        st.header("🆚 Side-by-Side Comparison")
                        if len(all_channel_data) >= 2:
                            comp_data = []
                            for c in all_channel_data:
                                comp_data.append({
                                    "Channel": c['Channel Name'],
                                    "Subs": c['Subscribers'],
                                    "Total Views": c['Total Views'],
                                    "Videos": c['Total Videos'],
                                    "Avg Eng Rate (%)": round(video_df[video_df['Channel Name'] == c['Channel Name']]['Engagement Rate (%)'].mean(), 2) if not video_df.empty else 0
                                })
                            st.table(pd.DataFrame(comp_data))

                            st.header("Trend Comparison")
                            fig_trend = px.line(video_df, x="Published Date", y="Views", color="Channel Name", title="Comparative View Trends")
                            st.plotly_chart(fig_trend, use_container_width=True)
                            
                            st.header("📊 Benchmark Analysis")
                            db_avgs = get_database_averages()
                            if db_avgs:
                                b_col1, b_col2, b_col3 = st.columns(3)
                                b_col1.metric("DB Avg Subs", format_number(db_avgs["Avg Subscribers"]))
                                b_col2.metric("DB Avg Views", format_number(db_avgs["Avg Total Views"]))
                                b_col3.metric("DB Avg Views/Video", format_number(db_avgs["Avg Views per Video"]))
                                
                                for c in all_channel_data:
                                    st.subheader(f"Performance: {c['Channel Name']}")
                                    view_diff = c['Total Views'] - db_avgs["Avg Total Views"]
                                    st.write(f"Views vs Benchmark: {'🟢 Above' if view_diff > 0 else '🔴 Below'} average by {format_number(abs(view_diff))}")
                        else:
                            st.info("Select 2 or more channels to view comparison.")

                    with tab6:
                        st.header("🏆 Channel Leaderboard")
                        leaderboard_df = get_leaderboard_stats()
                        if not leaderboard_df.empty:
                            sort_by = st.selectbox("Rank By:", ["Subscribers", "Total Views", "Avg Engagement Rate (%)"])
                            sorted_leaderboard = leaderboard_df.sort_values(by=sort_by, ascending=False).reset_index(drop=True)
                            st.dataframe(sorted_leaderboard, use_container_width=True)
                        else:
                            st.info("No data for leaderboard.")

                    with tab7:
                        st.header("📋 Custom Report Builder")
                        st.write("Configure and export your custom analytics report.")

                        # Report Template Management
                        if 'saved_templates' not in st.session_state:
                            st.session_state.saved_templates = {}

                        col1, col2 = st.columns(2)
                        with col1:
                            template_name = st.text_input("Template Name", placeholder="e.g., Monthly Recap")
                            if st.button("💾 Save as Template"):
                                if template_name:
                                    st.session_state.saved_templates[template_name] = {
                                        "metrics": st.session_state.report_metrics_sel,
                                        "date": str(datetime.now())
                                    }
                                    st.success(f"Template '{template_name}' saved!")
                                else:
                                    st.error("Please enter a template name.")

                        with col2:
                            if st.session_state.saved_templates:
                                load_template = st.selectbox("Load Template", [""] + list(st.session_state.saved_templates.keys()))
                                if load_template:
                                    st.info(f"Loaded config from '{load_template}'")
                                    # We could force update session state here if interactive widgets were tied to it

                        st.markdown("---")
                        st.subheader("Select Metrics for Report")
                        report_metrics_options = [
                            "Total View Count", "Total Subscribers", "Avg Views per Video", 
                            "Engagement Rate", "Best Posting Day", "Top Video Title"
                        ]
                        
                        # Initialize selection in session state if not present
                        if 'report_metrics_sel' not in st.session_state:
                            st.session_state.report_metrics_sel = report_metrics_options[:3]

                        selected_metrics = st.multiselect(
                            "Metrics to include:", 
                            report_metrics_options, 
                            default=st.session_state.report_metrics_sel,
                            key="report_metrics_sel"
                        )

                        if not selected_metrics:
                            st.warning("Please select at least one metric.")
                        else:
                            # Compile metric values for the report
                            metrics_to_export = {}
                            if "Total View Count" in selected_metrics: metrics_to_export["Total Views"] = format_number(total_views)
                            if "Total Subscribers" in selected_metrics: metrics_to_export["Total Subscribers"] = format_number(total_subs)
                            if "Avg Views per Video" in selected_metrics: metrics_to_export["Avg Views/Video"] = format_number(avg_views_per_video)
                            if "Engagement Rate" in selected_metrics: metrics_to_export["Avg Engagement"] = f"{video_df['Engagement Rate (%)'].mean():.2f}%" if not video_df.empty else "0%"
                            if "Best Posting Day" in selected_metrics: metrics_to_export["Optimal Day"] = best_day
                            
                            st.write("**Preview of Report Metrics:**")
                            st.json(metrics_to_export)

                            st.markdown("### 📥 Download Reports")
                            colA, colB = st.columns(2)
                            
                            with colA:
                                excel_data = generate_excel_report(video_df)
                                st.download_button(
                                    label="📊 Download Excel Report",
                                    data=excel_data,
                                    file_name=f"{all_channel_data[0]['Channel Name'] if all_channel_data else 'Channel'}_Analytics.xlsx",
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                                )
                            
                            with colB:
                                ch_name = all_channel_data[0]['Channel Name'] if all_channel_data else "Multi-Channel"
                                pdf_data = generate_pdf_report(ch_name, metrics_to_export)
                                st.download_button(
                                    label="📄 Download PDF Report",
                                    data=pdf_data,
                                    file_name=f"{ch_name}_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
                                    mime="application/pdf"
                                )

                else:
                    st.info("No video data available for the selected parameters.")
            else:
                st.error("Could not load data for the selected channel(s).")

# --- HELP PAGE ---
elif page == "Help & FAQ":
    st.title("❓ Help & FAQ")
    
    with st.expander("🚀 How to get started?", expanded=True):
        st.write("""
        1. Go to the **Home** page.
        2. Enter a YouTube Channel ID (found in the channel URL or 'About' section).
        3. Click **Fetch Data** to preview the channel.
        4. Click **Process & Store Data** to save it to our database for analysis.
        """)
        
    with st.expander("🔍 Where do I find a Channel ID?"):
        st.write("""
        Modern YouTube handles like `@Google` can be used on some tools, but this dashboard requires the unique ID starting with `UC`.
        You can find it by viewing the page source of a channel or using an online 'YouTube ID Finder'.
        """)
        
    with st.expander("📊 What do the metrics mean?"):
        st.markdown("""
        - **Engagement Rate**: (Likes + Comments) / Views * 100.
        - **Performance Score**: A weighted score giving more value to comments and likes than views.
        - **Optimal Posting Time**: Calculated based on the median views of videos posted at different hours/days.
        """)

    st.info("💡 Tip: Use the 'Dashboard' page to select multiple channels for comparison.")
