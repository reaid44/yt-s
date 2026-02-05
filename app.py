"""
Web & YouTube Scraper - Main Flask Application
Enhanced with YouTube support, proxies, and dynamic content scraping
"""

from flask import Flask, render_template, request, jsonify
import requests
from bs4 import BeautifulSoup
import yt_dlp
import re
from playwright.sync_api import sync_playwright
import random
import time
from config import *
from utils import *

app = Flask(__name__)
app.config.from_object('config')

# ==================== WEB SCRAPING FUNCTIONS ====================

def fetch_with_proxy(url, max_retries=5):
    """Fetch webpage using proxy rotation"""
    proxies = get_proxies()
    
    if not proxies:
        return None, "Proxy list empty"
    
    headers = {"User-Agent": get_random_user_agent()}
    
    for i, proxy in enumerate(proxies[:max_retries]):
        try:
            proxy_dict = {
                "http": f"http://{proxy}",
                "https": f"http://{proxy}"
            }
            
            time.sleep(random.uniform(RANDOM_DELAY_MIN, RANDOM_DELAY_MAX))
            response = requests.get(
                url, 
                headers=headers, 
                proxies=proxy_dict, 
                timeout=REQUEST_TIMEOUT
            )
            
            if response.status_code == 200:
                return response.text, f"✅ Success (Proxy {i+1}: {proxy})"
        
        except Exception as e:
            continue
    
    return None, f"❌ Failed after {max_retries} proxy attempts"

def fetch_dynamic(url):
    """Fetch JavaScript-rendered content using Playwright"""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=BROWSER_HEADLESS)
            page = browser.new_page()
            page.goto(url, timeout=BROWSER_TIMEOUT, wait_until="networkidle")
            
            html = page.content()
            browser.close()
            
            return html, "✅ Dynamic content loaded"
    
    except Exception as e:
        return None, f"❌ Dynamic fetch failed: {str(e)[:100]}"

# ==================== FALLBACK YOUTUBE SCRAPING ====================

def fetch_youtube_info_fallback(url):
    """
    Fallback method: Scrape YouTube HTML directly when yt-dlp extractor fails
    This is more resilient since it doesn't rely on YouTube's API structure
    """
    try:
        import json
        import re
        
        # Get page content
        ua = UserAgent()
        headers = {"User-Agent": ua.random}
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code != 200:
            return None
        
        html = response.text
        
        # Extract video ID
        video_id_match = re.search(r'(?:youtube\.com/watch\?v=|youtu\.be/)([^&\n?#]+)', url)
        if not video_id_match:
            return None
        
        video_id = video_id_match.group(1)
        
        # Try to extract initial data from HTML
        # YouTube embeds JSON data in the HTML page
        initial_data_match = re.search(r'window\["ytInitialData"\]\s*=\s*({.*?});', html)
        
        if not initial_data_match:
            # Fallback: Try alternative structure
            initial_data_match = re.search(r'var\s+ytInitialData\s*=\s*({.*?});', html)
        
        # Extract from meta tags as minimal fallback
        title_match = re.search(r'<meta\s+name="title"\s+content="([^"]*)"', html)
        title = title_match.group(1) if title_match else "N/A"
        
        channel_match = re.search(r'<meta\s+name="author"\s+content="([^"]*)"', html)
        channel = channel_match.group(1) if channel_match else "N/A"
        
        views_match = re.search(r'"viewCount":"?(\d+)"?', html)
        views = int(views_match.group(1)) if views_match else 0
        
        description_match = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', html)
        description = description_match.group(1) if description_match else "N/A"
        
        return {
            'title': title,
            'uploader': channel,
            'view_count': views,
            'description': description[:150],
            'id': video_id,
            'method': 'fallback_scrape'
        }
    
    except Exception as e:
        print(f"Fallback scrape error: {e}")
        return None

# ==================== YOUTUBE SCRAPING FUNCTIONS ====================

def fetch_youtube_info_with_retry(url, retry_count=0, max_retries=2):
    """Extract YouTube video information with anti-bot measures and retries"""
    try:
        # Add delays to avoid bot detection
        if retry_count > 0:
            delay = min(5 * (2 ** retry_count), 30)  # Exponential backoff: 5s, 10s, 20s, 30s
            time.sleep(delay)
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'skip_download': True,
            'socket_timeout': 30,
            'ratelimit': 100000,  # Avoid rate limiting
            'fragments_ratelimit': 100000,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Accept-Language': 'en-US,en;q=0.5',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            },
            'extractor_args': {
                'youtube': {
                    'skip_unavailable_videos': True,
                    'player_client': ['web_embedded', 'web', 'android'],
                    'lang': ['en'],
                }
            },
            'geo_bypass': True,
            'geo_bypass_country': 'US',
            'socket_timeout': 60,
            'extractor_retries': 3,
            'retries': 3,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Format results
            html_result = f"""
            <div class="youtube-info">
                <h3>🎬 {info.get('title', 'N/A')}</h3>
                <div style="margin-top: 15px;">
                    <p><strong>📺 Channel:</strong> {info.get('uploader', 'N/A')}</p>
                    <p><strong>⏱️ Duration:</strong> {format_duration(info.get('duration'))}</p>
                    <p><strong>👁️ Views:</strong> {format_large_number(info.get('view_count'))}</p>
                    <p><strong>👍 Likes:</strong> {format_large_number(info.get('like_count'))}</p>
                    <p><strong>📅 Upload Date:</strong> {info.get('upload_date', 'N/A')}</p>
                    <p><strong>📡 Available Formats:</strong> {len(info.get('formats', []))}</p>
                    <p><strong>🔤 Description:</strong> {info.get('description', 'N/A')[:150]}...</p>
                </div>
            </div>
            """
            
            return html_result, "✅ YouTube video info extracted"
    
    except Exception as e:
        error_msg = str(e)
        
        # Try fallback scraping for INNERTUBE_CONTEXT errors
        if "INNERTUBE_CONTEXT" in error_msg or "KeyError" in error_msg:
            print(f"[FALLBACK] INNERTUBE_CONTEXT error, trying web scrape fallback...")
            fallback_info = fetch_youtube_info_fallback(url)
            
            if fallback_info:
                html_result = f"""
                <div class="youtube-info">
                    <div style="background: #FFF3CD; padding: 10px; border-radius: 4px; margin-bottom: 15px; font-size: 12px; color: #856404;">
                        ℹ️ <strong>Note:</strong> Using fallback extraction method (limited data)
                    </div>
                    <h3>🎬 {fallback_info.get('title', 'N/A')}</h3>
                    <div style="margin-top: 15px;">
                        <p><strong>📺 Channel:</strong> {fallback_info.get('uploader', 'N/A')}</p>
                        <p><strong>👁️ Views:</strong> {format_large_number(fallback_info.get('view_count'))}</p>
                        <p><strong>🔤 Description:</strong> {fallback_info.get('description', 'N/A')[:150]}...</p>
                    </div>
                </div>
                """
                return html_result, "✅ YouTube info extracted (using fallback)"
            
            # If fallback also fails, retry main extractor
            if retry_count < max_retries:
                return fetch_youtube_info_with_retry(url, retry_count + 1, max_retries)
            else:
                return None, f"""
                <div style="background: #FEE; border-left: 4px solid #F00; padding: 15px; border-radius: 5px;">
                    <h4 style="color: #D00; margin: 0 0 10px 0;">⚠️ YouTube Extractor Issue</h4>
                    <p style="margin: 0 5px 0 0; color: #666;">
                        YouTube's API structure has changed. This happens occasionally when YouTube updates their systems.
                    </p>
                    <p style="margin: 10px 0 0 0; color: #666; font-size: 13px;">
                        <strong>Solutions:</strong>
                        <br>• Try again in a few minutes (YouTube usually fixes it quickly)
                        <br>• Visit the video directly on YouTube
                        <br>• Check if yt-dlp has a new release: <code style="background: white; padding: 2px 4px;">pip install --upgrade yt-dlp</code>
                    </p>
                </div>
                """
        
        # Handle bot detection with retry
        if ("Sign in to confirm" in error_msg or "bot" in error_msg.lower() or 
            "429" in error_msg or "Too Many Requests" in error_msg or 
            "403" in error_msg or "Forbidden" in error_msg):
            
            if retry_count < max_retries:
                return fetch_youtube_info_with_retry(url, retry_count + 1, max_retries)
            else:
                return None, f"""
                <div style="background: #FEE; border-left: 4px solid #F00; padding: 15px; border-radius: 5px;">
                    <h4 style="color: #D00; margin: 0 0 10px 0;">⚠️ YouTube Bot Detection</h4>
                    <p style="margin: 0; color: #666;">
                        YouTube is blocking this request to protect against automated access.
                    </p>
                    <p style="margin: 5px 0 0 0; color: #666; font-size: 12px;">
                        <strong>Try:</strong> Use a different network, wait a few minutes, or check the video directly on YouTube.
                    </p>
                </div>
                """
        
        # Other errors
        return None, f"""
        <div style="background: #FEE; border-left: 4px solid #F00; padding: 15px; border-radius: 5px;">
            <h4 style="color: #D00; margin: 0 0 10px 0;">❌ YouTube Error</h4>
            <p style="margin: 0; color: #666;">{error_msg[:200]}</p>
        </div>
        """

def fetch_youtube_info(url):
    """Wrapper for YouTube info fetching"""
    return fetch_youtube_info_with_retry(url, retry_count=0, max_retries=2)

def fetch_youtube_playlist(url, retry_count=0, max_retries=2):
    """Extract YouTube playlist information with retry logic"""
    try:
        # Add delays to avoid bot detection
        if retry_count > 0:
            delay = min(5 * (2 ** retry_count), 30)
            time.sleep(delay)
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': 'in_playlist',
            'skip_download': True,
            'ratelimit': 100000,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Accept-Language': 'en-US,en;q=0.5',
                'DNT': '1',
                'Connection': 'keep-alive',
            },
            'extractor_args': {
                'youtube': {
                    'skip_unavailable_videos': True,
                    'player_client': ['web_embedded', 'web', 'android'],
                }
            },
            'geo_bypass': True,
            'geo_bypass_country': 'US',
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            entries = info.get('entries', [])
            
            html_result = f"""
            <div class="youtube-info">
                <h3>📋 Playlist: {info.get('title', 'N/A')}</h3>
                <p><strong>Videos Count:</strong> {len(entries)}</p>
                <p><strong>Uploader:</strong> {info.get('uploader', 'N/A')}</p>
            </div>
            """
            
            return html_result, "✅ Playlist info extracted"
    
    except Exception as e:
        error_msg = str(e)
        
        # Handle INNERTUBE_CONTEXT error
        if "INNERTUBE_CONTEXT" in error_msg or "KeyError" in error_msg:
            if retry_count < max_retries:
                return fetch_youtube_playlist(url, retry_count + 1, max_retries)
            else:
                return None, f"""
                <div style="background: #FEE; border-left: 4px solid #F00; padding: 15px; border-radius: 5px;">
                    <h4 style="color: #D00; margin: 0 0 10px 0;">⚠️ YouTube Extractor Issue</h4>
                    <p style="margin: 0 5px 0 0; color: #666;">
                        YouTube's API structure has changed. Try again in a few minutes.
                    </p>
                </div>
                """
        
        # Handle bot detection with retry
        if ("Sign in to confirm" in error_msg or "bot" in error_msg.lower() or 
            "429" in error_msg or "403" in error_msg):
            
            if retry_count < max_retries:
                return fetch_youtube_playlist(url, retry_count + 1, max_retries)
            else:
                return None, f"""
                <div style="background: #FEE; border-left: 4px solid #F00; padding: 15px; border-radius: 5px;">
                    <h4 style="color: #D00; margin: 0 0 10px 0;">⚠️ YouTube Bot Detection</h4>
                    <p style="margin: 0; color: #666;">The playlist could not be loaded. YouTube is blocking automated requests.</p>
                </div>
                """
        
        return None, f"""
        <div style="background: #FEE; border-left: 4px solid #F00; padding: 15px; border-radius: 5px;">
            <h4 style="color: #D00; margin: 0 0 10px 0;">❌ Playlist Error</h4>
            <p style="margin: 0; color: #666;">{error_msg[:200]}</p>
        </div>
        """

# ==================== FLASK ROUTES ====================

@app.route("/", methods=["GET", "POST"])
def index():
    """Main page route"""
    result = None
    
    if request.method == "POST":
        url = request.form.get("url", "").strip()
        scrape_type = request.form.get("scrape_type", "auto")
        
        if not url:
            result = "❌ Please enter a valid URL"
        elif not is_valid_url(url):
            result = "❌ Invalid URL format"
        elif is_youtube_url(url):
            # YouTube handling
            if "playlist" in url:
                yt_result, status = fetch_youtube_playlist(url)
            else:
                yt_result, status = fetch_youtube_info(url)
            
            result = (yt_result or f"<p>{status}</p>") if yt_result else f"<p>{status}</p>"
        else:
            # Regular website handling
            if scrape_type == "dynamic":
                html, status = fetch_dynamic(url)
                if html:
                    soup = BeautifulSoup(html, "lxml")
                    title = soup.title.string if soup.title else "N/A"
                    result = f"<p>{status}</p><p><strong>Title:</strong> {title}</p>"
                else:
                    result = f"<p>{status}</p>"
            else:
                html, status = fetch_with_proxy(url)
                if html:
                    soup = BeautifulSoup(html, "lxml")
                    title = soup.title.string if soup.title else "N/A"
                    result = f"<p>{status}</p><p><strong>Title:</strong> {title}</p>"
                else:
                    result = f"<p>{status}</p>"
    
    return render_template("index.html", result=result)

@app.route("/api/scrape", methods=["POST"])
def api_scrape():
    """API endpoint for programmatic scraping"""
    try:
        data = request.json
        url = data.get("url", "").strip()
        scrape_type = data.get("type", "auto")
        
        if not url:
            return jsonify({"error": "URL required"}), 400
        
        if is_youtube_url(url):
            try:
                # Use the retry-enabled function
                if "playlist" in url:
                    yt_result, _ = fetch_youtube_playlist(url)
                else:
                    yt_result, _ = fetch_youtube_info(url)
                
                if yt_result:
                    # Extract data from HTML for API response
                    ydl_opts = {
                        'quiet': True,
                        'no_warnings': True,
                        'skip_download': True,
                        'socket_timeout': 30,
                        'get_comments': False,
                        'extractor_args': {
                            'youtube': {
                                'skip_unavailable_videos': True,
                                'player_client': ['web_embedded', 'web', 'android'],
                            }
                        },
                        'geo_bypass': True,
                    }
                    
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        info = ydl.extract_info(url, download=False)
                        return jsonify({
                            "type": "youtube",
                            "title": info.get('title'),
                            "channel": info.get('uploader'),
                            "duration": format_duration(info.get('duration')),
                            "views": info.get('view_count'),
                            "likes": info.get('like_count'),
                        })
                else:
                    return jsonify({"error": "Could not extract video information. YouTube may be blocking the request or its API structure has changed."}), 429
            except Exception as yt_error:
                error_msg = str(yt_error)
                
                # Check for INNERTUBE_CONTEXT error
                if "INNERTUBE_CONTEXT" in error_msg or "KeyError" in error_msg:
                    return jsonify({
                        "error": "YouTube extractor issue: API structure changed. This usually resolves within hours.",
                        "type": "extractor_error",
                        "suggestion": "Try again later or use the official YouTube API"
                    }), 503
                
                # Check for bot detection
                if "Sign in to confirm" in error_msg or "bot" in error_msg.lower():
                    return jsonify({"error": "YouTube bot detection. Try again in a few moments.", "type": "bot_detection"}), 429
                
                return jsonify({"error": f"YouTube error: {error_msg[:100]}"}), 400
        else:
            html, status = fetch_with_proxy(url)
            if html:
                soup = BeautifulSoup(html, "lxml")
                return jsonify({
                    "type": "webpage",
                    "title": soup.title.string if soup.title else "N/A",
                    "status": "success"
                })
            else:
                return jsonify({"error": status}), 400
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok", "message": "Web Scraper API is running"})

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    app.run(debug=DEBUG, host="0.0.0.0", port=5000)
