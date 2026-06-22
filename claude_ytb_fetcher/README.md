# YouTube Channel Video Fetcher

A powerful and user-friendly local web application built with **Streamlit** and **yt-dlp**. This tool allows you to scan any public YouTube channel, retrieve a complete list of videos (including Videos, Shorts, and Livestreams), and download them directly to your machine.

## ✨ Features

- **Comprehensive Scanning**: Automatically detects channel URLs and scans all tabs:
  - `Videos` (Standard uploads)
  - `Shorts` (Vertical short-form content)
  - `Live` (Past streams)
- **Deep Scan Mode**: 
  - **Fast Mode**: Quickly lists videos (seconds).
  - **Deep Scan**: Fetches exact upload dates and metadata (slower but more detailed).
- **Download Manager**:
  - Download multiple videos at once.
  - **Select All** feature for full channel backup.
  - Choose formats: **Video (MP4)** or **Audio Only (MP3)**.
- **Data Export**: Export your search results to a CSV file.

## 🚀 Installation & Setup

1. **Prerequisites**
   - Python 3.10 or higher
   - `ffmpeg` (required for audio conversion and video merging)

2. **Install Dependencies**
   Run the following command in your terminal:
   ```bash
   pip install -r requirements.txt
   ```

## 🖥️ How to Run

Navigate to the project directory and launch the Streamlit app:

```bash
streamlit run app.py
```

The app will open in your default web browser at `http://localhost:8501`.

## 📖 Usage Guide

1. **Enter URL**: Paste the link to a YouTube channel (e.g., `https://www.youtube.com/@ChannelName`), playlist, or specific video.
2. **Fetch**: Click "Fetch Videos".
   - Toggle **Deep Scan** if you need exact upload dates (e.g., `2023-12-01` instead of `N/A`).
3. **Download**: 
   - Scroll down to the "Download Videos" section.
   - Select specific videos or check "Select All Videos".
   - Choose your format (MP4 or MP3).
   - Click "Start Download".
   - Files will be saved in the `downloads` folder within this project.

## ⚠️ Limitations

- **Private Videos**: This tool cannot access private or unlisted videos unless they are in a public playlist. It respects YouTube's public access permissions.
- **Deep Scan Speed**: Deep scanning requires an individual network request for every video, so scanning a channel with thousands of videos in this mode will take time.

## 🏗️ Project Structure

```
claude_ytb_fetcher/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── downloads/          # Downloaded videos are saved here
```

## 📄 License

This project is for educational purposes. Please respect YouTube's Terms of Service and copyright laws when downloading content.
