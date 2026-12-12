# ⚡ Quick Start Guide

Get workstreet running in 5 minutes.

---

## Prerequisites Check

- [ ] Python 3.10+ installed (3.10, 3.11, 3.12, 3.13, 3.14, or 3.15)
- [ ] Git installed
- [ ] Google Gemini API key ready
- [ ] Adzuna API credentials ready

**Don't have API keys?** See [Getting API Keys](#getting-api-keys) below.

---

## Installation (3 Steps)

### 1️⃣ Clone & Setup

```bash
# Clone repository
git clone https://github.com/rakinmohammedrafeeq/workstreet.git
cd workstreet

# Create virtual environment
python -m venv .venv

# Activate it
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

### 2️⃣ Configure API Keys

```bash
# Copy template
cp .env.example .env

# Edit .env with your keys (use notepad, vim, or any editor)
notepad .env  # Windows
nano .env     # Mac/Linux
```

**Add your actual keys:**
```bash
GOOGLE_API_KEY=AIzaSy... # Your actual Gemini key
ADZUNA_APP_ID=abc123    # Your Adzuna app ID
ADZUNA_APP_KEY=def456   # Your Adzuna app key
```

### 3️⃣ Run the Application

```bash
streamlit run app.py
```

**Opens automatically at**: `http://localhost:8501`

---

## First Test Run

### Test 1: Clear Request (No Clarification)

**Input**: `Data Analyst, Bangalore`

**Expected Behavior**:
- ✅ No clarification questions
- ✅ Searches immediately
- ✅ Shows market insights
- ✅ Downloads available (JSON + Markdown)

**Time**: ~30-60 seconds

### Test 2: Ambiguous Request (With Clarification)

**Input**: `Engineer, Texas`

**Expected Behavior**:
- ✅ Agent pauses and asks questions
- ✅ Questions appear in UI
- ✅ You answer the questions
- ✅ Agent resumes automatically
- ✅ Generates market brief

**Sample Answers**:
- "Which engineering discipline?" → `Software Engineering`
- "Which city/region?" → `Austin`
- "What seniority level?" → `Mid-level`

**Time**: ~45-90 seconds (including interaction)

---

## Getting API Keys

### Google Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with Google account
3. Click **"Create API Key"**
4. Copy the key (starts with `AIzaSy...`)
5. Paste into `.env` as `GOOGLE_API_KEY`

**Cost**: Free tier available (60 requests/minute)

### Adzuna API Credentials

1. Go to [Adzuna Developer Portal](https://developer.adzuna.com/)
2. Click **"Register"** (or sign in)
3. Create a new application:
   - **Name**: `workstreet` (or anything)
   - **Description**: `Talent market intelligence`
4. Get your credentials:
   - **App ID**: Usually numeric
   - **App Key**: Long alphanumeric string
5. Add to `.env`:
   ```bash
   ADZUNA_APP_ID=your_app_id_here
   ADZUNA_APP_KEY=your_app_key_here
   ```

**Cost**: Free tier available (up to 5,000 calls/month)

---

## Troubleshooting

### "Module not found" Error

```bash
# Make sure virtual environment is activated
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux

# Reinstall dependencies
pip install -r requirements.txt
```

### "Invalid API Key" Error

**Check**:
1. `.env` file exists in project root
2. Keys are on correct lines (no spaces around `=`)
3. Keys are actual values (not `your_key_here`)
4. No quotes around keys

**Example of CORRECT .env**:
```bash
GOOGLE_API_KEY=AIzaSyABC123XYZ456
ADZUNA_APP_ID=12345
ADZUNA_APP_KEY=abcdef123456
```

**Example of WRONG .env**:
```bash
GOOGLE_API_KEY = "AIzaSyABC123XYZ456"  # ❌ Spaces and quotes
ADZUNA_APP_ID= your_app_id_here        # ❌ Placeholder not replaced
```

### Streamlit Won't Start

```bash
# Check if already running
# Close any browser tabs with localhost:8501

# Try a different port
streamlit run app.py --server.port 8502

# Clear Streamlit cache
streamlit cache clear
```

### "No module named 'src'" Error

```bash
# Make sure you're in the workstreet directory
pwd  # Should show: .../workstreet

# If not, navigate there
cd path/to/workstreet
```

### Tests Fail

```bash
# Run tests with verbose output
pytest tests/ -v

# If import errors, ensure you're in the right directory
# and virtual environment is activated
```

---

## Verify Installation

Run these commands to verify everything works:

```bash
# 1. Check Python version
python --version  # Should be 3.10+ (tested up to 3.15)

# 2. Test imports
python -c "from src.graph import build_graph; print('✓ Graph imports OK')"

# 3. Run tests
pytest tests/ -q  # Should show 93 passed

# 4. Check config
python -c "from src.config import config; print('✓ Config loaded')"
```

**All pass?** You're ready to go! 🚀

---

## Next Steps

1. **Run sample generation** (optional):
   ```bash
   python scripts/generate_samples.py
   ```

2. **Read documentation**:
   - [Architecture](docs/architecture.md) - How it works
   - [Technical Write-up](docs/technical_writeup.md) - Assessment summary

3. **Deploy** (optional):
   - See [README.md - Deployment](README.md#-deployment)

---

## Common Questions

**Q: How much does it cost to run?**
A: Free tier is sufficient for testing. Both APIs have generous free tiers.

**Q: Can I use a different LLM?**
A: Yes, modify `src/config.py` to use OpenAI, Anthropic, or others. Update the model initialization in relevant files.

**Q: Where is my data stored?**
A: Locally only. The app doesn't persist data between runs. Checkpointer is in-memory.

**Q: Can I deploy this publicly?**
A: Yes! See deployment section in main README. Consider rate limiting for public deployments.

**Q: The LLM gives weird responses**
A: Check your API key is valid. Gemini's free tier may have rate limits. Try again in a moment.

---

## Get Help

- **Issues**: https://github.com/rakinmohammedrafeeq/workstreet/issues
- **Main README**: [README.md](README.md)
- **Full Docs**: [docs/](docs/)

---

**Ready to analyze talent markets!** 🎯
