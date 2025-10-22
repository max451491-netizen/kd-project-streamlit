# KD-PROJECT - PythonAnywhere Version

**Lightweight AI Article Assistant** for querying articles from Kinima Dimokratias (Κίνημα Δημοκρατίας).

This is a simplified version of the full KD-PROJECT, optimized for deployment on PythonAnywhere with minimal dependencies.

## 🎯 What This Does

An AI-powered agent that helps you find and retrieve articles from a PostgreSQL database by:
- **Date & Time**: Get articles from specific dates (with optional time filtering)
- **Article Details**: Retrieve full information about specific articles

## 🏗️ Architecture

```
agent/
├── kd_agent.py          # Main AI agent (Pydantic AI + Gemini)
├── tools.py             # Agent tools (date search, article details)
├── dependencies.py      # Database connection & schemas
├── utils.py             # Helper utilities
├── api.py               # FastAPI backend
└── system_prompt.txt    # Agent instructions

web_ui.py                # Streamlit chat interface
images/                  # Logo and assets
requirements.txt         # Dependencies (~200-300 MB with Streamlit)
```

## 📦 Tech Stack

- **AI**: Pydantic AI + Google Gemini 2.0 Flash
- **Database**: Neon PostgreSQL (external)
- **Web UI**: Streamlit
- **API**: FastAPI + Uvicorn (optional)
- **Language**: Python 3.12+

## 🚀 Deployment to PythonAnywhere

### Step 1: Clone Repository

```bash
git clone https://github.com/EmLou1/KD_project_pythonanywhere_version.git
cd KD_project_pythonanywhere_version
```

### Step 2: Install Dependencies

On PythonAnywhere bash console:

```bash
# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

Create a `.env` file in the project root:

```bash
GEMINI_API_KEY=your_google_gemini_api_key_here
DATABASE_URL=your_neon_postgresql_connection_string
```

**Important**:
- Get your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
- Your Neon PostgreSQL URL should be in the format: `postgresql://user:password@host/database`

### Step 4: Run Streamlit App

**Option A: Run locally for testing**
```bash
streamlit run web_ui.py
```

**Option B: Deploy on PythonAnywhere**

PythonAnywhere doesn't directly support Streamlit in the free tier. You have two options:

**1. Use Streamlit Cloud (Recommended for Streamlit UI)**
- Go to [share.streamlit.io](https://share.streamlit.io)
- Connect your GitHub repository
- Deploy `web_ui.py` directly
- Free and optimized for Streamlit

**2. Use PythonAnywhere with FastAPI (No visual UI)**
On PythonAnywhere Web tab:
1. Create a new web app (Python 3.12)
2. Edit WSGI configuration file:

```python
import sys
import os

project_home = '/home/yourusername/KD_project_pythonanywhere_version'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from dotenv import load_dotenv
load_dotenv(os.path.join(project_home, '.env'))

from agent.api import app as application
```

3. Set virtual environment path: `/home/yourusername/KD_project_pythonanywhere_version/venv`
4. Click "Reload"

### Step 5: Access Your App

**Streamlit Cloud**: `https://your-app-name.streamlit.app`
**PythonAnywhere API**: `https://yourusername.pythonanywhere.com`

## 💡 Usage Examples

### Via Streamlit Web UI (Recommended)

Simply visit your app URL and use the chat interface:
- Type in Greek: "Δώσε μου τα σημερινά άρθρα"
- Type in English: "Give me today's articles"
- Visual chat interface with processing steps
- Party-branded design with logo

### Via API (Optional)

```bash
# Get today's articles
curl -X POST https://yourusername.pythonanywhere.com/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "σημερινά άρθρα"}'

# Get article details
curl -X POST https://yourusername.pythonanywhere.com/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "δώσε μου λεπτομέρειες για το άρθρο 2184"}'
```

### Supported Queries

**Greek:**
- "Δώσε μου τα σημερινά άρθρα"
- "Ποια άρθρα έχουμε στις 22/10/2025;"
- "Άρθρα της 22/10/2025 μετά τις 14:00"
- "Δώσε μου λεπτομέρειες για το άρθρο 2184"

**English:**
- "Give me today's articles"
- "What articles do we have on 22/10/2025?"
- "Articles from 22/10/2025 after 14:00"
- "Get details for article 2184"

## 📊 Database Requirements

Your PostgreSQL database must have an `articles` table with:
- `article_id` (integer)
- `title` (text)
- `description` (text)
- `date` (timestamp)
- `content` (text)
- `url` (text)
- `summary` (text, optional)

## 🔄 Updating Articles

**Note**: This lightweight version doesn't include scrapers. To add new articles:
1. Use the full KD-PROJECT locally to scrape and process articles
2. Articles are automatically saved to your Neon PostgreSQL database
3. The PythonAnywhere agent will immediately have access to new articles

## 📝 What's Removed from Full Version

To keep the deployment lightweight (~200-300 MB):
- ❌ Web scrapers (snippets_scraper.py, full_article_scraper.py)
- ❌ Article parsers (merge_articles.py, update_embeddings.py)
- ❌ Semantic search tool (requires sentence-transformers ~12GB)
- ❌ CLI scraping commands

**What's kept:**
- ✅ AI agent with date/time search
- ✅ Article details retrieval
- ✅ Streamlit web UI
- ✅ FastAPI backend (optional)
- ✅ PostgreSQL integration

## 🐛 Troubleshooting

### Import Errors
Make sure virtual environment path is correctly set in WSGI config.

### Database Connection Issues
- Verify `DATABASE_URL` in `.env` file
- Check Neon PostgreSQL connection string is correct
- Ensure Neon database is accessible from PythonAnywhere (check firewall rules)

### API Key Errors
- Confirm `GEMINI_API_KEY` is set in `.env`
- Verify API key is valid at [Google AI Studio](https://makersuite.google.com/)

## 📦 Size Comparison

- **Full KD-PROJECT**: ~20 GB (with ML models)
- **PythonAnywhere Version**: ~200-300 MB (with Streamlit UI)
- **Reduction**: 98.5% smaller!

## 🌐 Deployment Recommendations

**For Streamlit UI** → Use **Streamlit Cloud** (free, optimized, easy)
**For API only** → Use **PythonAnywhere** (free tier works great)

## 🔗 Related Repositories

- [Full KD-PROJECT](https://github.com/EmLou1/kd-project) - Complete version with scrapers and semantic search

## 📄 License

This project is for ethical web scraping and educational purposes.

## 🤝 Support

For issues or questions, please open an issue on GitHub.
