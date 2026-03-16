import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "youtube_analytics.db"


# ==================================================
# DATABASE CONNECTION
# ==================================================
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ==================================================
# INIT DATABASE (PRODUCTION STRUCTURE)
# ==================================================
def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # ---------------- CHANNELS ----------------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS channels (
        channel_id TEXT PRIMARY KEY,
        channel_name TEXT NOT NULL,
        description TEXT,
        subscribers INTEGER NOT NULL,
        total_views INTEGER NOT NULL,
        video_count INTEGER NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # ---------------- VIDEOS ----------------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS videos (
        video_id TEXT PRIMARY KEY,
        channel_id TEXT NOT NULL,
        title TEXT NOT NULL,
        published_at TEXT,
        views INTEGER NOT NULL,
        likes INTEGER NOT NULL,
        comments INTEGER NOT NULL,
        like_rate REAL,
        comment_rate REAL,
        engagement_score REAL,
        FOREIGN KEY (channel_id)
            REFERENCES channels(channel_id)
            ON DELETE CASCADE
    )
    """)

    # INDEX FOR PERFORMANCE
    cur.execute("CREATE INDEX IF NOT EXISTS idx_channel_id ON videos(channel_id);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_views ON videos(views);")

    # ---------------- DASHBOARD STATE ----------------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS dashboard_state (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        channel_id TEXT NOT NULL,
        min_views INTEGER,
        max_views INTEGER,
        sort_order TEXT,
        top_n INTEGER,
        saved_at TEXT NOT NULL,
        FOREIGN KEY (channel_id)
            REFERENCES channels(channel_id)
            ON DELETE CASCADE
    )
    """)

    # ---------------- DASHBOARD SNAPSHOT ----------------
    cur.execute("""
    CREATE TABLE IF NOT EXISTS dashboard_snapshot (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        state_id INTEGER NOT NULL,
        video_id TEXT,
        title TEXT NOT NULL,
        views INTEGER,
        likes INTEGER,
        comments INTEGER,
        like_rate REAL,
        comment_rate REAL,
        engagement_score REAL,
        published_at TEXT,
        FOREIGN KEY (state_id)
            REFERENCES dashboard_state(id)
            ON DELETE CASCADE
    )
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_state_id ON dashboard_snapshot(state_id);")

    conn.commit()
    conn.close()


# ==================================================
# SAVE CHANNEL (NO DUPLICATES EVER)
# ==================================================
def save_channel(channel):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
        INSERT INTO channels
        (channel_id, channel_name, description, subscribers, total_views, video_count)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(channel_id) DO UPDATE SET
            channel_name=excluded.channel_name,
            description=excluded.description,
            subscribers=excluded.subscribers,
            total_views=excluded.total_views,
            video_count=excluded.video_count
        """, (
            channel["channel_id"],
            channel["channel_name"],
            channel.get("description"),
            channel.get("subscribers", 0),
            channel.get("total_views", 0),
            channel.get("video_count", 0)
        ))
    except sqlite3.OperationalError:
        # Fallback for older SQLite or mismatched schema: use INSERT OR REPLACE
        cur.execute("""
        INSERT OR REPLACE INTO channels
        (channel_id, channel_name, description, subscribers, total_views, video_count)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            channel["channel_id"],
            channel["channel_name"],
            channel.get("description"),
            channel.get("subscribers", 0),
            channel.get("total_views", 0),
            channel.get("video_count", 0)
        ))

    conn.commit()
    conn.close()


# ==================================================
# SAVE VIDEOS (UPSERT LOGIC)
# ==================================================
def save_videos(videos_df, channel_id):
    conn = get_connection()
    cur = conn.cursor()

    for _, row in videos_df.iterrows():
        try:
            cur.execute("""
            INSERT INTO videos
            (video_id, channel_id, title, published_at,
             views, likes, comments,
             like_rate, comment_rate, engagement_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(video_id) DO UPDATE SET
                views=excluded.views,
                likes=excluded.likes,
                comments=excluded.comments,
                like_rate=excluded.like_rate,
                comment_rate=excluded.comment_rate,
                engagement_score=excluded.engagement_score
            """, (
                row["video_id"],
                channel_id,
                row["title"],
                str(row["published_at"]),
                int(row.get("views", 0)),
                int(row.get("likes", 0)),
                int(row.get("comments", 0)),
                float(row.get("like_rate", 0.0)),
                float(row.get("comment_rate", 0.0)),
                float(row.get("engagement_score", 0.0))
            ))
        except sqlite3.OperationalError:
            # Fallback for older SQLite or mismatched schema: use INSERT OR REPLACE
            cur.execute("""
            INSERT OR REPLACE INTO videos
            (video_id, channel_id, title, published_at,
             views, likes, comments,
             like_rate, comment_rate, engagement_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row["video_id"],
                channel_id,
                row["title"],
                str(row["published_at"]),
                int(row.get("views", 0)),
                int(row.get("likes", 0)),
                int(row.get("comments", 0)),
                float(row.get("like_rate", 0.0)),
                float(row.get("comment_rate", 0.0)),
                float(row.get("engagement_score", 0.0))
            ))

    conn.commit()
    conn.close()


# ==================================================
# SAVE DASHBOARD STATE
# ==================================================
def save_dashboard_state(channel_id, min_views, max_views, sort_order, top_n):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO dashboard_state
    (channel_id, min_views, max_views, sort_order, top_n, saved_at)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        channel_id,
        min_views,
        max_views,
        sort_order,
        top_n,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    state_id = cur.lastrowid
    conn.commit()
    conn.close()
    return state_id


# ==================================================
# SAVE DASHBOARD SNAPSHOT
# ==================================================
def save_dashboard_snapshot(state_id, df):
    conn = get_connection()
    cur = conn.cursor()

    for _, row in df.iterrows():
        cur.execute("""
        INSERT INTO dashboard_snapshot
        (state_id, video_id, title, views, likes, comments,
         like_rate, comment_rate, engagement_score, published_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            state_id,
            row.get("video_id"),
            row.get("title"),
            row.get("views"),
            row.get("likes"),
            row.get("comments"),
            row.get("like_rate"),
            row.get("comment_rate"),
            row.get("engagement_score"),
            str(row.get("published_at"))
        ))

    conn.commit()
    conn.close()


# ==================================================
# LOAD FUNCTIONS
# ==================================================
def load_dashboard_states():
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM dashboard_state ORDER BY saved_at DESC",
        conn
    )
    conn.close()
    return df


def load_dashboard_snapshot(state_id):
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM dashboard_snapshot WHERE state_id = ?",
        conn,
        params=(state_id,)
    )
    conn.close()
    return df
# --------------------------------------------------
# ADVANCED ANALYTICS QUERIES
# --------------------------------------------------

def get_top_videos(channel_id, limit=10):
    conn = sqlite3.connect(DB_NAME)
    query = """
    SELECT title, views, engagement_score
    FROM videos
    WHERE channel_id = ?
    ORDER BY views DESC
    LIMIT ?
    """
    df = pd.read_sql_query(query, conn, params=(channel_id, limit))
    conn.close()
    return df


def get_monthly_trend(channel_id):
    conn = sqlite3.connect(DB_NAME)
    query = """
    SELECT 
        substr(published_at, 1, 7) AS year_month,
        COUNT(*) AS total_videos,
        SUM(views) AS total_views,
        AVG(engagement_score) AS avg_engagement
    FROM videos
    WHERE channel_id = ?
    GROUP BY year_month
    ORDER BY year_month
    """
    df = pd.read_sql_query(query, conn, params=(channel_id,))
    conn.close()
    return df
