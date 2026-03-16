from googleapiclient.discovery import build
import streamlit as st
import re

YOUTUBE_API_KEY = st.secrets["YOUTUBE_API_KEY"]

def get_youtube_service():
    return build("youtube", "v3", developerKey=YOUTUBE_API_KEY)


def resolve_channel_id(input_str):
    """
    Attempts to resolve a user input into a valid YouTube Channel ID.
    Supports raw IDs, Handles (@name), full URLs, or generic search terms.
    """
    if not input_str:
        return None
        
    input_str = input_str.strip()
    youtube = get_youtube_service()

    # 1. Is it already a raw channel ID? (Usually starts with UC and is 24 chars)
    if input_str.startswith("UC") and len(input_str) == 24 and " " not in input_str:
        return input_str

    # 2. Is it a URL?
    if "youtube.com" in input_str or "youtu.be" in input_str:
        # Check for /channel/UC...
        match = re.search(r'(?:/channel/)(UC[\w-]{22})', input_str)
        if match:
            return match.group(1)
        
        # Check for /@handle
        match = re.search(r'(?:/@)([\w.-]+)', input_str)
        if match:
            input_str = "@" + match.group(1)
        
        # Check for /c/ or /user/
        match = re.search(r'(?:/c/|/user/)([\w.-]+)', input_str)
        if match:
            input_str = match.group(1)

    # 3. Use YouTube Search API to find the channel
    try:
        request = youtube.search().list(
            part="snippet",
            q=input_str,
            type="channel",
            maxResults=1
        )
        response = request.execute()
        if response.get("items"):
            return response["items"][0]["snippet"]["channelId"]
    except Exception as e:
        st.error(f"Error resolving channel: {e}")
        
    return None


def parse_iso8601_duration(duration_str):
    """
    Parses a YouTube API ISO8601 duration string like 'PT15M33S' into total seconds.
    """
    if not duration_str: return 0
    hours = 0
    minutes = 0
    seconds = 0
    match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_str)
    if match:
        hours = int(match.group(1)) if match.group(1) else 0
        minutes = int(match.group(2)) if match.group(2) else 0
        seconds = int(match.group(3)) if match.group(3) else 0
    return hours * 3600 + minutes * 60 + seconds


def get_channel_details(channel_id):
    youtube = get_youtube_service()
    request = youtube.channels().list(
        part="snippet,statistics",
        id=channel_id
    )
    response = request.execute()

    # Handle API errors or invalid channel IDs
    if "error" in response or "items" not in response or not response["items"]:
        return None

    ch = response["items"][0]
    profile_pic = ch["snippet"].get("thumbnails", {}).get("default", {}).get("url", "")
    return {
        "channel_id": channel_id,
        "channel_name": ch["snippet"]["title"],
        "description": ch["snippet"]["description"],
        "profile_pic": profile_pic,
        "subscribers": int(ch["statistics"].get("subscriberCount", 0)),
        "total_views": int(ch["statistics"].get("viewCount", 0)),
        "video_count": int(ch["statistics"].get("videoCount", 0)),
    }


def get_channel_videos(channel_id, max_results=50):
    youtube = get_youtube_service()
    videos = []
    page_token = None

    while len(videos) < max_results:
        request = youtube.search().list(
            part="snippet",
            channelId=channel_id,
            maxResults=50,
            type="video",
            order="date",
            pageToken=page_token
        )
        response = request.execute()

        # Handle API errors or missing items
        if "error" in response or "items" not in response:
            break

        for item in response["items"]:
            videos.append({
                "video_id": item["id"]["videoId"],
                "title": item["snippet"]["title"],
                "published_at": item["snippet"]["publishedAt"]
            })

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return videos[:max_results]


def get_video_statistics(video_ids):
    youtube = get_youtube_service()
    stats = {}

    for i in range(0, len(video_ids), 50):
        request = youtube.videos().list(
            part="statistics,contentDetails",
            id=",".join(video_ids[i:i+50])
        )
        response = request.execute()

        # Handle API errors or missing items
        if "error" in response or "items" not in response:
            continue

        for item in response["items"]:
            s = item.get("statistics", {})
            cd = item.get("contentDetails", {})
            raw_duration = cd.get("duration", "")
            duration_sec = parse_iso8601_duration(raw_duration)

            stats[item["id"]] = {
                "views": int(s.get("viewCount", 0)),
                "likes": int(s.get("likeCount", 0)),
                "comments": int(s.get("commentCount", 0)),
                "duration_seconds": duration_sec
            }

    return stats
