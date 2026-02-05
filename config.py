"""
Configuration for Web & YouTube Scraper Flask App
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Flask Configuration
DEBUG = True
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-this')

# Proxy Configuration
PROXY_URL = "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt"
PROXY_TIMEOUT = 10
MAX_PROXIES_TO_TRY = 10

# Request Configuration
REQUEST_TIMEOUT = 8
RANDOM_DELAY_MIN = 1
RANDOM_DELAY_MAX = 3

# YouTube Configuration
YT_DLP_QUIET = True
YT_DLP_NO_WARNINGS = True

# Browser Configuration
BROWSER_HEADLESS = True
BROWSER_TIMEOUT = 30000

# App Configuration
MAX_URL_LENGTH = 2000
SUPPORTED_PROTOCOLS = ['http', 'https']
