# Project Brief for ChatGPT Report Generation

## How to Use This File
Copy this full document and paste it into ChatGPT. Ask ChatGPT to generate a formal project report (academic or professional format) based only on this content.

---

## 1. Project Title
YouTube Analytics and Engagement Dashboard

## 2. Project Type
Data analytics web application built with Streamlit for YouTube channel performance evaluation and engagement analysis.

## 3. Problem Statement
YouTube creators and analysts need a practical way to:
- Fetch channel and video performance data quickly.
- Compare two channels in one interface.
- Identify high-performing and underperforming content.
- Detect trends in views, engagement, posting patterns, and publishing time.
- Generate downloadable reports for decision-making.

## 4. Project Objective
Build an end-to-end analytics dashboard that:
- Connects to YouTube Data API v3.
- Calculates engagement-focused KPIs from video-level metrics.
- Visualizes insights through interactive charts.
- Supports side-by-side channel comparison.
- Uses AI-style analytics modules (prediction, clustering, anomaly checks, recommendations).
- Exports a PDF report with charts, KPIs, and summary insights.

## 5. Core Features Implemented
- Channel resolution from raw channel ID, @handle, URL, or search term.
- Channel-level metadata retrieval (name, subscribers, total views, video count, description, profile image).
- Video retrieval (up to 50 recent videos per channel).
- Video statistics retrieval (views, likes, comments, duration in seconds).
- Automatic metric computation:
  - like_rate = likes / views
  - comment_rate = comments / views
  - engagement_score = (likes + comments) / views
- Search and filter by title and view range.
- Sorting by views, engagement, likes, comments.
- Top-N selection per channel.
- Comparison mode (main channel vs competitor channel).
- Interactive visual analytics (bar, line, scatter charts).
- Automated insight statements for best video and engagement level.
- Advanced analytics:
  - Monthly posting trend
  - Monthly total views trend
  - Trending video detection
  - Top video gallery with thumbnails and links
  - Growth prediction (simple linear trend from historical views)
  - Engagement segmentation (High/Medium/Low)
  - KMeans clustering on views and engagement score
  - Anomaly detection using z-score on views
  - Title keyword frequency analysis
  - Best day/hour to publish analysis
  - Video duration vs views/engagement analysis
- PDF report generation and download from dashboard.

## 6. Technology Stack
- Python
- Streamlit (dashboard UI)
- Pandas and NumPy (data processing)
- Plotly (interactive visualization)
- Scikit-learn (KMeans clustering)
- Google API Python Client (YouTube Data API v3)
- SQLite (local persistent storage)
- ReportLab + Kaleido (PDF generation with chart images)

## 7. Architecture Overview
### Application Layer
- streamlit_app.py
- Handles UI, user input, data fetch triggers, chart rendering, AI insights, and PDF export.

### Service Layer
- services/youtube_service.py
- Handles YouTube API connection and data retrieval logic.

### Data Layer
- db_manager.py
- Initializes database schema and handles CRUD operations for channels, videos, dashboard states, and snapshots.

### Utility Layer
- utils/metrics.py: engagement metric calculations.
- utils/data_cleaner.py: data cleaning and type consistency.
- utils/advanced_analytics.py: outliers, health score, prediction helpers, content classification, explainability snippets.

## 8. Database Design (SQLite)
Database file: youtube_analytics.db

### channels table
- channel_id (PK)
- channel_name
- description
- subscribers
- total_views
- video_count
- created_at

### videos table
- video_id (PK)
- channel_id (FK -> channels.channel_id)
- title
- published_at
- views
- likes
- comments
- like_rate
- comment_rate
- engagement_score

### dashboard_state table
- id (PK)
- channel_id (FK)
- min_views
- max_views
- sort_order
- top_n
- saved_at

### dashboard_snapshot table
- id (PK)
- state_id (FK -> dashboard_state.id)
- video_id
- title
- views
- likes
- comments
- like_rate
- comment_rate
- engagement_score
- published_at

## 9. Key Analytical Logic
- Engagement score is a normalized metric based on likes and comments per view.
- Trending videos are identified as videos above both average views and average engagement.
- Growth prediction uses a simple linear fit (NumPy polyfit) on chronological view data.
- Segmentation groups content by engagement level thresholds.
- Clustering groups videos by similar views-engagement behavior.
- Anomalies are high-view spikes where z-score > 2.
- Publish-time analysis estimates which day/hour combinations correlate with higher average views.

## 10. User Workflow
1. User enters one channel (or two channels in compare mode).
2. User clicks Fetch and Save Data.
3. Dashboard resolves channel IDs, fetches channel/video stats, computes metrics, and stores results.
4. User explores search/filter/table/charts/advanced insights.
5. User generates and downloads a PDF report.

## 11. Outputs Produced
- Interactive KPI cards and charts.
- Filtered video performance table.
- Channel comparison insights.
- AI-style strategy recommendations per channel.
- Downloadable PDF report including:
  - Channel summaries
  - KPI section
  - Insight text
  - Embedded charts
  - Top videos table

## 12. Project Strengths
- End-to-end pipeline from API ingestion to report export.
- Supports both exploratory analysis and presentation-ready reporting.
- Combines descriptive analytics with basic predictive and clustering methods.
- Good modular separation (UI, API service, DB layer, utils).
- Practical for creators, students, and analytics demonstrations.

## 13. Current Limitations
- Prediction model is simple linear trend (not advanced forecasting).
- Engagement formula does not include watch time, retention, or CTR.
- API quota limits can affect large or repeated data pulls.
- Some charts require optional plotting/image dependencies at runtime.
- Channel search fallback may select nearest result, not always exact intent.

## 14. Suggested Future Enhancements
- Add robust forecasting models (Prophet, ARIMA, or ML regressors).
- Integrate retention, CTR, and audience demographics if available.
- Add sentiment analysis from comments.
- Introduce caching and rate-limit handling for API reliability.
- Add authentication and cloud database for multi-user deployments.
- Expand export options (DOCX/PPT summary, scheduled reports).

## 15. Ready Prompt for ChatGPT
Use the following prompt with this full project brief:

"Create a complete professional project report based on the provided YouTube Analytics and Engagement Dashboard brief. Include:
1. Abstract
2. Introduction
3. Problem Statement
4. Objectives
5. System Architecture
6. Technology Stack
7. Methodology and Analytics Formulas
8. Implementation Details
9. Database Design
10. Features and Screens/Modules
11. Results and Insights
12. Limitations
13. Future Scope
14. Conclusion

Make the report clear, formal, and suitable for academic or internship submission. Add tables where useful and write in polished, human-readable language."

---

End of briefing document.
