"""
Advanced YouTube Scraping Module
Includes multiple strategies to bypass bot detection
"""

import yt_dlp
import time
import random
from urllib.error import URLError

class YouTubeScraperAdvanced:
    """Advanced YouTube scraper with multiple bot detection bypass strategies"""
    
    @staticmethod
    def get_base_options():
        """Get base yt-dlp options"""
        return {
            'skip_download': True,
            'socket_timeout': 30,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'DNT': '1',
            },
            'geo_bypass': True,
            'geo_bypass_country': 'US',
            'quiet': False,
            'no_warnings': False,
            'extractor_args': {
                'youtube': {
                    'skip_unavailable_videos': True,
                    'player_client': ['web', 'android', 'ios'],
                }
            },
            'socket_timeout': 30,
            'default_search': 'auto',
        }
    
    @staticmethod
    def scrape_video_with_retry(url, max_retries=3):
        """
        Scrape YouTube video with retry logic and delays
        """
        for attempt in range(max_retries):
            try:
                ydl_opts = YouTubeScraperAdvanced.get_base_options()
                
                # Add delay between retries
                if attempt > 0:
                    delay = random.uniform(2, 5) * attempt
                    time.sleep(delay)
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    return {
                        'success': True,
                        'title': info.get('title'),
                        'uploader': info.get('uploader'),
                        'duration': info.get('duration'),
                        'view_count': info.get('view_count'),
                        'like_count': info.get('like_count'),
                        'upload_date': info.get('upload_date'),
                        'description': info.get('description', '')[:200],
                        'video_id': info.get('id'),
                        'formats': len(info.get('formats', [])),
                    }
                    
            except Exception as e:
                error_msg = str(e)
                
                # Check for bot detection
                if "Sign in to confirm" in error_msg or "bot" in error_msg.lower():
                    if attempt < max_retries - 1:
                        # Wait longer on bot detection
                        wait_time = random.uniform(5, 15) * (attempt + 1)
                        time.sleep(wait_time)
                        continue
                    else:
                        return {
                            'success': False,
                            'error': 'Bot detection triggered. Try again in a few moments.',
                            'attempt': attempt + 1
                        }
                
                # Other errors
                if attempt == max_retries - 1:
                    return {
                        'success': False,
                        'error': error_msg[:150],
                        'attempt': attempt + 1
                    }
        
        return {
            'success': False,
            'error': 'Max retries exceeded',
            'attempt': max_retries
        }
    
    @staticmethod
    def scrape_playlist_with_retry(url, max_retries=3):
        """
        Scrape YouTube playlist with retry logic
        """
        for attempt in range(max_retries):
            try:
                ydl_opts = YouTubeScraperAdvanced.get_base_options()
                ydl_opts['extract_flat'] = 'in_playlist'
                
                if attempt > 0:
                    delay = random.uniform(2, 5) * attempt
                    time.sleep(delay)
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    entries = info.get('entries', [])
                    
                    return {
                        'success': True,
                        'title': info.get('title'),
                        'uploader': info.get('uploader'),
                        'video_count': len(entries),
                        'videos': [
                            {
                                'title': v.get('title'),
                                'url': v.get('url'),
                                'id': v.get('id'),
                            }
                            for v in entries[:10]  # First 10 videos
                        ]
                    }
                    
            except Exception as e:
                error_msg = str(e)
                
                if "Sign in to confirm" in error_msg or "bot" in error_msg.lower():
                    if attempt < max_retries - 1:
                        wait_time = random.uniform(5, 15) * (attempt + 1)
                        time.sleep(wait_time)
                        continue
                    else:
                        return {
                            'success': False,
                            'error': 'Bot detection triggered. Try again in a few moments.',
                            'attempt': attempt + 1
                        }
                
                if attempt == max_retries - 1:
                    return {
                        'success': False,
                        'error': error_msg[:150],
                        'attempt': attempt + 1
                    }
        
        return {
            'success': False,
            'error': 'Max retries exceeded',
            'attempt': max_retries
        }
