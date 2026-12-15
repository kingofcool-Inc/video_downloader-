from flask import Flask, request, jsonify, render_template_string, Response, stream_with_context
import requests
import re
import datetime

app = Flask(__name__)

# CHANGE THIS AFTER YOU VERIFY IN SEARCH CONSOLE
GOOGLE_VERIFICATION_CODE = "PASTE_YOUR_GOOGLE_CODE_HERE" 
SITE_URL = "https://videodownloader-yxan.onrender.com"

HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta name="monetag" content="9bae6dfc75126d0e0d22be546ef0c6c5">
 <meta name="google-site-verification" content="7v_cuDqTgQpQKFt-OKFcnQPsqkm12Qj42Oqjo6KQFTc" />
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TikTok Video Downloader - Download Without Watermark Free HD</title>
  <meta name="description" content="Free TikTok video downloader without watermark. Download TikTok videos in HD, MP4, fast and free. No app needed, works on all devices." />
  <meta name="keywords" content="tiktok downloader, tiktok video downloader, download tiktok without watermark, tiktok mp4 downloader, ssstik alternative" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <link rel="canonical" href="https://videodownloader-yxan.onrender.com/" />

  <meta property="og:title" content="TikTok Video Downloader - No Watermark Free HD" />
  <meta property="og:description" content="Download TikTok videos instantly without watermark, fast and free." />
  <meta property="og:image" content="https://cdn-icons-png.flaticon.com/512/3024/3024362.png" />
  <meta property="og:url" content="https://videodownloader-yxan.onrender.com/" />
  <meta property="og:type" content="website" />
  <meta name="twitter:card" content="summary_large_image" />
  
  <link rel="manifest" href="/manifest.json" />
  <meta name="theme-color" content="#ff0050" />
  <script src="https://quge5.com/88/tag.min.js" data-zone="324254" async data-cfasync="false"></script>
  
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "WebApplication",
    "name": "TikTok Video Downloader",
    "url": "https://videodownloader-yxan.onrender.com/",
    "description": "Free TikTok video downloader without watermark",
    "applicationCategory": "MultimediaApplication",
    "operatingSystem": "All",
    "offers": { "@type": "Offer", "price": "0" }
  }
  </script>
  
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
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; -webkit-tap-highlight-color: transparent; }
    body { background: radial-gradient(circle at top left, #1a0010, transparent 40%), radial-gradient(circle at bottom right, #001a20, transparent 40%), var(--bg-color); color: var(--text-main); display: flex; flex-direction: column; align-items: center; justify-content: flex-start; min-height: 100vh; padding: 2rem 1rem; }
    .app-card { background: var(--card-bg); backdrop-filter: blur(16px); border: 1px solid var(--border-color); border-radius: 18px; width: 100%; max-width: 480px; padding: 1.5rem; box-shadow: 0 10px 30px rgba(0,0,0,0.5), 0 0 20px rgba(255, 0, 80, 0.15); display: flex; flex-direction: column; }
    .top-bar { display: flex; justify-content: flex-end; align-items: center; margin-bottom: 1.2rem; }
    .icon-btn { background: rgba(255, 255, 255, 0.03); border: 1px solid var(--neon-pink); color: var(--neon-pink); padding: 0.5rem 0.75rem; border-radius: 8px; cursor: pointer; display: flex; align-items: center; gap: 0.4rem; font-size: 0.8rem; font-weight: 600; transition: all 0.15s ease; box-shadow: 0 0 10px rgba(255, 0, 80, 0.2); }
    .icon-btn:active { transform: scale(0.92); filter: brightness(1.3); }
    .icon-btn svg { width: 16px; height: 16px; stroke: currentColor; stroke-width: 2.2; fill: none; }
    .title { font-size: 1.25rem; font-weight: 800; text-align: center; margin-bottom: 1.2rem; display: flex; align-items: center; justify-content: center; gap: 0.5rem; color: #fff; }
    .title svg { fill: var(--neon-cyan); width: 26px; height: 26px; filter: drop-shadow(0 0 5px rgba(0, 242, 254, 0.5)); }
    .input-group { margin-bottom: 1.2rem; }
    .input-group label { display: block; font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.4rem; font-weight: 600; }
    .input-wrapper { position: relative; display: flex; align-items: center; }
    .input-field { width: 100%; padding: 0.8rem; padding-right: 4.5rem; background: rgba(0, 0, 0, 0.5); border: 1px solid var(--border-color); border-radius: 10px; color: var(--text-main); font-size: 0.9rem; outline: none; transition: all 0.2s ease; }
    .input-field:focus { border-color: var(--neon-cyan); box-shadow: 0 0 12px rgba(0, 242, 254, 0.3); }
    .paste-btn { position: absolute; right: 0.4rem; background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 255, 255, 0.2); color: var(--neon-cyan); border-radius: 6px; padding: 0.4rem 0.6rem; font-size: 0.75rem; font-weight: bold; cursor: pointer; display: flex; align-items: center; gap: 4px; transition: all 0.2s ease; }
    .paste-btn:active { transform: scale(0.9); background: rgba(0, 242, 254, 0.2); }
    .paste-btn svg { width: 14px; height: 14px; }
    .convert-btn { width: 100%; padding: 0.9rem; background: linear-gradient(90deg, var(--neon-cyan), var(--neon-pink)); color: #fff; border: none; border-radius: 10px; font-size: 0.95rem; font-weight: 800; cursor: pointer; display: flex; justify-content: center; align-items: center; gap: 0.5rem; box-shadow: 0 0 15px rgba(255, 0, 80, 0.35); transition: all 0.15s ease; margin-top: 0.5rem; }
    .convert-btn:active { transform: scale(0.97); filter: brightness(1.2); }
    .convert-btn:disabled { opacity: 0.7; cursor: not-allowed; animation: pulse 1.5s infinite; }
    .reset-btn { width: 100%; padding: 0.85rem; background: rgba(255, 255, 255, 0.05); color: var(--text-main); border: 1px solid var(--border-color); border-radius: 10px; font-size: 0.9rem; font-weight: 700; cursor: pointer; display: none; justify-content: center; align-items: center; gap: 0.5rem; transition: all 0.15s ease; margin-top: 0.75rem; }
    .reset-btn:active { transform: scale(0.97); background: rgba(255, 255, 255, 0.1); }
    @keyframes pulse { 0% { opacity: 0.7; } 50% { opacity: 1; filter: brightness(1.2); } 100% { opacity: 0.7; } }
    .convert-btn svg, .reset-btn svg { width: 18px; height: 18px; stroke: currentColor; stroke-width: 2.5; fill: none; }
    #status { margin-top: 0.8rem; text-align: center; font-size: 0.85rem; color: var(--neon-cyan); font-weight: 600; }
    .error-msg { color: var(--error-red); }
    .footer-svg { margin-top: 2rem; text-align: center; width: 100%; }
    .seo-text { max-width: 480px; margin-top: 2rem; color: var(--text-muted); font-size: 0.8rem; line-height: 1.5; text-align: center; }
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
    <div class="title">
      <svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M9 12a4 4 0 1 0 4 4V4a5 5 0 0 0 5 5"></path></svg>
      TikTok Video Downloader
    </div>
    <div class="input-group">
      <label for="url">Paste TikTok link</label>
      <div class="input-wrapper">
        <input type="url" id="url" class="input-field" placeholder="https://..." autocomplete="off" />
        <button id="pasteBtn" class="paste-btn" type="button" title="Paste from clipboard">
          <svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="none"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"></path><rect x="8" y="2" width="8" height="4" rx="1" ry="1"></rect></svg>
          Paste
        </button>
      </div>
    </div>
    <button id="downloadBtn" class="convert-btn" onclick="doDownload()">
      <svg id="dlIcon" viewBox="0 0 24 24"><path d="M12 17V3"/><path d="m6 11 6 6 6-6"/><path d="M19 21H5"/></svg>
      <span id="dlText">Download Video</span>
    </button>
    <button id="resetBtn" class="reset-btn" onclick="resetForm()">
      <svg viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
      Download Another Video
    </button>
    <div id="status"></div>
  </div>
  <div class="footer-svg">
    <svg height="24" width="100%" style="overflow: visible;">
      <text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="#ffffff" font-weight="800" font-size="12" font-family="-apple-system, sans-serif" letter-spacing="1.5">MADE BY TRAPSTYLER.Inc</text>
    </svg>
  </div>
  <div class="seo-text">
    <h2 style="font-size:0.9rem;color:#fff;margin-bottom:0.5rem;">Free TikTok Downloader Without Watermark</h2>
    <p>Download TikTok videos without watermark in HD quality. Fast, free, no app install. Works on iPhone, Android, PC.</p>
  </div>
  <script>
    if ('serviceWorker' in navigator) { navigator.serviceWorker.register('/sw.js').catch(() => {}); }
    document.getElementById('pasteBtn').addEventListener('click', async () => {
      try { const text = await navigator.clipboard.readText(); if (text) { document.getElementById('url').value = text; } else { alert('Clipboard is empty.'); } } catch (err) { alert('Could not paste. Please allow clipboard permissions.'); }
    });
    document.getElementById('shareBtn').addEventListener('click', async () => {
      if (navigator.share) { try { await navigator.share({ title: 'TikTok Video Downloader', text: 'Fast TikTok video downloader', url: window.location.href, }); } catch (err) {} } else { navigator.clipboard.writeText(window.location.href); alert('Link copied!'); }
    });
    function resetForm() { document.getElementById('url').value = ''; document.getElementById('status').innerHTML = ''; document.getElementById('downloadBtn').style.display = 'flex'; document.getElementById('resetBtn').style.display = 'none'; }
    async function doDownload() {
      const url = document.getElementById('url').value.trim(); const statusDiv = document.getElementById('status'); const btn = document.getElementById('downloadBtn'); const btnText = document.getElementById('dlText'); const resetBtn = document.getElementById('resetBtn');
      if (!url) { statusDiv.innerHTML = '<p class="error-msg">Please paste a valid video URL.</p>'; return; }
      statusDiv.innerHTML = '<p>Processing...</p>'; btn.disabled = true; btnText.innerText = "Extracting...";
      try {
        const res = await fetch('/api/fetch', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ url: url }) });
        const data = await res.json();
        if (data.error || !data.download_url) { statusDiv.innerHTML = '<p class="error-msg">' + (data.error || 'Failed to grab video source.') + '</p>'; btn.disabled = false; btnText.innerText = "Download Video"; return; }
        statusDiv.innerHTML = '<p>Starting download...</p>'; btnText.innerText = "Downloading...";
        const proxyUrl = '/api/download_file?url=' + encodeURIComponent(data.download_url) + '&title=' + encodeURIComponent(data.title || 'tiktok_video');
        window.location.href = proxyUrl;
        setTimeout(() => { btn.disabled = false; btnText.innerText = "Download Video"; statusDiv.innerHTML = '<p style="color:#00f2fe;">Download Started!</p>'; btn.style.display = 'none'; resetBtn.style.display = 'flex'; }, 2000);
      } catch (err) { statusDiv.innerHTML = '<p class="error-msg">Network error.</p>'; btn.disabled = false; btnText.innerText = "Download Video"; }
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
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}

def resolve_url(url):
    try:
        r = http_session.get(url, headers=HEADERS, allow_redirects=True, timeout=5)
        return r.url
    except: return url

def get_tiktok_fast(url):
    final_url = resolve_url(url)
    try:
        res = http_session.post("https://ssstik.io/abc?url=dl", data={"id": final_url, "locale": "en", "tt": "0"}, headers=HEADERS, timeout=5)
        match = re.search(r'href="(https://[^\"]+)"', res.text)
        if match: return {"title": "TikTok_Video", "download_url": match.group(1)}
    except: pass
    try:
        res2 = http_session.post("https://www.tikwm.com/api/", data={"url": final_url, "hd": 1}, headers=HEADERS, timeout=5)
        j = res2.json()
        if j.get('code') == 0 and j.get('data'):
            data = j.get('data', {})
            video_url = data.get('hdplay') or data.get('play') or data.get('wmplay')
            if video_url and video_url.startswith('/'): video_url = 'https://www.tikwm.com' + video_url
            if video_url: return {"title": data.get('title', 'TikTok_Video'), "download_url": video_url}
    except: pass
    return None

@app.route('/')
def index(): return render_template_string(HTML_TEMPLATE)

@app.route('/robots.txt')
def robots():
    txt = f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
    return Response(txt, mimetype='text/plain')

@app.route('/sitemap.xml')
def sitemap():
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE_URL}/</loc><priority>1.0</priority><changefreq>daily</changefreq></url>
</urlset>"""
    return Response(xml, mimetype='application/xml')

@app.route('/sw.js')
def service_worker():
    sw_code = "self.addEventListener('install', (e) => { e.waitUntil(caches.open('speed-dl-v1').then((cache) => cache.addAll(['/']))); }); self.addEventListener('fetch', (e) => { e.respondWith(fetch(e.request).catch(() => caches.match(e.request))); });"
    return Response(sw_code, mimetype='application/javascript')

@app.route('/manifest.json')
def manifest():
    return jsonify({"name": "TikTok Video Downloader", "short_name": "TTDownloader", "start_url": "/", "display": "standalone", "background_color": "#030305", "theme_color": "#ff0050", "icons": [{"src": "https://cdn-icons-png.flaticon.com/512/3024/3024362.png","sizes": "512x512","type": "image/png","purpose": "any maskable"}]})

@app.route('/api/fetch', methods=['POST'])
def fetch_api():
    data = request.get_json() or {}
    url = data.get('url', '').strip()
    if not url: return jsonify({'error': 'No URL provided'}), 400
    try:
        if "tiktok.com" in url or "vt.tiktok" in url:
            result = get_tiktok_fast(url)
        else: return jsonify({'error': 'Unsupported link. Only TikTok URLs are supported.'}), 400
        if result and result.get('download_url'): return jsonify(result)
        return jsonify({'error': 'Could not extract direct download URL'}), 500
    except Exception as e: return jsonify({'error': str(e)}), 500

@app.route('/api/download_file')
def download_file():
    video_url = request.args.get('url'); title = request.args.get('title', 'tiktok_video')
    if not video_url: return "Missing URL", 400
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = http_session.get(video_url, headers=headers, stream=True, timeout=10, allow_redirects=True)
        r.raise_for_status()
        clean_title = "".join(c for c in title if c.isalnum() or c in (' ', '_', '-')).strip() or 'tiktok_video'
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{clean_title}_{timestamp}.mp4"
        def generate():
            for chunk in r.iter_content(chunk_size=2 * 1024 * 1024):
                if chunk: yield chunk
        return Response(stream_with_context(generate()), headers={"Content-Type": "video/mp4", "Content-Disposition": f'attachment; filename="{filename}"'})
    except: return "Error downloading file", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)lease allow clipboard permissions.'); }
    });
    document.getElementById('shareBtn').addEventListener('click', async () => {
      if (navigator.share) { try { await navigator.share({ title: 'TikTok Video Downloader', text: 'Fast TikTok video downloader', url: window.location.href, }); } catch (err) {} } else { navigator.clipboard.writeText(window.location.href); alert('Link copied!'); }
    });
    function resetForm() { document.getElementById('url').value = ''; document.getElementById('status').innerHTML = ''; document.getElementById('downloadBtn').style.display = 'flex'; document.getElementById('resetBtn').style.display = 'none'; }
    async function doDownload() {
      const url = document.getElementById('url').value.trim(); const statusDiv = document.getElementById('status'); const btn = document.getElementById('downloadBtn'); const btnText = document.getElementById('dlText'); const resetBtn = document.getElementById('resetBtn');
      if (!url) { statusDiv.innerHTML = '<p class="error-msg">Please paste a valid video URL.</p>'; return; }
      statusDiv.innerHTML = '<p>Processing...</p>'; btn.disabled = true; btnText.innerText = "Extracting...";
      try {
        const res = await fetch('/api/fetch', { method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({ url: url }) });
        const data = await res.json();
        if (data.error || !data.download_url) { statusDiv.innerHTML = '<p class="error-msg">' + (data.error || 'Failed to grab video source.') + '</p>'; btn.disabled = false; btnText.innerText = "Download Video"; return; }
        statusDiv.innerHTML = '<p>Starting download...</p>'; btnText.innerText = "Downloading...";
        const proxyUrl = '/api/download_file?url=' + encodeURIComponent(data.download_url) + '&title=' + encodeURIComponent(data.title || 'tiktok_video');
        window.location.href = proxyUrl;
        setTimeout(() => { btn.disabled = false; btnText.innerText = "Download Video"; statusDiv.innerHTML = '<p style="color:#00f2fe;">Download Started!</p>'; btn.style.display = 'none'; resetBtn.style.display = 'flex'; }, 2000);
      } catch (err) { statusDiv.innerHTML = '<p class="error-msg">Network error.</p>'; btn.disabled = false; btnText.innerText = "Download Video"; }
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
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
}

def resolve_url(url):
    try:
        r = http_session.get(url, headers=HEADERS, allow_redirects=True, timeout=5)
        return r.url
    except: return url

def get_tiktok_fast(url):
    final_url = resolve_url(url)
    try:
        res = http_session.post("https://ssstik.io/abc?url=dl", data={"id": final_url, "locale": "en", "tt": "0"}, headers=HEADERS, timeout=5)
        match = re.search(r'href="(https://[^\"]+)"', res.text)
        if match: return {"title": "TikTok_Video", "download_url": match.group(1)}
    except: pass
    try:
        res2 = http_session.post("https://www.tikwm.com/api/", data={"url": final_url, "hd": 1}, headers=HEADERS, timeout=5)
        j = res2.json()
        if j.get('code') == 0 and j.get('data'):
            data = j.get('data', {})
            video_url = data.get('hdplay') or data.get('play') or data.get('wmplay')
            if video_url and video_url.startswith('/'): video_url = 'https://www.tikwm.com' + video_url
            if video_url: return {"title": data.get('title', 'TikTok_Video'), "download_url": video_url}
    except: pass
    return None

@app.route('/')
def index(): return render_template_string(HTML_TEMPLATE)

@app.route('/robots.txt')
def robots():
    txt = f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
    return Response(txt, mimetype='text/plain')

@app.route('/sitemap.xml')
def sitemap():
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{SITE_URL}/</loc><priority>1.0</priority><changefreq>daily</changefreq></url>
</urlset>"""
    return Response(xml, mimetype='application/xml')

@app.route('/sw.js')
def service_worker():
    sw_code = "self.addEventListener('install', (e) => { e.waitUntil(caches.open('speed-dl-v1').then((cache) => cache.addAll(['/']))); }); self.addEventListener('fetch', (e) => { e.respondWith(fetch(e.request).catch(() => caches.match(e.request))); });"
    return Response(sw_code, mimetype='application/javascript')

@app.route('/manifest.json')
def manifest():
    return jsonify({"name": "TikTok Video Downloader", "short_name": "TTDownloader", "start_url": "/", "display": "standalone", "background_color": "#030305", "theme_color": "#ff0050", "icons": [{"src": "https://cdn-icons-png.flaticon.com/512/3024/3024362.png","sizes": "512x512","type": "image/png","purpose": "any maskable"}]})

@app.route('/api/fetch', methods=['POST'])
def fetch_api():
    data = request.get_json() or {}
    url = data.get('url', '').strip()
    if not url: return jsonify({'error': 'No URL provided'}), 400
    try:
        if "tiktok.com" in url or "vt.tiktok" in url:
            result = get_tiktok_fast(url)
        else: return jsonify({'error': 'Unsupported link. Only TikTok URLs are supported.'}), 400
        if result and result.get('download_url'): return jsonify(result)
        return jsonify({'error': 'Could not extract direct download URL'}), 500
    except Exception as e: return jsonify({'error': str(e)}), 500

@app.route('/api/download_file')
def download_file():
    video_url = request.args.get('url'); title = request.args.get('title', 'tiktok_video')
    if not video_url: return "Missing URL", 400
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = http_session.get(video_url, headers=headers, stream=True, timeout=10, allow_redirects=True)
        r.raise_for_status()
        clean_title = "".join(c for c in title if c.isalnum() or c in (' ', '_', '-')).strip() or 'tiktok_video'
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{clean_title}_{timestamp}.mp4"
        def generate():
            for chunk in r.iter_content(chunk_size=2 * 1024 * 1024):
                if chunk: yield chunk
        return Response(stream_with_context(generate()), headers={"Content-Type": "video/mp4", "Content-Disposition": f'attachment; filename="{filename}"'})
    except: return "Error downloading file", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
