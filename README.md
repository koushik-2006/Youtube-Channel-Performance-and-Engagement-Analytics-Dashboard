# 📊 YouTube Channel Performance & Engagement Dashboard

A professional analytics dashboard for YouTube creators and researchers, built with **Python**, **Streamlit**, and **SQLAlchemy**. This tool allows you to fetch, store, and analyze channel performance metrics, comparative trends, and content engagement.

---

## 🚀 Features

### 🔍 Search & Data Exploration
- **SQL-Powered Search**: Filter thousands of videos by title or description via SQL `ILIKE`.
- **Advanced Dynamic Filters**: Narrow down results by viewership, engagement rate, and video duration.
- **Export Capabilities**: Download filtered datasets as **CSV** or **Excel** (.xlsx).

### 🆚 Competitive Analytics
- **Side-by-Side Comparison**: Compare multiple channels across key performance indicators.
- **Benchmark Analysis**: See how your channel stacks up against database-wide averages.
- **🏆 Global Leaderboard**: Real-time ranking of all stored channels by subscribers, views, or engagement.

### 📋 Professional Reporting
- **Custom Report Builder**: Select specific metrics and charts to include in your reports.
- **PDF Export**: Generate branded summary reports with timestamps and executive insights.
- **Report Templates**: Save your preferred configurations for one-click reporting.

### ⚡ Performance & Reliability
- **Streamlit Caching**: Optimized data loading using `@st.cache_data`.
- **Robust Error Handling**: Comprehensive validation for API quotas and database transactions.
- **Database Optimization**: Indexed SQL queries and connection pooling for high-speed analysis.

---

## 🛠️ Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io/)
- **Data Processing**: [Pandas](https://pandas.pydata.org/), [NumPy](https://numpy.org/)
- **Database**: [SQLAlchemy 2.0](https://www.sqlalchemy.org/), [SQLite](https://www.sqlite.org/)
- **Visualization**: [Plotly](https://plotly.com/)
- **API**: [YouTube Data API v3](https://developers.google.com/youtube/v3)

---

## ⚙️ Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd YoutubeDashboard
   ```

2. **Create a Virtual Environment:**
   ```bash
   python -m venv venv
   venv\\Scripts\\activate  # Windows
   # source venv/bin/activate  # Mac/Linux
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration:**
   Create a `.env` file in the root directory:
   ```env
   YOUTUBE_API_KEY=your_api_key_here
   ```

5. **Initialize Database:**
   ```bash
   python database/init_db.py
   ```

6. **Run the Application:**
   ```bash
   streamlit run app/main.py
   ```

---

## ✅ Project Milestones

- [x] **Milestone 1**: Database schema design & basic UI.
- [x] **Milestone 2**: API integration & Data extraction.
- [x] **Milestone 3**: Advanced Search, Filtering, and Comparative Analytics.
- [x] **Milestone 4**: Reporting, Optimization, and UX Enhancements.
