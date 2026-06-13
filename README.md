# 🚀 StartupForge AI

**Multi-Agent Startup Strategy Generator — Powered by CrewAI**

StartupForge AI uses 4 specialized AI agents working together to generate comprehensive startup strategies: market research, business plans, and investor pitch decks — all from a single startup idea.

## 🤖 AI Agent Team

| Agent | Role | Expertise |
|-------|------|-----------|
| 👔 **CEO** | Chief Executive Officer & Strategist | Strategy synthesis, delegation, decision-making |
| 💰 **Finance** | Financial Analyst & Revenue Modeler | Financial projections, unit economics, funding |
| 📣 **Marketing** | Growth Marketing Strategist | GTM strategy, campaigns, customer personas |
| 💻 **Developer** | Technical Architect & CTO | Tech stack, architecture, MVP roadmap |

## ✨ Custom Features (Beyond CrewAI)

| Feature | What it Does |
|---------|-------------|
| 💰 **Cost Tracker** | Per-agent, per-task token usage and dollar cost breakdown |
| 📊 **Performance Analytics** | Execution time, quality scores, bottleneck detection |
| 🔄 **Execution History** | Persistent run storage — browse and compare past runs |
| 📁 **Report Export** | One-click PDF & Markdown report generation |
| 🛡️ **Output Guardrails** | Automated quality validation (length, sections, placeholders, numeric density) |

## 📁 Project Structure

```
startupforge-ai/
├── agents/                  # AI Agent definitions
│   ├── ceo_agent.py
│   ├── finance_agent.py
│   ├── marketing_agent.py
│   └── developer_agent.py
├── tasks/                   # Task definitions
│   ├── market_research.py
│   ├── business_plan.py
│   └── pitch_deck.py
├── features/                # Custom features beyond CrewAI
│   ├── cost_tracker.py
│   ├── performance_analytics.py
│   ├── execution_history.py
│   ├── export_report.py
│   └── guardrails.py
├── api/                     # FastAPI backend
│   └── app.py
├── ui/                      # Streamlit dashboard
│   └── streamlit_app.py
├── data/                    # Persisted data
│   ├── history/             # Past run records (JSON)
│   └── exports/             # Generated reports (MD, PDF)
├── crew.py                  # Crew orchestration
├── main.py                  # CLI entry point
├── requirements.txt
├── .env                     # API keys (not committed)
└── README.md
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-key-here
```

### 3. Run from CLI

```bash
python main.py "AI-powered healthcare diagnostics for rural clinics"
```

### 4. Run the Streamlit Dashboard

```bash
cd startupforge-ai
streamlit run ui/streamlit_app.py
```

### 5. Run the FastAPI Backend

```bash
cd startupforge-ai
uvicorn api.app:app --reload --port 8000
```

Then visit `http://localhost:8000/docs` for the interactive API docs.

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/run` | Start a new crew execution |
| `GET` | `/api/status/{run_id}` | Check execution status |
| `GET` | `/api/history` | List past runs |
| `GET` | `/api/history/{run_id}` | Get full run details |
| `GET` | `/api/export/markdown/{run_id}` | Download Markdown report |
| `GET` | `/api/export/pdf/{run_id}` | Download PDF report |
| `GET` | `/api/analytics/{run_id}` | Get cost & performance data |

## 🛠 Tech Stack

| Component | Technology |
|-----------|------------|
| AI Framework | CrewAI v1.14.7 |
| LLM Provider | OpenAI (configurable) |
| Backend | FastAPI + Uvicorn |
| Dashboard | Streamlit |
| PDF Export | fpdf2 |
| Validation | Pydantic v2 |
| Data Storage | JSON (file-based) |

---
*Built with ❤️ using CrewAI*
