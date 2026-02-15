import streamlit as st
import pandas as pd
import re
from youtube_api import get_channel_details

# Page configuration
st.set_page_config(
    page_title="YouTube Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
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
    .info-box h3 {
        color: #667eea;
        margin-top: 0;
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
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        font-size: 1rem;
        font-weight: 600;
        border-radius: 5px;
        width: 100%;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    </style>
""", unsafe_allow_html=True)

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
            <li>Find the YouTube Channel ID you want to analyze</li>
            <li>Enter the Channel ID in the input field below</li>
            <li>Click the "Fetch Channel Data" button</li>
            <li>View comprehensive channel metrics and insights</li>
        </ol>
        <p><strong>💡 How to find a Channel ID:</strong></p>
        <ul>
            <li>Go to the YouTube channel page</li>
            <li>Look at the URL - it usually contains the Channel ID after "/channel/"</li>
            <li>Example: youtube.com/channel/<code>UC_x5XG1OV2P6uZZ5FSM9Ttw</code></li>
        </ul>
    </div>
""", unsafe_allow_html=True)


def validate_channel_id(channel_id):
    """
    Validate YouTube Channel ID format
    Channel IDs typically start with 'UC' and are 24 characters long
    """
    if not channel_id:
        return False, "Channel ID cannot be empty"
    
    # Remove whitespace
    channel_id = channel_id.strip()
    
    # Check if it's a valid Channel ID format
    # YouTube Channel IDs are typically 24 characters and start with 'UC'
    pattern = r'^UC[\w-]{22}$'
    
    if re.match(pattern, channel_id):
        return True, "Valid format"
    else:
        return False, "Invalid Channel ID format. Channel IDs should start with 'UC' and be 24 characters long."


def format_number(num):
    """
    Format large numbers with K, M, B suffixes
    """
    if num >= 1_000_000_000:
        return f"{num / 1_000_000_000:.2f}B"
    elif num >= 1_000_000:
        return f"{num / 1_000_000:.2f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.2f}K"
    else:
        return str(num)


# Input Section
st.markdown("### 🔍 Enter Channel Details")

col1, col2 = st.columns([3, 1])

with col1:
    channel_id = st.text_input(
        "YouTube Channel ID",
        placeholder="e.g., UC_x5XG1OV2P6uZZ5FSM9Ttw",
        help="Enter the unique YouTube Channel ID (starts with 'UC')"
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)  # Spacer for alignment
    fetch_button = st.button("🚀 Fetch Channel Data", use_container_width=True)

# Validation and Data Fetching
if fetch_button:
    # Validate input
    is_valid, message = validate_channel_id(channel_id)
    
    if not is_valid:
        st.error(f"❌ {message}")
    else:
        # Show loading spinner
        with st.spinner("🔄 Fetching channel data... Please wait."):
            data = get_channel_details(channel_id)
        
        if data:
            st.success("✅ Channel data fetched successfully!")
            
            # Channel Header Card
            st.markdown(f"""
                <div class="channel-header">
                    <h2 class="channel-name">📺 {data['Channel Name']}</h2>
                </div>
            """, unsafe_allow_html=True)
            
            # Metrics Section
            st.markdown("### 📈 Channel Metrics")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">👥 Subscribers</div>
                        <div class="metric-value">{format_number(data['Subscribers'])}</div>
                        <div style="font-size: 0.8rem; color: #6c757d;">{data['Subscribers']:,} total</div>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">👁️ Total Views</div>
                        <div class="metric-value">{format_number(data['Total Views'])}</div>
                        <div style="font-size: 0.8rem; color: #6c757d;">{data['Total Views']:,} views</div>
                    </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-label">🎬 Total Videos</div>
                        <div class="metric-value">{format_number(data['Total Videos'])}</div>
                        <div style="font-size: 0.8rem; color: #6c757d;">{data['Total Videos']:,} uploads</div>
                    </div>
                """, unsafe_allow_html=True)
            
            # Additional Metrics
            st.markdown("---")
            st.markdown("### 📊 Detailed Statistics")
            
            # Create DataFrame for detailed view
            df = pd.DataFrame([data])
            
            # Display as styled table
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )
            
            # Save data
            try:
                df.to_csv("data/channel_data.csv", index=False)
                st.info("💾 Data saved to `data/channel_data.csv`")
            except Exception as e:
                st.warning(f"⚠️ Could not save data: {str(e)}")
            
            # Download button
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Data as CSV",
                data=csv,
                file_name=f"{data['Channel Name']}_analytics.csv",
                mime="text/csv",
                use_container_width=True
            )
        else:
            st.error("❌ Failed to fetch channel data. Please check the Channel ID and try again.")
            st.info("💡 Make sure the Channel ID is correct and the channel exists on YouTube.")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #6c757d; padding: 2rem 0;">
        <p>Built with ❤️ using Streamlit and YouTube Data API v3</p>
    </div>
""", unsafe_allow_html=True)