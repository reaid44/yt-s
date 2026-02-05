"""
Utility functions for Web & YouTube Scraper
"""

import re
import requests
from config import PROXY_URL, PROXY_TIMEOUT, REQUEST_TIMEOUT
from fake_useragent import UserAgent

def is_youtube_url(url):
    """
    Check if URL is a YouTube URL
    Supports: youtube.com, youtu.be, youtube-nocookie
    """
    youtube_regex = r'(https?://)?(www\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/'
    return re.match(youtube_regex, url, re.IGNORECASE) is not None

def is_valid_url(url):
    """Validate if URL is properly formatted"""
    url_regex = r'^https?://[^\s/$.?#].[^\s]*$'
    return re.match(url_regex, url, re.IGNORECASE) is not None

def get_random_user_agent():
    """Get a random user agent string"""
    try:
        ua = UserAgent()
        return ua.random
    except:
        return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

def get_proxies():
    """
    Fetch proxy list from GitHub
    Returns list of proxy addresses
    """
    try:
        resp = requests.get(PROXY_URL, timeout=PROXY_TIMEOUT)
        if resp.status_code == 200:
            proxies = resp.text.split("\n")
            return [p.strip() for p in proxies if p.strip()]
        return []
    except Exception as e:
        print(f"[ERROR] Proxy list fetch failed: {e}")
        return []

def extract_video_id(url):
    """
    Extract YouTube video ID from various YouTube URL formats
    """
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
        r'youtube\.com\/watch\?.*v=([^&\n?#]+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def format_large_number(num):
    """Format large numbers with K, M, B suffixes"""
    if num is None:
        return "N/A"
    
    if num >= 1_000_000_000:
        return f"{num / 1_000_000_000:.1f}B"
    elif num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.1f}K"
    return str(num)

def format_duration(seconds):
    """Convert seconds to HH:MM:SS format"""
    if not seconds:
        return "N/A"
    
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"
