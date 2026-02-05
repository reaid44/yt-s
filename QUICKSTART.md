## 🚀 Quick Start Guide

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Installation & Setup

#### 1. Install Dependencies
```bash
cd /workspaces/yt-s
pip install -r requirements.txt
```

#### 2. (Optional) Install Playwright Browsers
For better dynamic content scraping:
```bash
python -m playwright install chromium
```

#### 3. Run the App
```bash
python app.py
```

You should see:
```
* Serving Flask app 'app'
* Debug mode: on
* Running on http://127.0.0.1:5000
```

#### 4. Access the App
Open your browser and go to: **http://localhost:5000**

### Usage

#### Via Web Interface
1. Paste a YouTube video URL or any website URL
2. Select scraping method (Auto, Static, or Dynamic)
3. Click "🚀 Start Scraping"
4. View results with formatting

#### Via API
```bash
# YouTube Video
curl -X POST http://localhost:5000/api/scrape \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.youtube.com/watch?v=VIDEO_ID"}'

# Website
curl -X POST http://localhost:5000/api/scrape \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

#### Example URLs to Test
- YouTube (Oldest video - usually works): `https://www.youtube.com/watch?v=jNQXAC9IVRw`
- YouTube Playlist: `https://www.youtube.com/playlist?list=PLAYLIST_ID`
- Any website: `https://example.com`

### Troubleshooting

#### YouTube Bot Detection Error
If you get: *"YouTube detected bot behavior. Try again in a few moments..."*

**Solutions:**
1. Wait 5-10 minutes
2. Switch to different WiFi/network
3. Try a simpler test URL
4. Use a different device
5. Check [BOT_DETECTION_SOLUTIONS.md](BOT_DETECTION_SOLUTIONS.md)

#### Port Already in Use
If you get: *"Address already in use"*

```bash
# Kill existing process
pkill -f "python app.py"

# Or use a different port
python app.py --port 5001
```

#### Import Errors
```bash
# Reinstall all packages
pip install --upgrade -r requirements.txt

# For yt-dlp specifically
pip install --upgrade yt-dlp
```

#### Playwright Issues
```bash
# Reinstall Chromium
python -m playwright install --with-deps

# Or uninstall and reinstall
pip uninstall -y playwright
pip install playwright
python -m playwright install chromium
```

### Configuration

Edit `config.py` or `.env` to customize:
- Debug mode
- Request timeouts
- Delay between requests
- Proxy settings
- Browser settings

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Web interface |
| `/` | POST | Form submission |
| `/api/scrape` | POST | JSON API |
| `/health` | GET | Health check |

### Response Formats

**Successful YouTube Response:**
```json
{
  "type": "youtube",
  "title": "Video Title",
  "channel": "Channel Name",
  "duration": "1h 23m 45s",
  "views": 1000000,
  "likes": 50000
}
```

**Error Response:**
```json
{
  "error": "YouTube bot detection triggered. Please try again in a few moments."
}
```

### Performance Tips

- Space out requests (wait 10-30 seconds between videos)
- Use different networks if making many requests
- Prefer the web browser for reliable access
- Use Official YouTube API for production applications

### File Structure

```
yt-s/
├── app.py                  # Main Flask app
├── config.py               # Configuration
├── utils.py                # Utility functions
├── constants.py            # Constants
├── youtube_helper.py       # YouTube-specific helpers
├── requirements.txt        # Dependencies
├── .env                    # Environment variables
├── templates/
│   └── index.html         # Web interface
├── BOT_DETECTION_SOLUTIONS.md
├── BOT_DETECTION_FIX_CHANGELOG.md
└── README.md
```

### Stop the App

Press `CTRL+C` in the terminal to stop the Flask server.

### Getting Help

1. Check [BOT_DETECTION_SOLUTIONS.md](BOT_DETECTION_SOLUTIONS.md)
2. Review [README.md](README.md) for full documentation
3. Check `config.py` for configuration options
4. Review error messages carefully for hints

### Security Notes

- Don't share the app on public networks
- Change `SECRET_KEY` in `config.py` for production
- Respect YouTube's Terms of Service
- Use responsibly and ethically
- Consider using Official YouTube API for serious projects

### Next Steps

After running successfully:
1. Try different URLs
2. Explore API endpoints with curl/Postman
3. Customize configuration for your needs
4. Read full documentation in README.md
5. Check BOT_DETECTION_SOLUTIONS.md if issues arise

---

Happy Scraping! 🎉
