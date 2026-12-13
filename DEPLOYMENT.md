# 🚀 Deployment Guide

[Open the deployed Workstreet app](https://workstreet.streamlit.app/) · [Submission checklist](SUBMISSION_CHECKLIST.md) · [README](README.md)

---

## Deployment Options

| Platform | Difficulty | Cost | Best For |
|----------|-----------|------|----------|
| **Streamlit Cloud** | ⭐ Easy | Free | Quick demos, portfolios |
| **Heroku** | ⭐⭐ Medium | $7/mo | Production apps |
| **Railway** | ⭐⭐ Medium | $5/mo | Modern PaaS |
| **Docker + VPS** | ⭐⭐⭐ Hard | $5-20/mo | Full control |
| **AWS/GCP** | ⭐⭐⭐⭐ Expert | Variable | Enterprise |

**Recommended**: Start with **Streamlit Cloud** for free hosting.

---

## ☁️ Streamlit Community Cloud (Recommended)

### Prerequisites
- [x] GitHub account
- [x] workstreet repository pushed to GitHub
- [x] API keys ready

### Deployment Steps

#### 1. Prepare Repository

**Verify these files exist**:
```bash
✓ app.py
✓ requirements.txt
✓ .streamlit/config.toml (optional)
✓ README.md
```

**Check requirements.txt**:
```bash
cat requirements.txt  # Verify it has streamlit==1.41.1
```

#### 2. Sign Up for Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io/)
2. Click **"Sign in with GitHub"**
3. Authorize Streamlit

#### 3. Deploy App

1. Click **"New app"**
2. Select:
   - **Repository**: `rakinmohammedrafeeq/workstreet`
   - **Branch**: `main`
   - **Main file**: `app.py`
3. Click **"Advanced settings"**

#### 4. Add Secrets

In **Secrets** section, add:

```toml
# .streamlit/secrets.toml format

GOOGLE_API_KEY = "AIzaSy..."
ADZUNA_APP_ID = "12345"
ADZUNA_APP_KEY = "abcdef..."
GEMINI_MODEL = "gemini-3.1-flash-lite"
```

**⚠️ Important**: 
- Use actual values, not placeholders
- Use TOML format (with quotes)
- Don't commit this to Git!

#### 5. Deploy

1. Click **"Deploy!"**
2. Wait 2-5 minutes for build
3. Open the URL assigned by Streamlit. The project deployment is [workstreet.streamlit.app](https://workstreet.streamlit.app/).

#### 6. Test Deployment

**Test checklist**:
- [ ] App loads without errors
- [ ] Can enter a request
- [ ] Clear request works (e.g., "Data Analyst, Bangalore")
- [ ] Ambiguous request triggers clarification
- [ ] Market brief generates
- [ ] Downloads work (JSON + Markdown)

### Updating Deployed App

**Changes auto-deploy when you push to GitHub**:
```bash
# Make changes locally
git add .
git commit -m "feat: add new feature"
git push origin main

# Streamlit Cloud detects push and redeploys automatically
```

**Manual redeploy**:
1. Go to app dashboard on Streamlit Cloud
2. Click **"⋮" menu** → **"Reboot app"**

### Custom Domain (Optional)

Streamlit Cloud supports custom domains:
1. Go to app settings
2. Click **"Custom domain"**
3. Add your domain (e.g., `workstreet.yourdomain.com`)
4. Update DNS with provided CNAME record

---

## 🐳 Docker Deployment

### Create Dockerfile

```dockerfile
# workstreet/Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose Streamlit port
EXPOSE 8501

# Health check
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Run app
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Docker Compose (with environment)

```yaml
# docker-compose.yml
version: '3.8'

services:
  workstreet:
    build: .
    ports:
      - "8501:8501"
    environment:
      - GOOGLE_API_KEY=${GOOGLE_API_KEY}
      - ADZUNA_APP_ID=${ADZUNA_APP_ID}
      - ADZUNA_APP_KEY=${ADZUNA_APP_KEY}
      - GEMINI_MODEL=gemini-3.1-flash-lite
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### Build and Run

```bash
# Build image
docker build -t workstreet:latest .

# Run with .env file
docker run -p 8501:8501 --env-file .env workstreet:latest

# Or use docker-compose
docker-compose up -d
```

### Deploy to VPS

```bash
# On your server (DigitalOcean, Linode, etc.)

# 1. Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# 2. Clone repository
git clone https://github.com/rakinmohammedrafeeq/workstreet.git
cd workstreet

# 3. Create .env with secrets
nano .env  # Add your API keys

# 4. Run with docker-compose
docker-compose up -d

# 5. Check status
docker-compose logs -f
```

**Access**: `http://your-server-ip:8501`

---

## 🚂 Railway Deployment

### Quick Deploy

1. Go to [railway.app](https://railway.app)
2. Click **"New Project"** → **"Deploy from GitHub repo"**
3. Select `rakinmohammedrafeeq/workstreet`
4. Railway auto-detects Python and Streamlit

### Configure

1. Add environment variables:
   ```
   GOOGLE_API_KEY=...
   ADZUNA_APP_ID=...
   ADZUNA_APP_KEY=...
   ```

2. Set start command (if needed):
   ```bash
   streamlit run app.py --server.port $PORT --server.address 0.0.0.0
   ```

3. Use the domain assigned to your service in Railway.

**Cost**: Free $5 credit/month, then ~$5/mo for hobby usage

---

## 🌐 Heroku Deployment

### Setup Files

**Procfile**:
```bash
web: streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

**runtime.txt**:
```
python-3.10.14
```

**Note**: See the [Python setup notes](PYTHON_COMPATIBILITY.md) before selecting a runtime.

### Deploy

```bash
# Install Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Login
heroku login

# Create app
heroku create workstreet-prod

# Add environment variables
heroku config:set GOOGLE_API_KEY="AIzaSy..."
heroku config:set ADZUNA_APP_ID="12345"
heroku config:set ADZUNA_APP_KEY="abcdef..."

# Deploy
git push heroku main

# Open app
heroku open
```

**Cost**: $7/mo for Hobby dyno (required for custom domain)

---

## 🔒 Production Security

### Environment Variables

**Never commit secrets**:
```bash
# ✅ Good: Use environment variables
os.getenv("GOOGLE_API_KEY")

# ❌ Bad: Hardcode in source
api_key = "AIzaSy123..."  # DON'T DO THIS
```

### Rate Limiting

Add to `app.py` for public deployments:

```python
import streamlit as st
from datetime import datetime, timedelta

# Simple rate limit: 10 requests per hour per session
if 'request_count' not in st.session_state:
    st.session_state.request_count = 0
    st.session_state.last_reset = datetime.now()

# Reset counter hourly
if datetime.now() - st.session_state.last_reset > timedelta(hours=1):
    st.session_state.request_count = 0
    st.session_state.last_reset = datetime.now()

# Check limit
if st.session_state.request_count >= 10:
    st.error("Rate limit exceeded. Try again in an hour.")
    st.stop()

st.session_state.request_count += 1
```

### HTTPS

**Streamlit Cloud**: Automatic HTTPS

**Custom deployment**: Use reverse proxy (Nginx + Let's Encrypt):

```nginx
# /etc/nginx/sites-available/workstreet
server {
    listen 80;
    server_name workstreet.example.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name workstreet.example.com;
    
    ssl_certificate /etc/letsencrypt/live/workstreet.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/workstreet.example.com/privkey.pem;
    
    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

---

## 📊 Monitoring

### Streamlit Cloud Metrics

Built-in dashboard shows:
- Request count
- Response times
- Error rates
- Resource usage

### Custom Monitoring

Add to `app.py`:

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Log key events
logger.info(f"New request: {user_request}")
logger.info(f"Graph completed in {duration}s")
logger.error(f"API error: {error}")
```

---

## 🔄 CI/CD Pipeline

GitHub Actions auto-deploys on push:

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to Streamlit Cloud
        # Streamlit Cloud auto-deploys on push
        run: echo "Deployment triggered"
      
      - name: Notify
        run: echo "✅ Deployed to production"
```

---

## 📋 Pre-Deployment Checklist

Before deploying to production:

- [ ] All tests passing (`pytest tests/`)
- [ ] Code quality checks pass (`ruff check`)
- [ ] README.md updated with deployment URL
- [ ] API keys stored securely (not in code)
- [ ] Rate limiting implemented (if public)
- [ ] Error handling tested
- [ ] Sample runs generated and verified
- [ ] Documentation complete
- [ ] `.gitignore` excludes sensitive files
- [ ] Environment variables documented in `.env.example`

---

## 🆘 Troubleshooting Deployment

### App Crashes on Startup

**Check logs**:
```bash
# Streamlit Cloud: View logs in dashboard
# Docker: docker-compose logs -f
# Heroku: heroku logs --tail
```

**Common issues**:
1. Missing dependencies in `requirements.txt`
2. Invalid API keys in environment
3. Port binding issues
4. Import errors (wrong Python version)

### Slow Performance

**Optimize**:
1. Use `@st.cache_data` for expensive operations
2. Implement request queuing
3. Add connection pooling for APIs
4. Use async for parallel operations

### High Costs

**Reduce**:
1. Implement aggressive caching
2. Set request limits per user
3. Use smaller LLM models for dev/staging
4. Monitor API usage dashboards

---

## 📚 Additional Resources

- [Streamlit Cloud Docs](https://docs.streamlit.io/streamlit-community-cloud)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [Heroku Python Guide](https://devcenter.heroku.com/articles/getting-started-with-python)
- [Railway Deployment Docs](https://docs.railway.app/deploy/deployments)

---

**Need help?** Open an issue on [GitHub](https://github.com/rakinmohammedrafeeq/workstreet/issues)
