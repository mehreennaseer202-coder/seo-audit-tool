# Instant SEO Auditor - Deployable Version

Host this online and share audit links with clients!

## Free Hosting Options

### 1. Render.com (Recommended - FREE)
1. Go to https://render.com and sign up with GitHub
2. Click "New Web Service"
3. Connect your GitHub repo (or upload files directly)
4. Select Python environment
5. Build command: `pip install -r requirements.txt`
6. Start command: `gunicorn app:app`
7. Click Deploy - done! You get a public URL like `https://instant-seo-auditor.onrender.com`

### 2. Railway.app (FREE tier)
1. Go to https://railway.app
2. New Project -> Deploy from GitHub repo
3. Railway auto-detects Python and deploys

### 3. PythonAnywhere (FREE)
1. Go to https://pythonanywhere.com
2. Upload files via Files tab
3. Open Bash console, run: `pip install -r requirements.txt`
4. Create a web app with Flask
5. Set WSGI to point to `app.py`

## Local Testing

```bash
pip install -r requirements.txt
python app.py
```

Open browser to http://localhost:5000

## API Usage

```bash
curl "https://your-app-url.com/api/audit?url=21club.com"
```

Returns JSON with full audit data.
