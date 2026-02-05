"""
YouTube Scraper Helper Module
Includes anti-bot measures and helper functions for YouTube scraping
"""

import yt_dlp
import time
import random
from typing import Tuple, Optional, Dict, Any

# Anti-bot headers that mimic real browser behavior
BROWSER_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Encoding': 'gzip, deflate, br',
    'Accept-Language': 'en-US,en;q=0.9',
    'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
    'Sec-Ch-Ua-Mobile': '?0',
    'Sec-Ch-Ua-Platform': '"Windows"',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'none',
    'Sec-Fetch-User': '?1',
    'Upgrade-Insecure-Requests': '1',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Cache-Control': 'max-age=0',
}

def get_yt_dlp_options(retry_count: int = 0) -> Dict[str, Any]:
    """
    Generate optimized yt-dlp options to avoid bot detection
    
    Args:
        retry_count: Number of retries (used for exponential backoff)
    
    Returns:
        Dictionary of yt-dlp options
    """
    
    # Exponential backoff: wait longer on retries
    if retry_count > 0:
        wait_time = min(5 * (2 ** (retry_count - 1)), 30)
        time.sleep(wait_time)
    
    return {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'socket_timeout': 60,
        'ratelimit': 100000,
        'fragments_ratelimit': 100000,
        'retries': 3,
        'extractor_retries': 3,
        'skip_unavailable_videos': True,
        
        # Browser headers to appear human
        'http_headers': BROWSER_HEADERS.copy(),
        
        # YouTube-specific options
        'extractor_args': {
            'youtube': {
                'skip_unavailable_videos': True,
                # Try different player clients to avoid detection
                'player_client': [
                    'web_embedded',
                    'web',
                    'android',
                    'ios',
                ],
            }
        },
        
        # Geo-bypass to avoid region restrictions
        'geo_bypass': True,
        'geo_bypass_country': 'US',
        
        # Additional anti-detection measures
        'socket_timeout': 60,
        'httpproxy': None,  # Don't use HTTP proxies by default (uses system proxy)
        'age_limit': None,
    }

def extract_video_info(url: str) -> Optional[Dict[str, Any]]:
    """
    Safely extract YouTube video information
    
    Args:
        url: YouTube video URL
    
    Returns:
        Dictionary with video info or None if error
    """
    try:
        ydl_opts = get_yt_dlp_options()
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info
    except Exception as e:
        print(f"Error extracting video info: {e}")
        return None

def is_bot_detection_error(error_msg: str) -> bool:
    """
    Check if error is due to bot detection
    
    Args:
        error_msg: Error message string
    
    Returns:
        True if bot detection error, False otherwise
    """
    bot_keywords = [
        'sign in to confirm',
        'bot',
        '429',
        '403',
        'forbidden',
        'too many requests',
        'rate limit',
        'captcha',
        'please try again',
    ]
    
    error_lower = error_msg.lower()
    return any(keyword in error_lower for keyword in bot_keywords)

# Alternative: Use web scraping as fallback
def get_video_title_from_html(html: str) -> Optional[str]:
    """
    Extract video title from HTML as fallback method
    
    Args:
        html: HTML content
    
    Returns:
        Video title or None
    """
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        
        # Look for title in meta tags
        title_tag = soup.find('meta', property='og:title')
        if title_tag:
            return title_tag.get('content')
        
        # Try other title tags
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.string
        
        return None
    except Exception as e:
        print(f"Error extracting title from HTML: {e}")
        return None
