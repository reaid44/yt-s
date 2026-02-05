import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Directory structure
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')

# Ensure directories exist
os.makedirs(TEMPLATES_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# Supported URL patterns
YOUTUBE_PATTERNS = [
    r'(https?://)?(www\.)?youtube\.com',
    r'(https?://)?(www\.)?youtu\.be',
    r'(https?://)?(www\.)?youtube-nocookie\.com',
]

# HTTP Status codes
HTTP_OK = 200
HTTP_BAD_REQUEST = 400
HTTP_NOT_FOUND = 404
HTTP_SERVER_ERROR = 500
