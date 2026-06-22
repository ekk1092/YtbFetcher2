# YouTube Video & Playlist Downloader

A powerful, high-performance, and visually polished local web application built with **Streamlit** and **yt-dlp**. This tool allows you to instantly download single videos/Shorts or scan entire public channels and playlists for bulk-downloading and cataloging.

---

## ✨ Features

### 1. ⚡ Direct Video Downloader (Tab 1)
- **Instant Previews**: Paste a watch link, Shorts link, or share URL to load a clean card preview of the video featuring its thumbnail, title, channel name, duration, and view counts.
- **Real-Time Progress Tracking**: Uses custom progress hooks to update Streamlit's progress bar in real-time, showing the download percentage, transfer speed (MB/s), and estimated time remaining (ETA).
- **Fast Downloading**: Downloads MP4 (Video) or extracts MP3 (Audio only) using high-performance defaults.

### 2. 📁 Channel & Playlist Scanner (Tab 2)
- **Multi-Tab Scraper**: Scrapes all public content on a channel root (Videos, Shorts, and Live Streams) and handles empty tabs gracefully.
- **Deep Scan Mode**: 
  - **Fast Scan**: Instantly retrieves a list of video titles and links.
  - **Deep Scan**: Queries full metadata for exact upload dates and comprehensive details.
- **Bulk Downloading**: Choose specific videos or use **Select All** to perform full-channel backups.
- **CSV Export**: Save your search results list as a CSV spreadsheet.

### 3. Premium Interface & Core Optimizations
- **Glow & Glassmorphism Aesthetics**: Premium dark-mode layout with red-to-dark-red gradient accents, smooth button transitions, hover transformations, card designs, and badges.
- **Automatic Folder Management**: Ensures the save directory exists before downloading, auto-creating it if needed.
- **No Console Noise**: Suppresses redundant warnings, stderr logs, and deprecated JavaScript runtime alerts by automatically linking to your system's Node.js binary.

---

## 🚀 Installation & Setup

1. **Prerequisites**
   - Python 3.8 or higher.
   - Node.js (highly recommended to avoid `yt-dlp` JavaScript runtime alerts).
   - `ffmpeg` (required for audio extraction and format merging).

2. **Create & Activate a Virtual Environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
   > On Windows, use `.venv\Scripts\activate` instead.

3. **Install Dependencies**
   Run the installation command specifying the correct path to the requirements file:
   ```bash
   pip install -r youtube_fetcher/requirements.txt
   ```

---

## 🖥️ How to Run

Activate your virtual environment and run the application from the root directory:
```bash
streamlit run youtube_fetcher/app.py
```

The app will open in your default browser at `http://localhost:8501`.

---

## 📖 Usage Guide

1. **Direct Video Downloader**:
   - Paste a YouTube URL.
   - Wait for the card preview to load.
   - Select your format (MP4 or MP3) and set your custom **Save Location** (defaults to `/Users/lordem/Desktop/Videos/KS`).
   - Click **Start Download** and monitor the live progress speed and ETA.

2. **Channel/Playlist Scanner**:
   - Paste a channel link (e.g., `https://www.youtube.com/@ChannelName`) or playlist link.
   - Click **Fetch Videos**.
   - Review and search the resulting dataset.
   - Check the videos you want to backup, select the output format, configure the save path, and click **Start Bulk Download**.

---

## 📄 License
This project is for educational and personal archive purposes. Please respect YouTube's Terms of Service and copyright regulations.
