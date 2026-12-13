# ⚡ Quick Start Guide

[Try the live app](https://workstreet.streamlit.app/) or follow the steps below to run it locally.

---

## Prerequisites Check

- [ ] [Python 3.12](PYTHON_COMPATIBILITY.md) installed
- [ ] Git installed
- [ ] Google Gemini API key ready
- [ ] Adzuna API credentials ready

**Don't have API keys?** See [Getting API Keys](#getting-api-keys) below.

---

## Installation

Choose one set of commands. If you already have the repository, skip the clone command and open its folder. Keep any existing `.env` file.

### Windows PowerShell

```powershell
git clone https://github.com/rakinmohammedrafeeq/workstreet.git
Set-Location workstreet
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

### macOS and Linux

```bash
git clone https://github.com/rakinmohammedrafeeq/workstreet.git
cd workstreet
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
test -e .env || cp .env.example .env
```

### Configure and run

Open `.env` in a text editor. Replace all three placeholders with your [API credentials](#getting-api-keys). Keep this file private. For Streamlit Cloud, follow the [deployment guide](DEPLOYMENT.md) and quote the TOML values.

```dotenv
GOOGLE_API_KEY=your_google_api_key
ADZUNA_APP_ID=your_adzuna_app_id
ADZUNA_APP_KEY=your_adzuna_app_key
```

Save the file, then start the app in the activated environment.

```bash
python -m streamlit run app.py
```

Open the local address shown in the terminal, usually `http://localhost:8501`.

---

## First Test Run

### Test 1: Clear Request (No Clarification)

**Input**: `Data Analyst, Bangalore`

**Expected Behavior**:
- ✅ No clarification questions
- ✅ Searches immediately
- ✅ Shows market insights
- ✅ Downloads available (JSON + Markdown)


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


---

## Getting API Keys

### Google Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/apikey)
2. Sign in with Google account
3. Click **"Create API Key"**
4. Copy the key (starts with `AIzaSy...`)
5. Paste into `.env` as `GOOGLE_API_KEY`


### Adzuna API Credentials

1. Go to [Adzuna Developer Portal](https://developer.adzuna.com/)
2. Click **"Register"** (or sign in)
3. Create a new application:
   - **Name**: `workstreet` (or anything)
   - **Description**: `Talent market intelligence`
4. Get your credentials:
   - **App ID**: Copy the exact value, including letters
   - **App Key**: Long alphanumeric string
5. Add to `.env`:
   ```bash
   ADZUNA_APP_ID=your_app_id_here
   ADZUNA_APP_KEY=your_app_key_here
   ```


---

## Troubleshooting

### "Module not found" Error

Activate the virtual environment using the [Windows](#windows-powershell) or [macOS and Linux](#macos-and-linux) steps, then run `python -m pip install -r requirements.txt`.

### "Invalid API Key" Error

Check that `.env` is in the project root and all three values match the provider dashboards. Restart Streamlit after changes. For a hosted instance, verify the [deployment secrets](DEPLOYMENT.md).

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
python --version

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
   - [Technical Write-up](docs/technical_writeup.md) - Workflow and design decisions

3. **Deploy** (optional):
   - See [README.md - Deployment](README.md#deployment)

---

## Common Questions

**Q: How much does it cost to run?**
A: Check the current quotas and pricing in both provider dashboards.

**Q: Can I use a different LLM?**
A: Yes, modify `src/config.py` to use OpenAI, Anthropic, or others. Update the model initialization in relevant files.

**Q: Where is my data stored?**
A: Checkpoints are in memory. The app sends prompts and job text to Gemini and job search parameters to Adzuna.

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
