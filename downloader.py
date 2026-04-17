import streamlit as st
import yt_dlp
import os

st.set_page_config(page_title="Advanced YouTube Downloader", page_icon="🎬")

# ---------------- UI ---------------- #
st.title("🎬 Advanced YouTube Downloader")

video_url = st.text_input("🔗 Enter YouTube URL")

col1, col2 = st.columns(2)

with col1:
    format_choice = st.selectbox("🎧 Format", ["mp4", "mp3"])

with col2:
    quality = st.selectbox(
        "📺 Quality",
        ["best", "1080p", "720p", "480p", "360p", "240p", "144p"]
    )

save_folder = st.text_input("📁 Save Folder", os.path.join("D:/", "downloads"))

playlist_option = st.checkbox("📂 Download Playlist")

progress_bar = st.progress(0)
status_text = st.empty()

# ---------------- Progress Hook ---------------- #
def progress_hook(d):
    if d['status'] == 'downloading':
        try:
            percent = float(d['_percent_str'].replace('%', '').strip())
            progress_bar.progress(min(int(percent), 100))
            status_text.text(f"⬇️ Downloading... {percent:.1f}%")
        except:
            pass

    elif d['status'] == 'finished':
        status_text.text("✅ Download finished, processing...")

# ---------------- Quality Logic ---------------- #
def get_format_string(quality):
    if quality == "best":
        return "bestvideo+bestaudio/best"

    height = quality.replace("p", "")
    return f"bestvideo[height<={height}]+bestaudio/best"

# ---------------- Download Function ---------------- #
def download_video(url, save_path, format_choice, quality, playlist):
    if not os.path.exists(save_path):
        os.makedirs(save_path)

    ydl_opts = {
        'outtmpl': f'{save_path}/%(title)s.%(ext)s',
        'progress_hooks': [progress_hook],
        'noplaylist': not playlist,
    }

    if format_choice == "mp4":
        ydl_opts.update({
            'format': get_format_string(quality),
            'merge_output_format': 'mp4',
        })

    else:  # MP3
        ydl_opts.update({
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        })

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        st.info(f"🎥 Title: {info.get('title', 'Unknown')}")

        ydl.download([url])

# ---------------- Button ---------------- #
if st.button("🚀 Download Now"):
    if not video_url:
        st.error("❌ Please enter a URL")
    else:
        try:
            progress_bar.progress(0)
            status_text.info("⏳ Starting download...")

            download_video(video_url, save_folder, format_choice, quality, playlist_option)

            progress_bar.progress(100)
            status_text.success("🎉 Download Completed!")

        except Exception as e:
            st.error(f"❌ Error: {str(e)}")