import os
from flask import Flask, render_template, request, jsonify
import yt_dlp

app = Flask(__name__)

# Target the standard Android public downloads directory so it shows up in your file manager
DOWNLOAD_DIR = '/storage/emulated/0/Download'
if not os.path.exists(DOWNLOAD_DIR):
    # Fallback to local app directory if storage permission is not granted yet
    DOWNLOAD_DIR = os.path.join(os.path.expanduser('~'), 'Downloads')
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def handle_download():
    data = request.json
    url = data.get('url')
    media_type = data.get('type') # 'video' or 'audio'

    if not url:
        return jsonify({'status': 'error', 'message': 'URL is required!'}), 400

    # Optimize yt-dlp configurations for Pydroid 3 environment (No FFmpeg engine required)
    ydl_opts = {
        'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
    }

    if media_type == 'audio':
        # Downloads pre-existing raw audio streams natively playable on mobile (.m4a/.webm)
        ydl_opts['format'] = 'bestaudio/best'
    else:
        # Forces a single stream containing pre-merged video and audio to prevent silent video files
        ydl_opts['format'] = 'best'

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            # If audio format extracted was something else, update display path
            title = info.get('title', 'Media File')
            return jsonify({
                'status': 'success', 
                'message': f'Successfully downloaded: "{title}". Check your device Downloads folder!'
            })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    print("Starting server on your phone...")
    print("Open your mobile browser and navigate to: http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
  
