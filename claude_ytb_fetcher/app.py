"""
YouTube Channel Video Fetcher

A Streamlit application to scan YouTube channels, list all public videos,
and download them locally as MP4 or MP3.
"""

from pathlib import Path
from typing import Any
import shutil

import pandas as pd
import streamlit as st
import yt_dlp

# =============================================================================
# Constants
# =============================================================================

FORMAT_VIDEO = "Video (MP4)"
FORMAT_AUDIO = "Audio Only (MP3)"
DOWNLOAD_DIR = Path(__file__).parent / "downloads"

CHANNEL_TABS = ("/videos", "/shorts", "/streams", "/playlists", "/featured", "/community")
CHANNEL_INDICATORS = ("/@", "/channel/", "/user/", "/c/")

# =============================================================================
# Helper Functions
# =============================================================================


class MyLogger:
    def debug(self, msg):
        pass
    def warning(self, msg):
        pass
    def error(self, msg):
        pass

def fetch_entries(ydl: yt_dlp.YoutubeDL, target_url: str) -> list[dict[str, Any]]:
    """
    Extract video entries from a given YouTube URL.

    Args:
        ydl: An initialized YoutubeDL instance.
        target_url: The YouTube URL to extract from.

    Returns:
        A list of video entry dictionaries, or an empty list on failure.
    """
    try:
        info = ydl.extract_info(target_url, download=False)
        if info and "entries" in info:
            return list(info["entries"])
        return [info] if info else []
    except Exception:
        return []


def is_channel_root(url: str) -> bool:
    """
    Determine if a URL points to a YouTube channel root (not a specific tab).

    Args:
        url: The YouTube URL to check.

    Returns:
        True if URL is a channel root, False otherwise.
    """
    if "youtube.com/" not in url:
        return False
    if not any(indicator in url for indicator in CHANNEL_INDICATORS):
        return False
    if any(tab in url for tab in CHANNEL_TABS):
        return False
    return True


def get_videos(url: str, deep_scan: bool) -> list[dict[str, Any]]:
    """
    Fetch all videos from a YouTube URL.

    For channel root URLs, this scans Videos, Shorts, and Streams tabs.
    For other URLs (playlists, specific tabs), it fetches directly.

    Args:
        url: The YouTube URL to scan.
        deep_scan: If True, fetches full metadata (slower). If False, uses flat extraction.

    Returns:
        A list of video entry dictionaries.
    """
    node_path = shutil.which("node") or "/usr/local/bin/node"
    ydl_opts = {
        "extract_flat": not deep_scan,
        "quiet": True,
        "ignoreerrors": True,
        "no_warnings": True,
        "logger": MyLogger(),
        "js_runtimes": {"node": {"path": node_path}} if node_path else {"node": None},
    }

    spinner_msg = "Fetching videos..."
    if deep_scan:
        spinner_msg += " (Deep Scan active - this will take longer)"

    try:
        with st.spinner(spinner_msg):
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                if is_channel_root(url):
                    return _scan_channel_tabs(ydl, url)
                return fetch_entries(ydl, url)
    except Exception as e:
        st.error(f"Failed to fetch videos: {e}")
        return []


def _scan_channel_tabs(ydl: yt_dlp.YoutubeDL, url: str) -> list[dict[str, Any]]:
    """
    Scan all relevant tabs of a YouTube channel.

    Args:
        ydl: An initialized YoutubeDL instance.
        url: The channel root URL.

    Returns:
        A deduplicated list of video entries from all tabs.
    """
    base_url = url.rstrip("/")
    status_text = st.empty()
    all_entries: list[dict[str, Any]] = []

    tabs = [
        ("Videos", "/videos"),
        ("Live/Streams", "/streams"),
        ("Shorts", "/shorts"),
    ]

    for tab_name, tab_path in tabs:
        status_text.text(f"Scanning {tab_name} tab...")
        entries = fetch_entries(ydl, f"{base_url}{tab_path}")
        all_entries.extend(entries)

    status_text.empty()

    # Deduplicate by video ID
    unique_entries: dict[str, dict[str, Any]] = {}
    for entry in all_entries:
        if entry and entry.get("id"):
            unique_entries[entry["id"]] = entry

    if unique_entries:
        return list(unique_entries.values())

    # Fallback to original URL if tabs yielded nothing
    return fetch_entries(ydl, url)


def format_upload_date(raw_date: str | None) -> str:
    """
    Format a raw yt-dlp date string (YYYYMMDD) to readable format (YYYY-MM-DD).

    Args:
        raw_date: The raw date string from yt-dlp.

    Returns:
        Formatted date string or 'N/A' if invalid.
    """
    if raw_date and len(raw_date) == 8:
        return f"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:]}"
    return "N/A"


def extract_video_url(video: dict[str, Any]) -> str:
    """
    Extract the best available URL from a video entry.

    Args:
        video: A video entry dictionary from yt-dlp.

    Returns:
        The video URL, or 'N/A' if not found.
    """
    video_url = video.get("webpage_url") or video.get("url")
    if not video_url and video.get("id"):
        video_url = f"https://www.youtube.com/watch?v={video.get('id')}"
    return video_url if video_url else "N/A"


def fix_url(url: str) -> str:
    """
    Ensure a URL is a full YouTube watch URL.

    Args:
        url: The URL or video ID.

    Returns:
        A full YouTube URL.
    """
    if url and "youtube.com" not in url and "youtu.be" not in url:
        return f"https://www.youtube.com/watch?v={url}"
    return url


def process_video_entries(
    videos: list[dict[str, Any]], deep_scan: bool
) -> tuple[pd.DataFrame, dict[str, str]]:
    """
    Process raw video entries into a DataFrame and options dict for the UI.

    Args:
        videos: List of video entry dicts from yt-dlp.
        deep_scan: Whether deep scan mode was used.

    Returns:
        A tuple of (DataFrame for display, dict mapping labels to URLs).
    """
    video_data: list[dict[str, Any]] = []
    video_options: dict[str, str] = {}

    for video in videos:
        if not video:
            continue

        formatted_date = format_upload_date(video.get("upload_date"))
        video_url = extract_video_url(video)
        title = video.get("title", "N/A")

        # Label for dropdown
        label = f"{title} ({formatted_date})" if deep_scan else title
        video_options[label] = video_url

        row: dict[str, Any] = {
            "Title": title,
            "URL": video_url,
            "Duration (s)": video.get("duration", "N/A"),
            "View Count": video.get("view_count", "N/A"),
        }
        if deep_scan:
            row["Upload Date"] = formatted_date

        video_data.append(row)

    df = pd.DataFrame(video_data)
    if "URL" in df.columns:
        df["URL"] = df["URL"].apply(fix_url)

    return df, video_options


def download_videos(
    selected_labels: list[str],
    video_options: dict[str, str],
    download_mode: str,
) -> None:
    """
    Download selected videos using yt-dlp.

    Args:
        selected_labels: List of video labels selected by the user.
        video_options: Dict mapping labels to video URLs.
        download_mode: Either FORMAT_VIDEO or FORMAT_AUDIO.
    """
    # Ensure download directory exists
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

    progress_bar = st.progress(0)
    status_text = st.empty()

    for idx, label in enumerate(selected_labels):
        video_url = video_options.get(label)
        if not video_url or video_url == "N/A":
            st.error(f"Cannot download '{label}': Invalid URL")
            continue

        status_text.text(f"Downloading: {label}...")

        try:
            node_path = shutil.which("node") or "/usr/local/bin/node"
            ydl_opts: dict[str, Any] = {
                "outtmpl": str(DOWNLOAD_DIR / "%(title)s.%(ext)s"),
                "quiet": True,
                "no_warnings": True,
                "logger": MyLogger(),
                "js_runtimes": {"node": {"path": node_path}} if node_path else {"node": None},
            }

            if download_mode == FORMAT_AUDIO:
                ydl_opts["format"] = "bestaudio/best"
                ydl_opts["postprocessors"] = [
                    {
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }
                ]
            else:
                ydl_opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_url])

        except Exception as e:
            st.error(f"Error downloading '{label}': {e}")

        progress_bar.progress((idx + 1) / len(selected_labels))

    status_text.success(f"Downloads complete! Files saved to `{DOWNLOAD_DIR}` folder.")


# =============================================================================
# Streamlit Page Configuration
# =============================================================================

st.set_page_config(
    page_title="YouTube Channel Video Fetcher",
    page_icon="📹",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stButton>button {
            width: 100%;
            background-color: #FF0000;
            color: white;
        }
        .stDataFrame {
            width: 100%;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# =============================================================================
# Main UI
# =============================================================================

st.title("📹 YouTube Channel Video Fetcher")
st.markdown("Enter a YouTube channel or playlist URL to retrieve a list of all accessible videos.")

# Input Section
url = st.text_input(
    "YouTube Channel/Playlist URL",
    placeholder="https://www.youtube.com/@ChannelName/videos",
)
deep_scan = st.checkbox(
    "Deep Scan (Slower, but retrieves exact upload dates and more details)",
    value=False,
)

# Session State
st.session_state.setdefault("videos", [])

# Fetch Button
if st.button("Fetch Videos"):
    if not url:
        st.warning("Please enter a URL.")
    elif not url.startswith("http"):
        st.error("Invalid URL. Please enter a valid YouTube link starting with 'http'.")
    else:
        st.session_state.videos = []
        fetched_videos = get_videos(url, deep_scan)

        if fetched_videos:
            st.success(f"Found {len(fetched_videos)} videos!")
            st.session_state.videos = fetched_videos
        else:
            st.warning("No videos found. Make sure the link is correct and the channel has public videos.")

# Display Results
if st.session_state.videos:
    df, video_options = process_video_entries(st.session_state.videos, deep_scan)

    st.dataframe(
        df,
        column_config={
            "URL": st.column_config.LinkColumn("Video Link"),
            "View Count": st.column_config.NumberColumn("Views"),
        },
        width="stretch",
    )


    # CSV Export
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download CSV List",
        csv,
        "youtube_videos.csv",
        "text/csv",
        key="download-csv",
    )

    # Download Section
    st.markdown("---")
    st.subheader("⬇️ Download Videos")

    download_mode = st.radio("Download Type", [FORMAT_VIDEO, FORMAT_AUDIO])

    all_options = list(video_options.keys())
    container = st.container()
    select_all = st.checkbox("Select All Videos")

    if select_all:
        selected_labels = container.multiselect(
            "Select videos to download", all_options, default=all_options
        )
    else:
        selected_labels = container.multiselect("Select videos to download", all_options)

    if st.button("Start Download"):
        if selected_labels:
            download_videos(selected_labels, video_options, download_mode)
        else:
            st.warning("Please select at least one video.")

# Footer
st.markdown("---")
st.caption(
    "Note: This tool uses `yt-dlp` to fetch metadata. It can find public videos and "
    "unlisted videos properly linked in playlists, but cannot access private videos."
)
