# YouTube Analytics & Engagement Dashboard

A comprehensive Streamlit-based analytics dashboard for YouTube channel performance evaluation and audience engagement analysis.

## 📋 Overview

The YouTube Analytics & Engagement Dashboard is a powerful tool designed to help content creators and analysts:
- Retrieve and analyze YouTube channel data
- Evaluate video performance metrics
- Analyze audience engagement patterns
- Generate comprehensive analytics reports
- Store and manage historical data
- Visualize trends and insights

## ✨ Features

- **Channel Analytics**: Real-time retrieval of channel statistics and metrics
- **Video Performance Analysis**: Detailed insights into individual video performance
- **Engagement Metrics**: Analyze likes, comments, views, and subscriber growth
- **Data Visualization**: Interactive charts and graphs using Plotly
- **Advanced Analytics**: Machine learning-based clustering and trend analysis
- **Report Generation**: Create PDF reports with key insights
- **Database Management**: SQLite-based local storage for historical data
- **Dashboard Snapshots**: Save and compare dashboard states over time

## 🏗️ Project Structure

```
youtube_analytics_dashboard/
├── streamlit_app.py              # Main Streamlit application
├── db_manager.py                 # Database management and operations
├── requirements.txt              # Python dependencies
├── README.md                      # This file
│
├── services/
│   └── youtube_service.py        # YouTube API integration
│
├── utils/
│   ├── advanced_analytics.py     # Advanced analytics and ML operations
│   ├── data_cleaner.py           # Data cleaning and preprocessing
│   └── metrics.py                # Metric calculations
│
├── data/
│   ├── raw_data.csv              # Raw collected data
│   ├── cleaned_data.csv          # Processed and cleaned data
│   └── archive/                  # Historical data backups
│
└── .streamlit/
    └── secrets.toml              # Secure credentials
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- YouTube Data API v3 credentials
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Springboard-Internship-2025/Dev-of-a-YouTube-Analytic-and-Insight-Dash-for-Channel-Perf-Eval-and-Engag-Analysis_Feb_Batch-8_2026.git
cd youtube_analytics_dashboard
```

2. **Create a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up YouTube API credentials**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project
   - Enable YouTube Data API v3
   - Create OAuth 2.0 credentials (API Key or Service Account)
   - Add your API key to `.streamlit/secrets.toml`:
     ```toml
     youtube_api_key = "your_api_key_here"
     ```

### Running the Application

```bash
streamlit run streamlit_app.py
```

The dashboard will open in your default web browser at `http://localhost:8501`

## 📊 Usage

### Basic Workflow

1. **Enter Channel Information**: Input a YouTube channel name or URL
2. **Fetch Data**: The dashboard retrieves channel and video data from YouTube
3. **View Analytics**: Explore interactive visualizations and metrics
4. **Generate Reports**: Create PDF reports with key insights
5. **Save Snapshots**: Store dashboard states for future reference

### Main Features

#### Channel Analytics
- View channel statistics (subscribers, views, video count)
- Track engagement rates and growth metrics
- Analyze video distribution

#### Video Performance
- Detailed metrics for each video (views, likes, comments, shares)
- Engagement rate calculations
- Performance comparisons

#### Advanced Analytics
- Clustering analysis of similar performing videos
- Trend identification and forecasting
- Anomaly detection

## 📦 Dependencies

Key libraries used:

- **Streamlit**: Interactive web dashboard framework
- **Pandas**: Data manipulation and analysis
- **Plotly**: Interactive visualization
- **NumPy**: Numerical computing
- **Scikit-learn**: Machine learning (clustering, analysis)
- **Google API Client**: YouTube Data API integration
- **ReportLab**: PDF report generation
- **SQLite3**: Local database management

See `requirements.txt` for complete list of dependencies.

## 🗄️ Database

The application uses SQLite for local data storage:
- Stores channel information
- Saves video metrics
- Maintains historical snapshots
- Enables offline analysis

Database file: `youtube_analytics.db`

## 📈 Data Files

- **raw_data.csv**: Original collected data from YouTube API
- **cleaned_data.csv**: Preprocessed data ready for analysis
- **archive/**: Historical backups and dataset versions

## 🔧 Configuration

Key configuration options in `streamlit_app.py`:
- Page layout and styling
- Data refresh intervals
- Report generation settings
- API rate limiting parameters

## 🐛 Troubleshooting

### API Quota Exceeded
- YouTube API has daily quotas. Wait 24 hours or upgrade your API plan.

### Missing Credentials
- Ensure `.streamlit/secrets.toml` contains valid API credentials
- Restart the Streamlit app after adding credentials

### Data Not Loading
- Check internet connection
- Verify YouTube channel name/URL is correct
- Ensure API key is active and valid

## 📝 Contributing

To contribute improvements:
1. Create a feature branch
2. Make your changes
3. Submit a pull request with detailed descriptions

## 📄 License

This project is part of the Springboard Internship 2025 - February Batch 8.

## 👥 Team

Developed by: Mahanthi (Mahanths branch)

## 🤝 Support

For issues or questions:
- Check existing documentation
- Review the troubleshooting section
- Create an issue in the repository

## 🔒 Security

- Never commit API keys or credentials
- Use `.streamlit/secrets.toml` for sensitive data
- Add secrets.toml to `.gitignore`

## 📅 Version

Current Version: 1.0.0  
Last Updated: March 2026

---

**Happy Analytics! 📊**
