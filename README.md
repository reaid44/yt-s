# Web & YouTube Scraper Application

A powerful Flask-based web scraping application with YouTube video and playlist support.

## Features

✨ **Web Scraping**
- Static content scraping with proxy rotation
- Dynamic JavaScript-rendered content with Playwright
- Random user agent generation
- Automatic proxy failover

🎬 **YouTube Support**
- Video information extraction (title, views, likes, duration)
- Playlist information retrieval
- Format availability checking
- Upload date and channel information
- Video description extraction

🔒 **Security**
- Proxy rotation for anonymity
- Random delays between requests
- Multiple user agent support
- Error handling and validation

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd yt-s

# Install dependencies
pip install -r requirements.txt

# Install Chromium for Playwright (Optional, for dynamic content)
python -m playwright install chromium
```

## Usage

### Web Interface

```bash
python app.py
```

Visit `http://localhost:5000` in your browser.

### API Endpoint

```bash
curl -X POST http://localhost:5000/api/scrape \
  -H "Content-Type: application/json" \
  -d '{"url": "https://youtube.com/watch?v=..."}'
```

### Python Example

```python
import requests

# YouTube Video
response = requests.post('http://localhost:5000/api/scrape', json={
    'url': 'https://youtube.com/watch?v=dQw4w9WgXcQ'
})
print(response.json())

# Website
response = requests.post('http://localhost:5000/api/scrape', json={
    'url': 'https://example.com',
    'type': 'dynamic'
})
print(response.json())
```

## File Structure

```
yt-s/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── utils.py               # Utility functions
├── constants.py           # Constants and directory paths
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── templates/
│   └── index.html        # Web interface
├── static/               # Static assets
└── logs/                 # Application logs
```

## Configuration

Edit `config.py` to customize:
- Proxy settings
- Request timeouts
- Browser settings
- Debug mode

## Dependencies

- **Flask** - Web framework
- **requests** - HTTP library
- **BeautifulSoup4** - HTML parsing
- **yt-dlp** - YouTube scraping
- **Playwright** - Browser automation
- **fake-useragent** - Random user agents
- **lxml** - XML/HTML processing

## Error Handling

The app handles:
- Invalid URLs
- Network timeouts
- Proxy failures
- JavaScript rendering issues
- YouTube access restrictions

## Health Check

```bash
curl http://localhost:5000/health
```

## Troubleshooting

### Playwright Issues
```bash
python -m playwright install chromium
```

### Proxy List Errors
The app uses a GitHub-hosted proxy list. If it fails, it will retry automatically.

### YouTube Errors
- Ensure yt-dlp is installed: `pip install --upgrade yt-dlp`
- Check video availability in your region

## License

MIT License

## Author

Created for web scraping education and data collection.

---

**⚠️ Disclaimer**: Always respect robots.txt and website ToS when scraping.