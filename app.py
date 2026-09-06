from flask import Flask, request, jsonify, render_template_string, Response, stream_with_context
import requests
import re
import datetime

app = Flask(__name__)

HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>⚡ Video Download ⚡</title>
  <link rel="manifest" href="/manifest.json" />
  <meta name="theme-color" content="#ff0050" />
  <style>
    :root {
      --bg-color: #030305;
      --card-bg: rgba(18, 18, 24, 0.85);
      --border-color: rgba(255, 255, 255, 0.08);
      --neon-cyan: #00f2fe;
      --neon-pink: #ff0050;
      --neon-red: #ff2a5f;
      --text-main: #f0f6fc;
      --text-muted: #8b949e;
      --error-red: #ff4d4d;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      -webkit-tap-highlight-color: transparent;
    }

    body {
      background: radial-gradient(circle at top left, #1a0010, transparent 40%),
                  radial-gradient(circle at bottom right, #001a20, transparent 40%),
                  var(--bg-color);
      color: var(--text-main);
      display: flex;
      justify-content: center;
      align-items: flex-start;
      min-height: 100vh;
      padding: 1.5rem 1rem;
    }

    .app-card {
      background: var(--card-bg);
      backdrop-filter: blur(16px);
      border: 1px solid var(--border-color);
      border-radius: 18px;
      width: 100%;
      max-width: 480px;
      padding: 1.5rem;
      box-shadow: 0 10px 30px rgba(0,0,0,0.5), 0 0 20px rgba(255, 0, 80, 0.15);
    }

    .top-bar {
      display: flex;
      justify-content: flex-end; /* Pushed to right since install is gone */
      align-items: center;
      margin-bottom: 1.5rem;
    }

    .icon-btn {
      background: rgba(255, 255, 255, 0.03);
      border: 1px solid var(--neon-pink);
      color: var(--neon-pink);
      padding: 0.55rem 0.85rem;
      border-radius: 8px;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.4rem;
      font-size: 0.85rem;
      font-weight: 600;
      transition: all 0.15s cubic-bezier(0.4, 0, 0.2, 1);
      box-shadow: 0 0 10px rgba(255, 0, 80, 0.2);
    }

    .icon-btn:active {
      transform: scale(0.92);
      filter: brightness(1.3);
    }

    .icon-btn svg {
      width: 16px;
      height: 16px;
      stroke: currentColor;
      stroke-width: 2.2;
      fill: none;
    }

    .title {
      font-size: 1.4rem;
      font-weight: 800;
      text-align: center;
      margin-bottom: 1.25rem;
      text-transform: uppercase;
      letter-spacing: 1.5px;
      background: linear-gradient(90deg, var(--neon-cyan), var(--neon-pink), var(--neon-red));
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      filter: drop-shadow(0 0 8px rgba(255, 0, 80, 0.3));
    }

    .input-group {
      margin-bottom: 1.25rem;
    }

    .input-group label {
      display: block;
      font-size: 0.8rem;
      color: var(--text-muted);
      margin-bottom: 0.4rem;
      font-weight: 600;
    }

    .input-wrapper {
      position: relative;
      display: flex;
      align-items: center;
    }

    .input-field {
      width: 100%;
      padding: 0.85rem;
      padding-right: 4.5rem; /* Room for paste button */
      background: rgba(0, 0, 0, 0.5);
      border: 1px solid var(--border-color);
      border-radius: 10px;
      color: var(--text-main);
      font-size: 0.95rem;
      outline: none;
      transition: all 0.2s ease;
    }

    .input-field:focus {
      border-color: var(--neon-cyan);
      box-shadow: 0 0 12px rgba(0, 242, 254, 0.3);
    }

    .paste-btn {
      position: absolute;
      right: 0.4rem;
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: var(--neon-cyan);
      border-radius: 6px;
      padding: 0.4rem 0.6rem;
      font-size: 0.75rem;
      font-weight: bold;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 4px;
      transition: all 0.2s ease;
    }

    .paste-btn:active {
      transform: scale(0.9);
      background: rgba(0, 242, 254, 0.2);
    }

    .paste-btn svg {
      width: 14px;
      height: 14px;
    }

    .toggle-container {
      display: flex;
      background: rgba(0, 0, 0, 0.5);
      border: 1px solid var(--border-color);
      border-radius: 10px;
      padding: 0.3rem;
      margin-bottom: 1.25rem;
    }

    .toggle-option {
      flex: 1;
      text-align: center;
      padding: 0.65rem;
      font-size: 0.85rem;
      font-weight: 700;
      cursor: pointer;
      border-radius: 8px;
      color: var(--text-muted);
      transition: all 0.2s ease;
      user-select: none;
    }

    .toggle-option:active {
      transform: scale(0.96);
    }

    .toggle-option.active {
      background: linear-gradient(135deg, var(--neon-pink), var(--neon-red));
      color: #fff;
      box-shadow: 0 0 12px rgba(255, 0, 80, 0.4);
    }

    .convert-btn {
      width: 100%;
      padding: 0.95rem;
      background: linear-gradient(90deg, var(--neon-cyan), var(--neon-pink));
      color: #fff;
      border: none;
      border-radius: 10px;
      font-size: 1rem;
      font-weight: 800;
      cursor: pointer;
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 0.5rem;
      box-shadow: 0 0 15px rgba(255, 0, 80, 0.35);
      transition: all 0.15s ease;
    }

    .convert-btn:active {
      transform: scale(0.97);
      filter: brightness(1.2);
    }

    .convert-btn:disabled {
      opacity: 0.7;
      cursor: not-allowed;
      animation: pulse 1.5s infinite;
    }

    @keyframes pulse {
      0% { opacity: 0.7; }
      50% { opacity: 1; filter: brightness(1.2); }
      100% { opacity: 0.7; }
    }

    .convert-btn svg {
      width: 20px;
      height: 20px;
      stroke: #fff;
      stroke-width: 2.5;
      fill: none;
    }

    #status {
      margin-top: 1.25rem;
      text-align: center;
      font-size: 0.875rem;
      color: var(--neon-cyan);
      font-weight: 600;
    }

    .error-msg {
      color: var(--error-red);
    }
  </style>
</head>
<body>

  <div class="app-card">
    <div class="top-bar">
      <button id="shareBtn" class="icon-btn share">
        <svg viewBox="0 0 24 24"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>
        Share
      </button>
    </div>

    <div class="title">⚡ Video Download ⚡</div>

    <div class="input-group">
      <label for="url">Paste Facebook / TikTok link</label>
      <div class="input-wrapper">
        <input type="url" id="url" class="input-field" placeholder="https://..." autocomplete="off" />
        <button id="pasteBtn" class="paste-btn" type="button" title="Paste from clipboard">
          <svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="none"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"></path><rect x="8" y="2" width="8" height="4" rx="1" ry="1"></rect></svg>
          Paste
        </button>
      </div>
    </div>

    <div class="toggle-container">
      <div id="toggleMp4" class="toggle-option active" onclick="setFormat('mp4')">MP4 (Video)</div>
      <div id="toggleMp3" class="toggle-option" onclick="setFormat('mp3')">MP3 (Audio)</div>
    </div>

    <button id="downloadBtn" class="convert-btn" onclick="doDownload()">
      <svg id="dlIcon" viewBox="0 0 24 24"><path d="M12 17V3"/><path d="m6 11 6 6 6-6"/><path d="M19 21H5"/></svg>
      <span id="dlText">Download</span>
    </button>

    <div id="status"></div>
  </div>

  <script>
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch(() => {});
    }

    let selectedFormat = 'mp4';

    function setFormat(format) {
      selectedFormat = format;
      const mp3Tab = document.getElementById('toggleMp3');
      const mp4Tab = document.getElementById('toggleMp4');

      if (format === 'mp3') {
        mp3Tab.classList.add('active');
        mp4Tab.classList.remove('active');
      } else {
        mp4Tab.classList.add('active');
        mp3Tab.classList.remove('active');
      }
    }

    // New Paste Feature
    document.getElementById('pasteBtn').addEventListener('click', async () => {
      try {
        const text = await navigator.clipboard.readText();
        if (text) {
          document.getElementById('url').value = text;
        } else {
          alert('Clipboard is empty.');
        }
      } catch (err) {
        alert('Could not paste. Please ensure browser clipboard permissions are allowed.');
      }
    });

    document.getElementById('shareBtn').addEventListener('click', async () => {
      if (navigator.share) {
        try {
          await navigator.share({
            title: 'Video Download',
            text: 'Fast video downloader',
            url: window.location.href,
          });
        } catch (err) {}
      } else {
        navigator.clipboard.writeText(window.location.href);
        alert('Link copied to clipboard!');
      }
    });

    async function doDownload() {
      const url = document.getElementById('url').value.trim();
      const statusDiv = document.getElementById('status');
      const btn = document.getElementById('downloadBtn');
      const btnText = document.getElementById('dlText');

      if (!url) {
        statusDiv.innerHTML = '<p class="error-msg">Please paste a valid video URL.</p>';
        return;
      }

      statusDiv.innerHTML = '<p>Processing...</p>';
      btn.disabled = true;
      btnText.innerText = "Extracting...";

      try {
        const res = await fetch('/api/fetch', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ url: url })
        });
        const data = await res.json();

        if (data.error || !data.download_url) {
          statusDiv.innerHTML = '<p class="error-msg">' + (data.error || 'Failed to grab video source.') + '</p>';
          btn.disabled = false;
          btnText.innerText = "Download";
          return;
        }

        statusDiv.innerHTML = '<p>Saving file...</p>';
        btnText.innerText = "Downloading...";
        
        // Direct auto-download stream trigger
        const proxyUrl = '/api/download_file?url=' + encodeURIComponent(data.download_url) + 
                         '&title=' + encodeURIComponent(data.title || 'video') + 
                         '&format=' + encodeURIComponent(selectedFormat);
        
        window.location.href = proxyUrl;
        
        setTimeout(() => {
          btn.disabled = false;
          btnText.innerText = "Download";
          statusDiv.innerHTML = '<p style="color:#00f2fe;">Download Started!</p>';
          setTimeout(() => {
            statusDiv.innerHTML = '';
          }, 3000);
        }, 2000);

      } catch (err) {
        statusDiv.innerHTML = '<p class="error-msg">Network or extraction error occurred.</p>';
        btn.disabled = false;
        btnText.innerText = "Download";
      }
    }
  </script>
</body>
</html>
"""

http_session = requests.Session()
http_adapter = requests.adapters.HTTPAdapter(pool_connections=20, pool_maxsize=50)
http_session.mount('https://', http_adapter)
http_session.mount('http://', http_adapter)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}

def resolve_url(url):
    try:
        r = http_session.get(url, headers=HEADERS, allow_redirects=True, timeout=5)
        return r.url
    except Exception:
        return url

def get_tiktok_api(url):
    final_url = resolve_url(url)
    try:
        res = http_session.post("https://www.tikwm.com/api/", data={"url": final_url, "hd": 1}, headers=HEADERS, timeout=6)
        j = res.json()
        if j.get('data'):
            data = j.get('data', {})
            video_url = data.get('hdplay') or data.get('play') or data.get('wmplay')
            if video_url and video_url.startswith('/'):
                video_url = 'https://www.tikwm.com' + video_url
            return {
                "title": data.get('title', 'TikTok_Video'),
                "download_url": video_url
            }
    except Exception:
        pass

    try:
        res2 = http_session.post("https://ssstik.io/abc?url=dl", data={"id": final_url, "locale": "en", "tt": "0"}, headers=HEADERS, timeout=6)
        match = re.search(r'href="(https://[^\"]+)"', res2.text)
        if match:
            return {
                "title": "TikTok_Video",
                "download_url": match.group(1)
            }
    except Exception:
        pass
    return None

def get_fb_api(url):
    try:
        final_url = resolve_url(url)
        res = http_session.post("https://api.getgetfb.com/v1/fetch", json={"url": final_url}, headers=HEADERS, timeout=6)
        j = res.json()
        if j.get('success'):
            data = j.get('data', {})
            video_url = data.get('hd') or data.get('sd') or data.get('video_url')
            return {
                "title": data.get('title', 'Facebook_Video'),
                "download_url": video_url
            }
    except Exception:
        pass
    return None

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/sw.js')
def service_worker():
    sw_code = """
    self.addEventListener('install', (e) => {
        e.waitUntil(caches.open('speed-dl-v1').then((cache) => cache.addAll(['/'])));
    });
    self.addEventListener('fetch', (e) => {
        e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
    });
    """
    return Response(sw_code, mimetype='application/javascript')

@app.route('/manifest.json')
def manifest():
    return jsonify({
        "name": "Video Download",
        "short_name": "VideoDownload",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#030305",
        "theme_color": "#ff0050",
        "icons": [
            {
                "src": "https://cdn-icons-png.flaticon.com/512/726/727245.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any maskable"
            }
        ]
    })

@app.route('/api/fetch', methods=['POST'])
def fetch():
    data = request.get_json() or {}
    url = data.get('url', '').strip()
    if not url:
        return jsonify({'error': 'No URL provided'}), 400

    try:
        if "facebook.com" in url or "fb.watch" in url:
            result = get_fb_api(url)
        elif "tiktok.com" in url or "vt.tiktok" in url:
            result = get_tiktok_api(url)
        else:
            return jsonify({'error': 'Unsupported link'}), 400

        if result and result.get('download_url'):
            return jsonify(result)
        return jsonify({'error': 'Could not extract direct download URL'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download_file')
def download_file():
    video_url = request.args.get('url')
    title = request.args.get('title', 'video')
    fmt = request.args.get('format', 'mp4').lower()
    
    if not video_url:
        return "Missing URL", 400

    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        r = http_session.get(video_url, headers=headers, stream=True, timeout=8)
        r.raise_for_status()
        
        clean_title = "".join(c for c in title if c.isalnum() or c in (' ', '_', '-')).strip() or 'video'
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{clean_title}_{timestamp}"
        
        content_type = "audio/mpeg" if fmt == 'mp3' else "video/mp4"
        extension = "mp3" if fmt == 'mp3' else "mp4"

        def generate():
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    yield chunk

        response_headers = {
            "Content-Type": content_type,
            "Content-Disposition": f'attachment; filename="{filename}.{extension}"'
        }
        
        return Response(stream_with_context(generate()), headers=response_headers)
    except Exception:
        return "Error downloading file", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
