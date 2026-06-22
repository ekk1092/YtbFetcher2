import streamlit as st
import yt_dlp
import pandas as pd
import datetime
import os
import shutil

# Page configuration
st.set_page_config(
    page_title="YouTube Video & Playlist Downloader",
    page_icon="📹",
    layout="wide"
)

# Custom CSS for a premium, modern aesthetic
st.markdown("""
<style>
    /* Styling buttons */
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #FF0000 0%, #B30000 100%);
        color: white;
        font-weight: 700;
        border-radius: 8px;
        border: none;
        padding: 10px 20px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #FF3333 0%, #CC0000 100%);
        box-shadow: 0 4px 15px rgba(255, 0, 0, 0.4);
        transform: translateY(-2px);
    }
    /* Dataframe stretch */
    .stDataFrame {
        width: 100%;
    }
    /* Video card styling */
    .video-card {
        background-color: #121212;
        padding: 24px;
        border-radius: 12px;
        border: 1px solid #292929;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }
    .title-text {
        font-size: 22px;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 6px;
        line-height: 1.3;
    }
    .uploader-text {
        font-size: 16px;
        font-weight: 500;
        color: #FF4444;
        margin-bottom: 16px;
    }
    .stat-badge {
        background-color: #262626;
        color: #E0E0E0;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: 500;
        margin-right: 10px;
        display: inline-block;
        border: 1px solid #3d3d3d;
    }
</style>
""", unsafe_allow_html=True)

class MyLogger:
    def debug(self, msg):
        pass
    def warning(self, msg):
        pass
    def error(self, msg):
        pass

def fetch_entries(ydl, target_url):
    try:
        info = ydl.extract_info(target_url, download=False)
        if info and 'entries' in info:
            return list(info['entries'])
        return [info] if info else []
    except Exception:
        return []

def get_videos(url, deep_scan):
    node_path = shutil.which('node') or '/usr/local/bin/node'
    ydl_opts = {
        'extract_flat': not deep_scan,
        'quiet': True,
        'ignoreerrors': True,
        'no_warnings': True,
        'logger': MyLogger(),
        'js_runtimes': {'node': {'path': node_path}} if node_path else {'node': None},
    }
    
    # Check if this is a channel URL (simple heuristic)
    is_channel_root = False
    if 'youtube.com/' in url:
        if '/@' in url or '/channel/' in url or '/user/' in url or '/c/' in url:
            if not any(sub in url for sub in ['/videos', '/shorts', '/streams', '/playlists', '/featured', '/community']):
                is_channel_root = True

    with st.spinner(f"Fetching videos... {'(Deep Scan active - this will take longer)' if deep_scan else ''}"):
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            all_entries = []
            
            if is_channel_root:
                status_text = st.empty()
                
                # 1. Videos
                status_text.text("Scanning Videos tab...")
                v_entries = fetch_entries(ydl, f"{url.rstrip('/')}/videos")
                all_entries.extend(v_entries)
                
                # 2. Streams (Live)
                status_text.text("Scanning Live/Streams tab...")
                l_entries = fetch_entries(ydl, f"{url.rstrip('/')}/streams")
                all_entries.extend(l_entries)
                
                # 3. Shorts
                status_text.text("Scanning Shorts tab...")
                s_entries = fetch_entries(ydl, f"{url.rstrip('/')}/shorts")
                all_entries.extend(s_entries)
                
                status_text.empty()
                
                unique_entries = {}
                for entry in all_entries:
                    if entry and entry.get('id'):
                        unique_entries[entry['id']] = entry
                
                if unique_entries:
                    return list(unique_entries.values())
                else: 
                     return fetch_entries(ydl, url)
            else:
                return fetch_entries(ydl, url)

def get_single_video_info(url):
    node_path = shutil.which('node') or '/usr/local/bin/node'
    ydl_opts = {
        'extract_flat': True,
        'quiet': True,
        'no_warnings': True,
        'logger': MyLogger(),
        'js_runtimes': {'node': {'path': node_path}} if node_path else {'node': None},
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(url, download=False)
            return info
        except Exception:
            return None

st.title("📹 YouTube Video & Playlist Downloader")
st.markdown("Enter a URL below to download videos directly or scan full channels/playlists.")

tab1, tab2 = st.tabs(["⚡ Direct Video Downloader", "📁 Channel & Playlist Scanner"])

with tab1:
    st.subheader("Download a Single Video / Short")
    st.markdown("Paste a YouTube watch link, Shorts link, or share URL to download it directly.")
    
    direct_url = st.text_input("YouTube Video URL", placeholder="https://www.youtube.com/watch?v=...", key="direct_url")
    
    if direct_url:
        if not direct_url.startswith("http"):
            st.error("Please enter a valid URL.")
        else:
            with st.spinner("Retrieving video details..."):
                info = get_single_video_info(direct_url)
            
            if info:
                st.markdown('<div class="video-card">', unsafe_allow_html=True)
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    thumbnail = info.get('thumbnail')
                    if thumbnail:
                        st.image(thumbnail, use_container_width=True)
                    else:
                        st.info("No thumbnail available")
                
                with col2:
                    st.markdown(f'<div class="title-text">{info.get("title", "Unknown Title")}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="uploader-text">👤 {info.get("uploader", "Unknown Channel")}</div>', unsafe_allow_html=True)
                    
                    duration_s = info.get('duration')
                    duration_str = str(datetime.timedelta(seconds=duration_s)) if duration_s else "Unknown duration"
                    views = info.get('view_count')
                    views_str = f"{views:,} views" if views else "Unknown views"
                    
                    st.markdown(
                        f'<span class="stat-badge">⏱️ {duration_str}</span>'
                        f'<span class="stat-badge">👁️ {views_str}</span>',
                        unsafe_allow_html=True
                    )
                st.markdown('</div>', unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Download Options
                col_opt1, col_opt2 = st.columns([1, 1])
                with col_opt1:
                    direct_mode = st.radio("Download Type", ["Video (MP4)", "Audio Only (MP3)"], key="direct_mode")
                with col_opt2:
                    download_path = st.text_input("Save Location", value="/Users/lordem/Desktop/CodingProjects/YtbFetcher/downloads", key="direct_save_path")
                
                if st.button("Start Download", key="direct_download_start"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    os.makedirs(download_path, exist_ok=True)
                    node_path = shutil.which('node') or '/usr/local/bin/node'
                    
                    # Create progress hook to update st.progress in real time
                    def progress_hook(d):
                        if d['status'] == 'downloading':
                            total = d.get('total_bytes') or d.get('total_bytes_estimate')
                            downloaded = d.get('downloaded_bytes', 0)
                            if total:
                                percent = downloaded / total
                                percent = max(0.0, min(1.0, percent))
                                progress_bar.progress(percent)
                                speed = d.get('_speed_str', 'N/A')
                                eta = d.get('_eta_str', 'N/A')
                                status_text.text(f"Downloading: {percent:.1%} (Speed: {speed}, ETA: {eta})")
                        elif d['status'] == 'finished':
                            progress_bar.progress(1.0)
                            status_text.text("Download complete! Finalizing file...")
                    
                    try:
                        ydl_opts_download = {
                            'outtmpl': f'{download_path}/%(title)s.%(ext)s',
                            'quiet': True,
                            'no_warnings': True,
                            'logger': MyLogger(),
                            'js_runtimes': {'node': {'path': node_path}} if node_path else {'node': None},
                            'progress_hooks': [progress_hook],
                        }
                        
                        if direct_mode == "Audio Only (MP3)":
                            ydl_opts_download['format'] = 'bestaudio/best'
                            ydl_opts_download['postprocessors'] = [{
                                'key': 'FFmpegExtractAudio',
                                'preferredcodec': 'mp3',
                                'preferredquality': '192',
                            }]
                        else:
                            ydl_opts_download['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
                        
                        status_text.text("Initializing download...")
                        with yt_dlp.YoutubeDL(ydl_opts_download) as ydl:
                            ydl.download([direct_url])
                            
                        status_text.success(f"Success! Saved to `{download_path}` folder.")
                        
                    except Exception as e:
                        progress_bar.progress(0)
                        status_text.error(f"Error: {str(e)}")
            else:
                st.error("Unable to load video details. Check URL or network connection.")

with tab2:
    st.subheader("Scan YouTube Channel or Playlist")
    st.markdown("Scan a channel or playlist to fetch, filter, and bulk-download multiple videos.")
    
    url = st.text_input("YouTube Channel/Playlist URL", placeholder="https://www.youtube.com/@ChannelName/videos", key="channel_url")
    deep_scan = st.checkbox("Deep Scan (Slower, but retrieves exact upload dates and more details)", value=False, key="deep_scan_check")
    
    if 'videos' not in st.session_state:
        st.session_state.videos = []
        
    if st.button("Fetch Videos", key="fetch_videos_btn"):
        if url:
            st.session_state.videos = []
            fetched_videos = get_videos(url, deep_scan)
            if fetched_videos:
                st.success(f"Found {len(fetched_videos)} videos!")
                st.session_state.videos = fetched_videos
            else:
                st.warning("No videos found. Make sure the link is correct and the channel has public videos.")
        else:
            st.warning("Please enter a URL.")

    # Display results if available
    if st.session_state.videos:
        videos = st.session_state.videos
        video_data = []
        video_options = {}
        
        for i, v in enumerate(videos):
            if v:
                raw_date = v.get('upload_date')
                formatted_date = "N/A"
                if raw_date and len(raw_date) == 8:
                    formatted_date = f"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:]}"
                
                video_url = v.get('webpage_url') or v.get('url')
                if not video_url and v.get('id'):
                    video_url = f"https://www.youtube.com/watch?v={v.get('id')}"
                
                title = v.get('title', 'N/A')
                label = f"{title} ({formatted_date})" if deep_scan else title
                video_options[label] = video_url
                
                row = {
                    'Title': title,
                    'URL': video_url if video_url else 'N/A',
                    'Duration (s)': v.get('duration'),
                    'View Count': v.get('view_count'),
                }
                if deep_scan:
                    row['Upload Date'] = formatted_date
                video_data.append(row)
        
        df = pd.DataFrame(video_data)
        
        def fix_url(u):
            if u and 'youtube.com' not in u and 'youtu.be' not in u:
                return f"https://www.youtube.com/watch?v={u}"
            return u
            
        df['URL'] = df['URL'].apply(fix_url)
        
        st.dataframe(
            df,
            column_config={
                "URL": st.column_config.LinkColumn("Video Link"),
                "View Count": st.column_config.NumberColumn("Views"),
            },
            width='stretch'
        )
        
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "Download CSV List",
            csv,
            "youtube_videos.csv",
            "text/csv",
            key='download-csv'
        )

        st.markdown("---")
        st.subheader("⬇️ Download Videos")
        
        download_mode = st.radio("Download Type", ["Video (MP4)", "Audio Only (MP3)"], key="bulk_download_mode")
        
        all_options = list(video_options.keys())
        container = st.container()
        all_chk = st.checkbox("Select All Videos", key="select_all_chk")
        
        if all_chk:
            selected_labels = container.multiselect("Select videos to download", all_options, default=all_options, key="bulk_select")
        else:
            selected_labels = container.multiselect("Select videos to download", all_options, key="bulk_select")
            
        bulk_download_path = st.text_input("Save Location", value="/Users/lordem/Desktop/Videos/KS", key="bulk_save_path")
        
        if st.button("Start Bulk Download", key="bulk_download_start"):
            if selected_labels:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                os.makedirs(bulk_download_path, exist_ok=True)
                node_path = shutil.which('node') or '/usr/local/bin/node'
                
                for idx, label in enumerate(selected_labels):
                    video_url = video_options[label]
                    if not video_url or video_url == 'N/A':
                        st.error(f"Cannot download {label}: Invalid URL")
                        continue
                        
                    status_text.text(f"Downloading {idx+1}/{len(selected_labels)}: {label}...")
                    
                    try:
                        ydl_opts_download = {
                            'outtmpl': f'{bulk_download_path}/%(title)s.%(ext)s',
                            'quiet': True,
                            'no_warnings': True,
                            'logger': MyLogger(),
                            'js_runtimes': {'node': {'path': node_path}} if node_path else {'node': None},
                        }
                        
                        if download_mode == "Audio Only (MP3)":
                            ydl_opts_download['format'] = 'bestaudio/best'
                            ydl_opts_download['postprocessors'] = [{
                                'key': 'FFmpegExtractAudio',
                                'preferredcodec': 'mp3',
                                'preferredquality': '192',
                            }]
                        else:
                            ydl_opts_download['format'] = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
                        
                        with yt_dlp.YoutubeDL(ydl_opts_download) as ydl:
                            ydl.download([video_url])
                            
                    except Exception as e:
                        st.error(f"Error downloading {label}: {str(e)}")
                    
                    progress_bar.progress((idx + 1) / len(selected_labels))
                    
                status_text.success(f"Downloads complete! Files saved to `{bulk_download_path}` folder.")
            else:
                st.warning("Please select at least one video.")

st.markdown("---")
st.caption("Note: This tool uses `yt-dlp` to fetch metadata. It can find public videos and unlisted videos properly linked in playlists, but cannot access private videos.")
