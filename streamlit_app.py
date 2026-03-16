import streamlit as st
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
try:
    import plotly.express as px
except Exception:
    px = None
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch

from services.youtube_service import (
    get_channel_details,
    get_channel_videos,
    get_video_statistics,
    resolve_channel_id
)

from db_manager import (
    init_db,
    save_channel,
    save_videos,
    save_dashboard_state,
    save_dashboard_snapshot,
    load_dashboard_states,
    load_dashboard_snapshot
)

# ==================================================
# PAGE CONFIG
# ==================================================
st.set_page_config(
    page_title="YouTube Analytics & Engagement Dashboard",
    layout="wide"
)

st.title("YouTube Analytics & Engagement Dashboard")

# --- Custom styles for a modern dashboard look
st.markdown(
    """
    <style>
    :root { 
        --card-bg: rgba(30, 41, 59, 0.7); 
        --page-bg: #0f172a; 
        --accent1: #f43f5e; /* Rose */
        --accent2: #8b5cf6; /* Violet */
        --accent3: #06b6d4; /* Cyan */
        --accent4: #10b981; /* Emerald */
        --text: #f8fafc; 
        --muted: #cbd5e1; 
    }
    
    /* Background Pattern */
    .stApp { 
        background-color: var(--page-bg);
        background-image: radial-gradient(circle at 15% 50%, rgba(139, 92, 246, 0.15), transparent 25%),
                          radial-gradient(circle at 85% 30%, rgba(244, 63, 94, 0.15), transparent 25%);
        color: var(--text); 
    }
    [data-testid="stAppViewBlockContainer"] { background: transparent; }
    
    /* Typography & Core Elements */
    .stText, .stMarkdown { color: var(--text); }
    .stHeader, h1 { font-weight: 800 !important; background: linear-gradient(135deg, var(--accent1), var(--accent2)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .stSubheader, h2, h3 { color: #e2e8f0 !important; font-weight: 700 !important; }
    .stDivider { border-color: rgba(255, 255, 255, 0.1) !important; margin: 2rem 0; }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.95);
        border-right: 1px solid rgba(139, 92, 246, 0.2);
    }
    
    /* Buttons */
    .stButton>button { 
        background: linear-gradient(135deg, var(--accent2), var(--accent1)); 
        color: #fff; 
        border: none; 
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(244, 63, 94, 0.3);
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(244, 63, 94, 0.4);
    }

    /* Cards (Glassmorphism) */
    .card { 
        background: var(--card-bg); 
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        padding: 20px; 
        border-radius: 16px; 
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2); 
        border: 1px solid rgba(255, 255, 255, 0.1); 
        color: var(--text); 
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    .card:hover { align-items: flex-start; border-color: rgba(139, 92, 246, 0.5); transform: translateY(-3px); }
    
    .kpi { font-size: 28px; font-weight: 800; margin: 8px 0; color: #fff; text-shadow: 0 2px 10px rgba(0,0,0,0.5); }
    .kpi-sub { color: var(--muted); font-size: 13px; }
    .section-title { font-size: 15px; font-weight: 600; margin-bottom: 4px; color: var(--accent3); letter-spacing: 0.5px; text-transform: uppercase;}
    
    /* Channel Banner */
    .channel-banner { 
        background: linear-gradient(135deg, #4f46e5 0%, #ec4899 100%); 
        padding: 30px; 
        border-radius: 16px; 
        margin-bottom: 30px; 
        display: flex; gap: 30px; align-items: center; 
        box-shadow: 0 15px 50px rgba(236, 72, 153, 0.3); 
        position: relative; overflow: hidden;
    }
    .channel-banner::after {
        content: ''; position: absolute; top: -50%; left: -50%; width: 200%; height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 60%);
        pointer-events: none;
    }
    .channel-avatar { width: 140px; height: 140px; border-radius: 50%; border: 4px solid rgba(255,255,255,0.8); box-shadow: 0 8px 25px rgba(0, 0, 0, 0.5); flex-shrink: 0; overflow: hidden; background: #fff;}
    .channel-avatar img { width: 100%; height: 100%; object-fit: cover; }
    .channel-info { flex: 1; color: #fff; z-index: 1;}
    .channel-name { font-size: 36px; font-weight: 900; margin: 0 0 10px 0; color: #fff; text-shadow: 0 2px 4px rgba(0,0,0,0.3); }
    .channel-desc { font-size: 15px; color: rgba(255, 255, 255, 0.9); margin-bottom: 20px; line-height: 1.6; }
    .channel-stats { display: flex; gap: 30px; flex-wrap: wrap; }
    .stat-item { display: flex; flex-direction: column; }
    .stat-value { font-size: 22px; font-weight: 800; color: #fff; }
    .stat-label { font-size: 12px; color: rgba(255, 255, 255, 0.8); text-transform: uppercase; letter-spacing: 1px; }
    
    /* Metric Cards */
    .metric-card { 
        background: var(--card-bg); backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 16px; padding: 24px; margin-bottom: 20px; 
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2); transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1); 
        position: relative; overflow: hidden;
    }
    .metric-card::before {
        content: ""; position: absolute; top: 0; left: 0; width: 4px; height: 100%;
        background: linear-gradient(to bottom, var(--accent3), var(--accent2));
    }
    .metric-card:hover { box-shadow: 0 15px 35px rgba(139, 92, 246, 0.2); transform: translateY(-4px); border-color: rgba(255,255,255,0.2); }
    .metric-value { font-size: 36px; font-weight: 900; color: #fff; margin: 12px 0; text-shadow: 0 2px 10px rgba(0,0,0,0.4); }
    .metric-label { font-size: 15px; font-weight: 700; color: var(--accent3); text-transform: uppercase; letter-spacing: 1px; display: flex; align-items: center; gap: 8px;}
    .metric-subtitle { font-size: 14px; color: var(--muted); margin-top: 8px; font-weight: 500; }
    
    /* Badges */
    .badge-pill { display: inline-flex; align-items: center; justify-content: center; padding: 6px 16px; border-radius: 30px; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
    .badge-success { background: linear-gradient(135deg, #10b981, #059669); color: #fff; }
    .badge-warning { background: linear-gradient(135deg, #f59e0b, #d97706); color: #fff; }
    .badge-error { background: linear-gradient(135deg, #ef4444, #dc2626); color: #fff; }
    .metric-hint { font-size: 13px; color: #94a3b8; margin-top: 12px; font-style: italic; line-height: 1.5; }
    
    /* Video Gallery */
    .video-card { 
        width: 100%; background: var(--card-bg); backdrop-filter: blur(10px);
        border-radius: 16px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.3); 
        border: 1px solid rgba(255, 255, 255, 0.05); transition: all 0.3s ease;
    }
    .video-card:hover { transform: scale(1.02); border-color: var(--accent1); box-shadow: 0 15px 40px rgba(244, 63, 94, 0.2); }
    .video-card a { text-decoration: none; color: inherit; }
    .thumb { height: 160px; overflow: hidden; display: block; position: relative;}
    .thumb::after { content: ''; position: absolute; inset: 0; background: linear-gradient(to top, rgba(0,0,0,0.8), transparent); opacity: 0; transition: opacity 0.3s;}
    .video-card:hover .thumb::after { opacity: 1; }
    .thumb img { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.5s ease;}
    .video-card:hover .thumb img { transform: scale(1.05); }
    .video-body { padding: 16px; }
    .video-title { font-size: 15px; font-weight: 800; color: #fff; margin-bottom: 10px; line-height: 1.4; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
    .video-meta { font-size: 13px; color: var(--muted); margin-bottom: 10px; line-height: 1.5; }
    .eng-badge { background: linear-gradient(135deg, var(--accent2), var(--accent1)); color: #fff; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 700; float: right; box-shadow: 0 2px 8px rgba(244, 63, 94, 0.4);}
    
    /* Dataframe overrides */
    div[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; border: 1px solid rgba(255,255,255,0.1); }
    </style>
    """,
    unsafe_allow_html=True,
)

# Plotly Color Palette
CHART_COLORS = ["#f43f5e", "#06b6d4", "#8b5cf6", "#10b981", "#f59e0b", "#ec4899"]

# ==================================================
# INIT DATABASE
# ==================================================
init_db()

# ==================================================
# SESSION STATE
# ==================================================
if "channels" not in st.session_state:
    st.session_state.channels = []

if "combined_videos_df" not in st.session_state:
    st.session_state.combined_videos_df = pd.DataFrame()

# ==================================================
# SIDEBAR
# ==================================================
st.sidebar.header("Channel Input")

channel_id_1 = st.sidebar.text_input(
    "Enter Main YouTube Channel",
    placeholder="Name, @handle, URL, or ID"
)

compare_mode = st.sidebar.checkbox("Compare with another channel")

channel_id_2 = None
if compare_mode:
    channel_id_2 = st.sidebar.text_input(
        "Enter Competitor Channel",
        placeholder="Name, @handle, URL, or ID"
    )

fetch_button = st.sidebar.button("Fetch and Save Data")

# Sidebar display options
with st.sidebar.expander("Display Options", expanded=True):
    show_trends = st.checkbox("Show trend charts", value=True)
    show_raw_values = st.checkbox("Show raw numbers in tables", value=True)
    kmeans_clusters = st.slider("Clustering groups (K)", 2, 6, 3)

# ==================================================
# FETCH FUNCTION (API)
# ==================================================
def fetch_channel_data(channel_input):
    channel_id = resolve_channel_id(channel_input)
    if not channel_id:
        return None, None

    channel = get_channel_details(channel_id)
    if channel is None:
        return None, None

    videos = get_channel_videos(channel_id, max_results=50)
    
    # Handle case where no videos are found
    if not videos:
        return channel, pd.DataFrame()
    
    stats = get_video_statistics([v["video_id"] for v in videos])

    rows = []
    for v in videos:
        s = stats.get(v["video_id"], {})
        views = s.get("views", 0)
        if views == 0:
            continue

        rows.append({
            "video_id": v["video_id"],
            "title": v["title"],
            "published_at": pd.to_datetime(v["published_at"], errors="coerce"),
            "views": views,
            "likes": s.get("likes", 0),
            "comments": s.get("comments", 0),
            "duration_seconds": s.get("duration_seconds", 0)
        })

    df = pd.DataFrame(rows)

    df["like_rate"] = df["likes"] / df["views"]
    df["comment_rate"] = df["comments"] / df["views"]
    df["engagement_score"] = (df["likes"] + df["comments"]) / df["views"]

    return channel, df


# ==================================================
# FETCH ACTION
# ==================================================
if fetch_button and channel_id_1:
    with st.spinner("Fetching data from YouTube API..."):
        channels_data = []
        dfs_data = []

        # Fetch first channel
        ch1, df1 = fetch_channel_data(channel_id_1)
        if ch1 and not df1.empty:
            df1["channel_name"] = ch1.get("channel_name", "Channel 1")
            channels_data.append(ch1)
            dfs_data.append(df1)
            save_channel(ch1)
            save_videos(df1, ch1["channel_id"])
        
        # Fetch second channel if requested
        if compare_mode and channel_id_2:
            ch2, df2 = fetch_channel_data(channel_id_2)
            if ch2 and not df2.empty:
                df2["channel_name"] = ch2.get("channel_name", "Channel 2")
                channels_data.append(ch2)
                dfs_data.append(df2)
                save_channel(ch2)
                save_videos(df2, ch2["channel_id"])

    if channels_data and dfs_data:
        st.session_state.channels = channels_data
        st.session_state.combined_videos_df = pd.concat(dfs_data, ignore_index=True)
        st.success("Channel data fetched and stored successfully!")
    else:
        st.error("Invalid Channel ID(s) or no data found.")

# ==================================================
# DASHBOARD
# ==================================================

if st.session_state.channels and not st.session_state.combined_videos_df.empty:

    channels = st.session_state.channels
    videos_df = st.session_state.combined_videos_df.copy()

    # ---------------- CHANNEL HEADER (YouTube-style) ----------------
    cols = st.columns(len(channels))
    
    for i, channel in enumerate(channels):
        with cols[i]:
            channel_name_display = channel.get("channel_name") or channel.get("title") or "Channel"
            profile_pic = channel.get("profile_pic", "")
            description = channel.get("description", "")
            if description:
                description = description[:150].replace('"', "&quot;").replace("'", "&#39;") + "..."
            
            # Build channel banner HTML
            banner_html = f"""
            <div class="channel-banner">
                <div class="channel-avatar">
                    <img src="{profile_pic}" alt="{channel_name_display}" />
                </div>
                <div class="channel-info">
                    <div class="channel-name">{channel_name_display}</div>
                    <div class="channel-desc">{description}</div>
                    <div class="channel-stats">
                        <div class="stat-item">
                            <div class="stat-value">{channel['subscribers']:,}</div>
                            <div class="stat-label">Subscribers</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-value">{channel['total_views']:,}</div>
                            <div class="stat-label">Total Views</div>
                        </div>
                        <div class="stat-item">
                            <div class="stat-value">{channel['video_count']:,}</div>
                            <div class="stat-label">Videos</div>
                        </div>
                    </div>
                </div>
            </div>
            """
            st.markdown(banner_html, unsafe_allow_html=True)

            st.markdown(f"### 📈 {channel_name_display} Overview")
            sub_colA, sub_colB, sub_colC = st.columns(3)
            sub_colA.markdown(
                f"""
                <div class='card'>
                    <div class='section-title'>👤 Subscribers</div>
                    <div class='kpi'>{channel['subscribers']:,}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            sub_colB.markdown(
                f"""
                <div class='card'>
                    <div class='section-title'>🎥 Total Videos</div>
                    <div class='kpi'>{channel['video_count']:,}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            sub_colC.markdown(
                f"""
                <div class='card'>
                    <div class='section-title'>👁️ Total Views</div>
                    <div class='kpi'>{channel['total_views']:,}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()

    # ---------------- SEARCH FEATURE ----------------
    st.markdown("### Search Videos")

    search_query = st.text_input("Search by Video Title")

    if search_query:
        videos_df = videos_df[
            videos_df["title"].str.contains(search_query, case=False)
        ]

    # ---------------- FILTER SECTION ----------------
    st.markdown("### Filter Options")

    # Handle empty or NaN data
    valid_views = videos_df["views"].dropna()
    
    if valid_views.empty:
        st.warning("No valid view data available. Please ensure videos have view counts.")
    else:
        min_views = int(valid_views.min())
        max_views = int(valid_views.max())

        # Handle case where all videos have the same view count
        if min_views == max_views:
            st.info(f"All videos have {min_views:,} views. Displaying all data.")
            view_range = (min_views, max_views)
            filtered_df = videos_df.copy()
        else:
            view_range = st.slider(
                "Select View Range",
                min_views,
                max_views,
                (min_views, max_views),
                step=1000
            )

            filtered_df = videos_df[
                (videos_df["views"] >= view_range[0]) &
                (videos_df["views"] <= view_range[1])
            ]

        sort_option = st.selectbox(
            "Sort By",
            ["Views", "Engagement Score", "Likes", "Comments"]
        )

        top_n = st.slider("Show Top N Videos (per channel)", 5, 50, 10)

        sort_field = sort_option.lower().replace(" ", "_")
        if "channel_name" in filtered_df.columns:
            filtered_df = filtered_df.sort_values(sort_field, ascending=False).groupby("channel_name").head(top_n)
        else:
            filtered_df = filtered_df.sort_values(sort_field, ascending=False).head(top_n)

        # ---------------- TABLE ----------------
        st.markdown("### 📊 Video Performance Table")

        display_cols = ["channel_name", "title", "views", "likes", "comments", "engagement_score"]
        
        # Apply standard pandas formatting without the plasma gradient overlay to keep it clean.
        styled_df = filtered_df[display_cols].style.format(
            {"views": "{:,.0f}", "likes": "{:,.0f}", "comments": "{:,.0f}", "engagement_score": "{:.4f}"}
        )

        st.dataframe(styled_df, width="stretch")

        # ---------------- VISUAL ANALYTICS ----------------
        st.markdown("## Visual Insights")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Views per Video**")
            if show_trends and px is not None and not filtered_df.empty:
                fig_views = px.bar(
                    filtered_df.sort_values("views", ascending=False),
                    x="title",
                    y="views",
                    color="channel_name",
                    labels={"title":"Video", "views":"Views", "channel_name": "Channel"},
                    height=350,
                    color_discrete_sequence=CHART_COLORS,
                    template="plotly_dark"
                )
                fig_views.update_layout(margin=dict(l=10, r=10, t=30, b=80), showlegend=True, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_views, use_container_width=True)
            else:
                if not filtered_df.empty:
                    st.bar_chart(filtered_df, x="title", y="views", color="channel_name")
                else:
                    st.info("No data")

        with col2:
            st.markdown("**Engagement Score Trend**")
            if show_trends and px is not None and not filtered_df.empty:
                fig_eng = px.line(
                    filtered_df.sort_values("engagement_score", ascending=False),
                    x="title",
                    y="engagement_score",
                    color="channel_name",
                    labels={"title":"Video", "engagement_score":"Engagement", "channel_name": "Channel"},
                    height=350,
                    color_discrete_sequence=CHART_COLORS,
                    template="plotly_dark",
                    markers=True
                )
                fig_eng.update_layout(margin=dict(l=10, r=10, t=30, b=80), showlegend=True, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_eng, use_container_width=True)
            else:
                if not filtered_df.empty:
                    st.line_chart(filtered_df, x="title", y="engagement_score", color="channel_name")
                else:
                    st.info("No data")

        st.divider()

        # ---------------- SCATTER ANALYSIS ----------------
        st.markdown("### 🎯 Engagement Relationships")

        col3, col4 = st.columns(2)

        with col3:
            st.markdown("**Views vs Likes**")
            if show_trends and px is not None and not filtered_df.empty:
                fig_sc1 = px.scatter(
                    filtered_df, x="views", y="likes", color="channel_name", hover_data=["title"], height=320,
                    color_discrete_sequence=CHART_COLORS, template="plotly_dark"
                )
                fig_sc1.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_sc1, use_container_width=True)
            else:
                st.scatter_chart(filtered_df, x="views", y="likes", color="channel_name")

        with col4:
            st.markdown("**Views vs Comments**")
            if show_trends and px is not None and not filtered_df.empty:
                fig_sc2 = px.scatter(
                    filtered_df, x="views", y="comments", color="channel_name", hover_data=["title"], height=320,
                    color_discrete_sequence=CHART_COLORS, template="plotly_dark"
                )
                fig_sc2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_sc2, use_container_width=True)
            else:
                st.scatter_chart(filtered_df, x="views", y="comments", color="channel_name")

        # ---------------- KEY INSIGHTS ----------------
        st.divider()
        st.markdown("## 🤖 Automated Insights")

        avg_engagement = filtered_df["engagement_score"].mean()

        best_video = filtered_df.sort_values(
            "views",
            ascending=False
        ).iloc[0]

        st.write(f"Best Performing Video: **{best_video['title']}**")
        st.write(f"Average Engagement Score: {round(avg_engagement,4)}")

        if avg_engagement > 0.08:
            st.success("Strong audience interaction detected.")
        else:
            st.warning("Engagement can be improved.")

else:
    st.info("Enter a Channel ID and click **Fetch and Save Data**")
#==================================================
# ADVANCED ANALYTICS MODULE (Milestone 2 Completion)
# ==================================================

st.divider()
st.header("Advanced Analytics & Insights")

# Safe execution only when data exists
if st.session_state.channels and not st.session_state.combined_videos_df.empty:

    analytics_df = st.session_state.combined_videos_df.copy()

    if not analytics_df.empty:

        # Ensure datetime format
        analytics_df["published_at"] = pd.to_datetime(
            analytics_df["published_at"],
            errors="coerce"
        )

        # Remove invalid dates
        analytics_df = analytics_df.dropna(subset=["published_at"])

        if not analytics_df.empty:
            fig_month = None
            fig_mv = None
            fig_sc1 = None
            fig_sc2 = None
            fig_wc = None
            fig_dd = None
            fig_dv = None
            fig_de = None
            
            winner_text = ""
            if len(st.session_state.channels) > 1:
                ch_scores = {ch.get("channel_name"): 0 for ch in st.session_state.channels}
                subs = {ch.get("channel_name"): ch.get("subscribers", 0) for ch in st.session_state.channels}
                if subs: ch_scores[max(subs, key=subs.get)] += 1
                
                tot_views = {ch.get("channel_name"): ch.get("total_views", 0) for ch in st.session_state.channels}
                if tot_views: ch_scores[max(tot_views, key=tot_views.get)] += 1
                
                engs = analytics_df.groupby("channel_name")["engagement_score"].mean().to_dict()
                if engs: ch_scores[max(engs, key=engs.get)] += 1
                
                aviews = analytics_df.groupby("channel_name")["views"].mean().to_dict()
                if aviews: ch_scores[max(aviews, key=aviews.get)] += 1
                
                winner_name = max(ch_scores, key=ch_scores.get)
                winner_text = f"🏆 Overall Channel Winner: {winner_name}"

            # --------------------------------------------------
            # Monthly Posting Trend
            # --------------------------------------------------

            analytics_df["year_month"] = analytics_df["published_at"].dt.strftime("%Y-%m")
            monthly_posts = analytics_df.groupby(["channel_name", "year_month"]).size().reset_index(name="posts")

            if not monthly_posts.empty and show_trends and px is not None:
                st.subheader("Monthly Posting Trend")
                fig_month = px.bar(
                    monthly_posts, x="year_month", y="posts", color="channel_name", barmode="group",
                    labels={"year_month":"Month","posts":"Posts", "channel_name": "Channel"}, height=320,
                    color_discrete_sequence=CHART_COLORS, template="plotly_dark"
                )
                fig_month.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_month, use_container_width=True)
            elif not monthly_posts.empty:
                st.subheader("Monthly Posting Trend")
                st.bar_chart(monthly_posts, x="year_month", y="posts", color="channel_name")
            else:
                st.warning("No monthly posting data available.")

            # --------------------------------------------------
            # Monthly Views Trend
            # --------------------------------------------------

            monthly_views = analytics_df.groupby(["channel_name", "year_month"])["views"].sum().reset_index()

            if not monthly_views.empty and show_trends and px is not None:
                st.subheader("Monthly Total Views Trend")
                fig_mv = px.line(
                    monthly_views, x="year_month", y="views", color="channel_name",
                    labels={"year_month":"Month","views":"Views", "channel_name":"Channel"}, height=320,
                    color_discrete_sequence=CHART_COLORS, template="plotly_dark", markers=True
                )
                fig_mv.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_mv, use_container_width=True)
            elif not monthly_views.empty:
                st.subheader("Monthly Total Views Trend")
                st.line_chart(monthly_views, x="year_month", y="views", color="channel_name")
            else:
                st.warning("No monthly views data available.")

            # --------------------------------------------------
            # Enhanced Insights Panel (modern, YouTube-like)
            # --------------------------------------------------

            # compute metrics
            top_view_video = analytics_df.sort_values("views", ascending=False).iloc[0]
            top_eng_video = analytics_df.sort_values("engagement_score", ascending=False).iloc[0]

            monthly_views = analytics_df.groupby("year_month")["views"].sum()
            avg_monthly_views = int(monthly_views.mean()) if not monthly_views.empty else 0

            monthly_posts = analytics_df.groupby("year_month").size()
            avg_posts_per_month = float(monthly_posts.mean()) if not monthly_posts.empty else 0

            mean_engagement = analytics_df["engagement_score"].mean() if not analytics_df.empty else 0
            correlation = analytics_df["views"].corr(analytics_df["likes"])

            st.markdown("<hr style='margin: 24px 0; border-top: 2px solid rgba(6, 182, 212, 0.3);'/>", unsafe_allow_html=True)
            
            if winner_text:
                st.success(f"**{winner_text}** (Based on overall engagement, view counts, and subscriber base)")
                
            st.markdown("<div style='font-size:20px; font-weight:700; margin-bottom:20px; color:#06b6d4;'>📊 Performance Insights</div>", unsafe_allow_html=True)

            left_col, right_col = st.columns([1.1, 1.1], gap="large")

            # Left: Featured videos
            with left_col:
                st.markdown("<div style='font-size:16px; font-weight:700; margin-bottom:16px; color:#06b6d4;'>🎬 Featured Videos</div>", unsafe_allow_html=True)

                # Best performing (large card) with thumbnail and link
                top_view_vid = top_view_video.get('video_id')
                top_view_url = f"https://youtu.be/{top_view_vid}" if top_view_vid else "#"
                top_view_thumb = f"https://i.ytimg.com/vi/{top_view_vid}/hqdefault.jpg" if top_view_vid else ""
                st.markdown(
                    f"""
                    <div class='card' style='padding:16px; margin-bottom:16px;'>
                      <div style='display:flex; gap:16px; align-items: flex-start;'>
                        <a href='{top_view_url}' target='_blank' rel='noopener'>
                          <div class='thumb' style='width:180px; height:110px; flex-shrink: 0;'>
                            <img src='{top_view_thumb}' alt='thumb' />
                          </div>
                        </a>
                        <div style='flex: 1; min-width: 0;'>
                          <a href='{top_view_url}' target='_blank' rel='noopener' style='text-decoration:none;color:inherit;'>
                            <div style='font-size:16px; font-weight:700; color: #ffffff; word-wrap: break-word; overflow-wrap: break-word; line-height: 1.4;'>{top_view_video.get('title')}</div>
                          </a>
                          <div style='color:#cbd5e1; margin-top:8px; font-size:13px; word-wrap: break-word;'>Views: {int(top_view_video.get('views',0)):,} &nbsp; • &nbsp; Engagement: {round(top_view_video.get('engagement_score',0),4)}</div>
                          <div style='margin-top:10px; color:#cbd5e1; font-size:12px;'>Best performing video based on view count.</div>
                        </div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # Highest engagement (smaller card) with thumbnail/link
                top_eng_vid = top_eng_video.get('video_id')
                top_eng_url = f"https://youtu.be/{top_eng_vid}" if top_eng_vid else "#"
                top_eng_thumb = f"https://i.ytimg.com/vi/{top_eng_vid}/hqdefault.jpg" if top_eng_vid else ""
                st.markdown(
                    f"""
                    <div class='card' style='padding:14px;'>
                      <div style='display:flex; gap:14px; align-items: flex-start;'>
                        <a href='{top_eng_url}' target='_blank' rel='noopener'>
                          <div class='thumb' style='width:120px; height:80px; flex-shrink: 0;'>
                            <img src='{top_eng_thumb}' alt='thumb' />
                          </div>
                        </a>
                        <div style='flex: 1; min-width: 0;'>
                          <a href='{top_eng_url}' target='_blank' rel='noopener' style='text-decoration:none;color:inherit;'>
                            <div style='font-size:14px; font-weight:700; color: #ffffff; word-wrap: break-word; overflow-wrap: break-word; line-height: 1.4;'>{top_eng_video.get('title')}</div>
                          </a>
                          <div style='color:#cbd5e1; margin-top:6px; font-size:12px;'>Engagement Score: {round(top_eng_video.get('engagement_score',0),4)}</div>
                        </div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Right: KPIs and strategy in grid layout
            with right_col:
                st.markdown("<div style='font-size:16px; font-weight:700; margin-bottom:16px; color:#06b6d4;'>📊 Key Metrics</div>", unsafe_allow_html=True)

                # Prepare metrics data
                freq_badge = "badge-success" if avg_posts_per_month >= 4 else "badge-warning" if avg_posts_per_month >= 2 else "badge-error"
                freq_label = "High" if avg_posts_per_month >= 4 else "Moderate" if avg_posts_per_month >= 2 else "Low"
                
                level = "Low Engagement"
                level_color = "#f43f5e" # Rose
                badge_class = "badge-error"
                if mean_engagement > 0.10:
                    level = "Very High Engagement"
                    level_color = "#10b981" # Emerald
                    badge_class = "badge-success"
                elif mean_engagement > 0.05:
                    level = "Moderate Engagement"
                    level_color = "#f59e0b" # Amber
                    badge_class = "badge-warning"

                corr_text = "Insufficient data"
                corr_desc = ""
                if not pd.isna(correlation):
                    corr_text = f"{round(correlation,3)}"
                    if correlation > 0.7:
                        corr_desc = "Strong relationship between views and likes."
                    elif correlation > 0.4:
                        corr_desc = "Moderate relationship."
                    else:
                        corr_desc = "Weak relationship."

                eng_msg = "Strong audience interaction." if mean_engagement > 0.08 else "Engagement can be improved."
                freq_msg = "High posting frequency." if avg_posts_per_month >= 4 else "Low posting frequency."

                # Layout: 2 columns x 2 rows for metrics
                m_col1, m_col2 = st.columns(2)

                # Row 1: Average Monthly Views
                with m_col1:
                    st.markdown(
                        f"""
                        <div class='metric-card'>
                          <div class='metric-label'>📊 Average Monthly Views</div>
                          <div class='metric-value'>{avg_monthly_views:,}</div>
                          <div class='metric-subtitle'>Monthly average across all videos</div>
                          <div class='metric-hint'>Based on {len(analytics_df)} videos analyzed</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                # Row 1: Posting Frequency
                with m_col2:
                    st.markdown(
                        f"""
                        <div class='metric-card'>
                          <div class='metric-label'>📅 Posting Frequency</div>
                          <div class='metric-value'>{round(avg_posts_per_month,1)}</div>
                          <div class='metric-subtitle'>Videos published per month</div>
                          <span class='badge-pill {freq_badge}'>{freq_label} Frequency</span>
                          <div class='metric-hint'>Consider maintaining {avg_posts_per_month:.1f} posts/month</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                # Row 2: Engagement Level
                m_col3, m_col4 = st.columns(2)
                
                with m_col3:
                    st.markdown(
                        f"""
                        <div class='metric-card'>
                          <div class='metric-label'>💬 Engagement Level</div>
                          <div class='metric-value'>{round(mean_engagement*100,2)}%</div>
                          <div class='metric-subtitle'>{level}</div>
                          <span class='badge-pill {badge_class}'>{level}</span>
                          <div class='metric-hint'>Score: {round(mean_engagement,3)} (higher is better)</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                # Row 2: Correlation
                with m_col4:
                    st.markdown(
                        f"""
                        <div class='metric-card'>
                          <div class='metric-label'>📈 Views vs Likes Correlation</div>
                          <div class='metric-value'>{corr_text}</div>
                          <div class='metric-subtitle'>{corr_desc}</div>
                          <div class='metric-hint'>Range: -1 (inverse) to 1 (perfect)</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                # Row 3: Strategy Summary (Full Width)
                st.markdown(
                    f"""
                    <div class='metric-card' style='background: linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%); border: 1px solid var(--accent3); margin-top: 12px;'>
                      <div class='metric-label' style='color: var(--accent3);'>🎯 Strategy Insight Summary</div>
                      <ul style='margin:12px 0 0 24px; color: var(--text); font-size: 14px; font-weight: 500; line-height: 1.8;'>
                        <li style='margin-bottom: 8px;'>✓ {freq_msg}</li>
                        <li style='margin-bottom: 8px;'>➜ {eng_msg}</li>
                      </ul>
                      <div class='metric-hint' style='color: var(--muted); margin-top: 12px;'>💡 Focus on content quality and audience retention to boost engagement.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # --------------------------------------------------
            # Trending Video Detection
            # --------------------------------------------------
            st.subheader("Trending Video Detection")

            avg_views = analytics_df["views"].mean()
            avg_eng = analytics_df["engagement_score"].mean()

            trending_df = analytics_df[
                (analytics_df["views"] > avg_views) &
                (analytics_df["engagement_score"] > avg_eng)
            ]

            if not trending_df.empty:
                st.subheader("Trending Videos")
                st.dataframe(
                    trending_df[["title", "views", "engagement_score"]],
                    width='stretch'
                )
            else:
                st.info("No trending videos detected currently.")

            # --------------------------------------------------
            # YouTube-style Video Gallery (Advanced UI)
            # --------------------------------------------------
            st.subheader("Video Gallery")

            top_videos = analytics_df.sort_values("views", ascending=False).head(9)

            if not top_videos.empty:
                rows = []
                # Render cards in rows of 3
                for i in range(0, len(top_videos), 3):
                    cols = st.columns(3)
                    for j, (_, vrow) in enumerate(top_videos.iloc[i:i+3].iterrows()):
                        with cols[j]:
                            published = vrow.get("published_at")
                            try:
                                published_str = pd.to_datetime(published).strftime("%Y-%m-%d")
                            except Exception:
                                published_str = ""

                            vid_id = vrow.get('video_id')
                            vid_url = f"https://youtu.be/{vid_id}" if vid_id else "#"
                            thumb_url = f"https://i.ytimg.com/vi/{vid_id}/hqdefault.jpg" if vid_id else ""

                            st.markdown(
                                f"""
                                <div class='video-card'>
                                  <a href='{vid_url}' target='_blank' rel='noopener'>
                                    <div class='thumb'><img src='{thumb_url}' alt='thumb' /></div>
                                  </a>
                                  <div class='video-body'>
                                    <a href='{vid_url}' target='_blank' rel='noopener' style='text-decoration:none;color:inherit;'>
                                      <div class='video-title'>{vrow.get('title')}</div>
                                    </a>
                                    <div class='video-meta'>{vrow.get('channel_name', '')} • {int(vrow.get('views',0)):,} views • {published_str}<span class='eng-badge'>{round(vrow.get('engagement_score',0),3)}</span></div>
                                  </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

                            # small action row
                            cols_inner = st.columns([1,3])
                            with cols_inner[0]:
                                if st.button("Details", key=f"det-{i}-{j}-{vrow.get('video_id')}"):
                                    st.write(vrow.get('title'))
                            with cols_inner[1]:
                                st.caption(f"Likes: {int(vrow.get('likes',0)):,}  •  Comments: {int(vrow.get('comments',0)):,}")
            else:
                st.info("No videos available to display in gallery.")

            # --------------------------------------------------
            # Channel-Specific AI Insights
            # --------------------------------------------------
            st.divider()
            st.header("Channel-Specific AI Insights")

            tabs_titles = [ch.get("channel_name", "Channel") for ch in st.session_state.channels]
            ch_tabs = st.tabs(tabs_titles)

            for idx, ch in enumerate(st.session_state.channels):
                ch_name = ch.get("channel_name", "Channel")
                with ch_tabs[idx]:
                    ch_df = analytics_df[analytics_df["channel_name"] == ch_name].copy()

                    if ch_df.empty:
                        st.info(f"No valid data available for {ch_name}.")
                        continue
                    
                    # Growth Prediction
                    st.subheader("Growth Prediction (Next Video Estimate)")
                    ch_df_sorted = ch_df.sort_values("published_at").reset_index(drop=True)
                    ch_df_sorted["month_index"] = np.arange(len(ch_df_sorted))
                    x = ch_df_sorted["month_index"].values
                    y = ch_df_sorted["views"].values
                    if len(x) > 3:
                        coeff = np.polyfit(x, y, 1)
                        predicted_views = coeff[0] * (len(x) + 1) + coeff[1]
                        st.success(f"Predicted Next Video Views: {int(predicted_views):,}")
                        ch["predicted_views"] = predicted_views # Save for PDF
                    else:
                        st.warning("Not enough data for prediction.")
                        ch["predicted_views"] = None

                    # Engagement Segmentation
                    st.subheader("Engagement Segmentation")
                    def segment(score):
                        return "High" if score > 0.10 else "Medium" if score > 0.05 else "Low"
                    ch_df["engagement_segment"] = ch_df["engagement_score"].apply(segment)
                    st.bar_chart(ch_df["engagement_segment"].value_counts())

                    # AI Strategy Recommendation
                    st.subheader("AI Strategy Recommendation")
                    ch_avg_eng = ch_df["engagement_score"].mean()
                    if ch_df.empty or np.isnan(ch_avg_eng):
                        ch_avg_eng = 0

                    if ch_avg_eng > 0.08:
                        strategy = "Content strategy is excellent. Audience interaction is very high."
                        st.success(strategy)
                    elif ch_avg_eng > 0.04:
                        strategy = "Good engagement. Focus on maintaining posting frequency."
                        st.info(strategy)
                    elif ch_avg_eng > 0.02:
                        strategy = "Optimize thumbnails, titles, and timing to boost interaction."
                        st.warning(strategy)
                    else:
                        strategy = "Content needs strategy shift. Consider new formats and community posts."
                        st.error(strategy)
                    ch["ai_strategy"] = strategy

                    # Video Clustering
                    st.subheader("Video Clustering (AI Segmentation)")
                    cluster_df = ch_df[["views", "engagement_score"]].dropna()
                    if len(cluster_df) > 5:
                        kmeans_n = max(2, min(kmeans_clusters, len(cluster_df) - 1))
                        try:
                            kmeans = KMeans(n_clusters=kmeans_n, random_state=42)
                            cluster_df["cluster"] = kmeans.fit_predict(cluster_df[["views", "engagement_score"]])
                            st.scatter_chart(cluster_df, x="views", y="engagement_score")
                        except Exception as e:
                            st.info("Clustering encountered an issue with the local data.")
                    else:
                        st.info("Not enough data for clustering.")
                    
                    # Anomaly Detection
                    st.subheader("Anomaly Detection")
                    if ch_df["views"].std() > 0:
                        z_scores = (ch_df["views"] - ch_df["views"].mean()) / ch_df["views"].std()
                        anomalies = ch_df[z_scores > 2]
                        if not anomalies.empty:
                            st.dataframe(anomalies[["title", "views"]], hide_index=True)
                        else:
                            st.info("No abnormal spikes detected.")
                    else:
                        st.info("Insufficient variance for anomaly detection.")

            # --------------------------------------------------
            # New Enhancement 1: Title Keyword Analysis / Word Cloud
            # --------------------------------------------------
            st.subheader("Title Keyword Analysis")
            st.markdown("Discover the most common words in your most viewed videos.")

            import collections
            import re
            
            # Simple list of common stop words to ignore
            stop_words = {"the", "a", "to", "and", "of", "in", "is", "for", "on", "with", "how", "what", "why", "you", "i", "my", "this", "it", "-", "&", "|", "in", "at"}
            
            all_words = []
            for title in analytics_df["title"]:
                # Lowercase and extract alphanumeric words
                words = re.findall(r'\b[a-z0-9]+\b', title.lower())
                all_words.extend([w for w in words if w not in stop_words and len(w) > 2])
            
            if all_words:
                word_counts = collections.Counter(all_words).most_common(15)
                words_df = pd.DataFrame(word_counts, columns=["Keyword", "Frequency"])

                bcol1, bcol2 = st.columns([2, 1])
                with bcol1:
                    if px is not None:
                        fig_wc = px.bar(words_df, x="Frequency", y="Keyword", orientation='h', title="Top 15 Keywords in Titles")
                        fig_wc.update_layout(yaxis={'categoryorder':'total ascending'})
                        st.plotly_chart(fig_wc, use_container_width=True)
                    else:
                        st.bar_chart(words_df.set_index("Keyword"))
                with bcol2:
                    st.dataframe(words_df, hide_index=True, use_container_width=True)
            else:
                st.info("Not enough words found in titles to analyze.")
            
            st.divider()

            # --------------------------------------------------
            # New Enhancement 2: Best Time to Publish
            # --------------------------------------------------
            st.subheader("Best Time to Publish Analysis")
            st.markdown("Analyze when your highest-performing videos were posted.")

            # Extract day name and hour
            analytics_df["publish_day"] = analytics_df["published_at"].dt.day_name()
            analytics_df["publish_hour"] = analytics_df["published_at"].dt.hour

            weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            
            day_stats = analytics_df.groupby(["channel_name", "publish_day"]) \
                                  .agg(avg_views=("views", "mean"), count=("views", "count")) \
                                  .reset_index()

            # Ensure proper day ordering
            day_stats["publish_day"] = pd.Categorical(day_stats["publish_day"], categories=weekday_order, ordered=True)
            day_stats = day_stats.sort_values("publish_day")

            hour_stats = analytics_df.groupby(["channel_name", "publish_hour"]) \
                                   .agg(avg_views=("views", "mean"), count=("views", "count")) \
                                   .reset_index()

            tcol1, tcol2 = st.columns(2)
            
            with tcol1:
                st.markdown("**Average Views by Day of Week**")
                if not day_stats.empty:
                    if px is not None:
                        fig_day = px.bar(day_stats, x="publish_day", y="avg_views", color="channel_name", barmode="group",
                                        labels={"publish_day": "Day", "avg_views": "Average Views", "channel_name": "Channel"})
                        st.plotly_chart(fig_day, use_container_width=True)
                    else:
                        st.bar_chart(day_stats, x="publish_day", y="avg_views", color="channel_name")
                else:
                    st.info("Not enough data to analyze publish days.")

            with tcol2:
                st.markdown("**Average Views by Hour of Day (UTC)**")
                if not hour_stats.empty:
                    if px is not None:
                        fig_hour = px.line(hour_stats, x="publish_hour", y="avg_views", color="channel_name",
                                          labels={"publish_hour": "Hour (0-23)", "avg_views": "Average Views", "channel_name": "Channel"},
                                          markers=True)
                        fig_hour.update_xaxes(dtick=2)
                        st.plotly_chart(fig_hour, use_container_width=True)
                    else:
                        st.line_chart(hour_stats, x="publish_hour", y="avg_views", color="channel_name")
                else:
                    st.info("Not enough data to analyze publish hours.")
            
            st.divider()

            # --------------------------------------------------
            # New Enhancement 3: Video Duration Analysis
            # --------------------------------------------------
            st.subheader("Video Duration vs Engagement")
            st.markdown("Does video length affect your views and engagement?")

            if "duration_seconds" in analytics_df.columns:
                # Convert seconds to minutes for easier readability
                analytics_df["duration_minutes"] = analytics_df["duration_seconds"] / 60.0
                
                # Filter out shorts (under 60s) or extremely long videos to prevent skewed charts, 
                # but let's keep it simple and just plot what we have.
                valid_durations = analytics_df[analytics_df["duration_minutes"] > 0]
                
                if not valid_durations.empty:
                    col_d1, col_d2 = st.columns(2)
                    
                    with col_d1:
                        st.markdown("**Duration vs Views**")
                        if px is not None:
                            fig_dv = px.scatter(valid_durations, x="duration_minutes", y="views", color="channel_name", hover_data=["title"],
                                              labels={"duration_minutes": "Duration (Minutes)", "views": "Views", "channel_name": "Channel"})
                            st.plotly_chart(fig_dv, use_container_width=True)
                        else:
                            st.scatter_chart(valid_durations, x="duration_minutes", y="views", color="channel_name")

                    with col_d2:
                        st.markdown("**Duration vs Engagement Score**")
                        if px is not None:
                            fig_de = px.scatter(valid_durations, x="duration_minutes", y="engagement_score", color="channel_name", hover_data=["title"],
                                              labels={"duration_minutes": "Duration (Minutes)", "engagement_score": "Engagement Score", "channel_name": "Channel"})
                            st.plotly_chart(fig_de, use_container_width=True)
                        else:
                            st.scatter_chart(valid_durations, x="duration_minutes", y="engagement_score", color="channel_name")
                else:
                    st.info("No duration data available. Try fetching the channel data again!")
            else:
                st.warning("Duration data is missing from the dataset. Please click 'Fetch and Save Data' in the sidebar to retrieve the updated metrics.")

            st.divider()





            # --------------------------------------------------
            # PDF Report Generation
            # --------------------------------------------------
            def generate_pdf():
                from io import BytesIO
                
                pdf_buffer = BytesIO()
                doc = SimpleDocTemplate(pdf_buffer)
                styles = getSampleStyleSheet()
                elements = []

                # Add title
                report_title = "Channel Comparison Report" if len(st.session_state.channels) > 1 else "YouTube Analytics Report"
                elements.append(Paragraph(report_title, styles["Title"]))
                elements.append(Spacer(1, 12))
                
                if winner_text:
                    elements.append(Paragraph(f"<b>{winner_text}</b>", styles["Heading2"]))
                    elements.append(Spacer(1, 12))
                
                # Channel Info and Insights per Channel
                for ch in st.session_state.channels:
                    channel_name = ch.get("channel_name", "Unknown")
                    subscribers = ch.get("subscribers", 0)
                    total_views = ch.get("total_views", 0)
                    video_count = ch.get("video_count", 0)
                    
                    elements.append(Paragraph(f"Channel: {channel_name}", styles["Heading2"]))
                    elements.append(Spacer(1, 12))
                    elements.append(Paragraph(f"Subscribers: {subscribers:,}", styles["Normal"]))
                    elements.append(Paragraph(f"Total Views: {total_views:,}", styles["Normal"]))
                    elements.append(Paragraph(f"Total Videos: {video_count}", styles["Normal"]))
                    elements.append(Spacer(1, 12))
                    
                    ch_df = analytics_df[analytics_df["channel_name"] == channel_name]
                    if not ch_df.empty:
                        avg_views = ch_df["views"].mean()
                        avg_engagement = ch_df["engagement_score"].mean()
                        avg_likes = ch_df["likes"].mean()
                        
                        elements.append(Paragraph(f"Average Views per Video: {int(avg_views):,}", styles["Normal"]))
                        elements.append(Paragraph(f"Average Engagement Score: {avg_engagement:.4f}", styles["Normal"]))
                        elements.append(Paragraph(f"Average Likes per Video: {int(avg_likes):,}", styles["Normal"]))
                        
                        elements.append(Spacer(1, 6))
                        pred_views = ch.get("predicted_views")
                        if pred_views is not None:
                            elements.append(Paragraph(f"<b>Predicted Next Video Views:</b> {int(pred_views):,}", styles["Normal"]))
                        
                        ai_strat = ch.get("ai_strategy")
                        if ai_strat:
                            elements.append(Paragraph(f"<b>AI Strategy Focus:</b> {ai_strat}", styles["Normal"]))
                            
                    elements.append(Spacer(1, 24))

                # Overall Performance KPIs
                elements.append(Paragraph("Overall Performance KPIs", styles["Heading2"]))
                elements.append(Spacer(1, 12))
                elements.append(Paragraph(f"<b>Avg Monthly Views:</b> {avg_monthly_views:,}", styles["Normal"]))
                elements.append(Paragraph(f"<b>Avg Posts/Month:</b> {avg_posts_per_month:.1f}", styles["Normal"]))
                elements.append(Paragraph(f"<b>Overall Engagement Level:</b> {level}", styles["Normal"]))
                cor_str = f"{round(correlation,3)}" if not pd.isna(correlation) else "N/A"
                elements.append(Paragraph(f"<b>Views vs Likes Correlation:</b> {cor_str}", styles["Normal"]))
                elements.append(Spacer(1, 24))

                def add_chart(fig, title):
                    if fig is not None:
                        try:
                            # Reformat colors and layout for white PDF rendering
                            fig.update_layout(template="plotly_white", font=dict(color="black"), paper_bgcolor="white", plot_bgcolor="white")
                            elements.append(Paragraph(title, styles["Heading2"]))
                            img_bytes = fig.to_image(format="png", engine="kaleido", width=700, height=400)
                            elements.append(Image(BytesIO(img_bytes), width=6.5*inch, height=3.7*inch))
                            elements.append(Spacer(1, 24))
                        except Exception as e:
                            elements.append(Paragraph(f"Note: Could not generate {title} chart: {str(e)}", styles["Normal"]))
                            elements.append(Spacer(1, 12))

                # Add all available charts
                add_chart(fig_month, "Monthly Posting Trend")
                add_chart(fig_mv, "Monthly Views Trend")
                add_chart(fig_sc1, "Views vs Likes Relationship")
                add_chart(fig_sc2, "Views vs Comments Relationship")
                add_chart(fig_dd, "Video Duration Distribution")
                add_chart(fig_dv, "Duration vs Views")
                add_chart(fig_de, "Duration vs Engagement")
                add_chart(fig_wc, "Title Keyword Frequency")

                # Visual Insights (Charts) using Plotly and Kaleido
                elements.append(Paragraph("Visual Insights", styles["Heading2"]))
                elements.append(Spacer(1, 12))
                
                # Fetch top N videos per channel to ensure both channels are represented in the graphs
                try:
                    num_channels = len(st.session_state.channels)
                    videos_per_channel = max(5, 10 // num_channels) 
                    top_10_df = analytics_df.sort_values("views", ascending=False).groupby("channel_name").head(videos_per_channel)
                except Exception:
                    top_10_df = analytics_df.sort_values("views", ascending=False).head(10)
                
                if px is not None and not top_10_df.empty:
                    try:
                        # 1. Bar Chart for Views
                        fig_views_pdf = px.bar(
                            top_10_df,
                            x="title",
                            y="views",
                            color="channel_name",
                            title="Top 10 Videos by Views",
                            labels={"title": "Video", "views": "Views", "channel_name": "Channel"}
                        )
                        # Truncate labels for cleaner rendering in PDF
                        fig_views_pdf.update_xaxes(
                            ticktext=[t[:30] + '...' if isinstance(t, str) and len(t) > 30 else t for t in top_10_df["title"]],
                            tickvals=top_10_df["title"],
                            tickangle=45
                        )
                        fig_views_pdf.update_layout(margin=dict(l=60, r=20, t=50, b=120), template="plotly_white", font=dict(color="black"), paper_bgcolor="white", plot_bgcolor="white")
                        
                        img_bytes_views = fig_views_pdf.to_image(format="png", engine="kaleido", width=700, height=400)
                        img_views = Image(BytesIO(img_bytes_views), width=6.5*inch, height=3.7*inch)
                        elements.append(img_views)
                        elements.append(Spacer(1, 24))
                        
                        # 2. Line Chart for Engagement
                        fig_eng_pdf = px.line(
                            top_10_df.sort_values("engagement_score", ascending=False),
                            x="title",
                            y="engagement_score",
                            color="channel_name",
                            title="Engagement Score for Top Videos",
                            labels={"title": "Video", "engagement_score": "Engagement", "channel_name": "Channel"},
                            markers=True
                        )
                        fig_eng_pdf.update_xaxes(
                            ticktext=[t[:30] + '...' if isinstance(t, str) and len(t) > 30 else t for t in top_10_df["title"]],
                            tickvals=top_10_df["title"],
                            tickangle=45
                        )
                        fig_eng_pdf.update_layout(margin=dict(l=60, r=20, t=50, b=120), template="plotly_white", font=dict(color="black"), paper_bgcolor="white", plot_bgcolor="white")
                        
                        img_bytes_eng = fig_eng_pdf.to_image(format="png", engine="kaleido", width=700, height=400)
                        img_eng = Image(BytesIO(img_bytes_eng), width=6.5*inch, height=3.7*inch)
                        elements.append(img_eng)
                        elements.append(Spacer(1, 24))
                    except Exception as e:
                        elements.append(Paragraph(f"Note: Could not generate visual charts due to an error: {str(e)}", styles["Normal"]))
                        elements.append(Spacer(1, 12))

                # Data Table (Top 50 Videos)
                elements.append(Paragraph("Top 50 Videos Data Table", styles["Heading2"]))
                elements.append(Spacer(1, 12))
                
                top_50_df = analytics_df.sort_values("views", ascending=False).head(50)
                
                # Table Headers
                table_data = [["Video Title", "Views", "Likes", "Comments", "Engagement"]]
                
                # Table Body
                for _, row in top_50_df.iterrows():
                    title_full = row.get("title", "")
                    title_trunc = title_full[:35] + "..." if isinstance(title_full, str) and len(title_full) > 35 else title_full
                    
                    table_data.append([
                        title_trunc,
                        f"{int(row.get('views', 0)):,}",
                        f"{int(row.get('likes', 0)):,}",
                        f"{int(row.get('comments', 0)):,}",
                        f"{row.get('engagement_score', 0):.4f}"
                    ])
                
                # ReportLab Table limits configuration
                # colWidths specify width in points. total ~7.5 inches across portrait page but let's be safe.
                t = Table(table_data, colWidths=[3.2*inch, 0.9*inch, 0.8*inch, 0.9*inch, 0.9*inch], repeatRows=1)
                t.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0f172a")),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                    ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                    ('ALIGN', (1,1), (-1,-1), 'RIGHT'), # Align numbers right
                    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0,0), (-1,0), 10),
                    ('BOTTOMPADDING', (0,0), (-1,0), 8),
                    ('TOPPADDING', (0,0), (-1,0), 8),
                    ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#f8fafc")),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                    ('FONTSIZE', (0,1), (-1,-1), 8), # Data font size
                    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#f8fafc"), colors.HexColor("#f1f5f9")])
                ]))
                
                elements.append(t)
                
                doc.build(elements)
                pdf_buffer.seek(0)
                return pdf_buffer.getvalue()

            st.markdown("#### Generate PDF Report")
            if st.button("Generate PDF Report"):
                try:
                    pdf_bytes = generate_pdf()
                    main_channel = st.session_state.channels[0] if st.session_state.channels else {}
                    channel_name = main_channel.get("channel_name", "Channel")
                    
                    if len(st.session_state.channels) > 1:
                        export_name = "Channel_Comparison_Report.pdf"
                    else:
                        export_name = f"{channel_name}_analytics_report.pdf"

                    st.download_button(
                        label="Download Report",
                        data=pdf_bytes,
                        file_name=export_name,
                        mime="application/pdf"
                    )
                    st.success("PDF report generated! Click the button above to download.")
                except Exception as e:
                    st.error(f"Error generating PDF: {str(e)}")

        else:
            st.warning("No valid date data available for analytics.")

    else:
        st.warning("No video data available for analytics.")

else:
    st.info("Load channel data to view advanced analytics.")
