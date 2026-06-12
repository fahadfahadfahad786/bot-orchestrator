# Bot Orchestrator

A Flask web app for creating bots that scrape Google Maps business data, filter leads, and export results.

Works in **demo mode** out of the box — no API key required. Add your Google Maps API key to pull live data.

---

## Quick start (local)

```bash
# 1. Clone / unzip the project
cd bot-orchestrator

# 2. Create virtual environment
python -m venv venv

# 3. Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. (Optional) Set up your .env
cp .env.example .env
# Edit .env and add your GOOGLE_MAPS_API_KEY

# 6. Run
python run.py

# Open http://localhost:5000
```

---

## Adding your Google Maps API key

1. Go to https://console.cloud.google.com/
2. Create a project → enable **Places API**
3. Create an API key under Credentials
4. Copy `.env.example` → `.env`
5. Set `GOOGLE_MAPS_API_KEY=your_key_here`
6. Restart the app

When a real key is present, bots will hit the live API instead of demo data.

---

## Deploying to Hostinger

1. Upload all files via FTP / SSH to your hosting folder
2. In Hostinger panel → **Setup Python App**
   - Python version: 3.9+
   - Application root: your folder
   - Startup file: `wsgi.py`
3. SSH in and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Add environment variables in the Hostinger panel (or edit `.env` on the server)
5. Restart the app

For production with gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:8000 wsgi:application
```

---

## Features

- Create unlimited bots with custom query + location
- Filter businesses without websites (lead gen)
- Export results as CSV, JSON, or Excel
- Full workflow logs per bot
- Persistent SQLite database
- Hostinger-ready via `wsgi.py`
