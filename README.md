# 📊 AnalytIQ

> Autonomous Data Analysis & Strategy Platform powered by 9-Agent AI Pipeline

An AI-powered platform that autonomously analyzes any data (CSV, Excel, PDF, Word, PowerPoint), generates business insights, builds actionable strategies, and creates professional reports — all using a team of 9 specialized AI agents.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-red?style=for-the-badge&logo=streamlit)
![CrewAI](https://img.shields.io/badge/CrewAI-9_Agents-purple?style=for-the-badge)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-green?style=for-the-badge)

---

## ✨ Features (19 Pages, 26+ Features)

### Tier 1 — Core
- **📤 Upload** — CSV, Excel, PDF, Word, PowerPoint ingestion
- **🔬 Analysis** — 9-agent autonomous pipeline
- **📜 History** — Analysis session logs
- **📊 Dashboard** — Auto-generated data overview

### Tier 2 — Professional
- **🗃️ SQL** — Natural language → SQL queries
- **📊 Dashboard** — Interactive charts & KPIs

### Tier 3 — Advanced
- **💬 Chat** — RAG-powered Q&A with your data

### Tier 4 — Enterprise
- **🔮 Predict** — Regression & time-series forecasting
- **📖 Story** — AI data storytelling
- **📥 Reports** — PDF/PPTX export + Email delivery

### Tier 5 — Analytics Suite
- **🗄️ Database** — PostgreSQL, MySQL, SQLite connector
- **💬 Sentiment** — AI text sentiment analysis
- **📈 Time Series** — Trend/Seasonal/Residual decomposition
- **🧪 A/B Test** — T-test, Mann-Whitney U, Cohen's d
- **🌐 Web Search** — Tavily API + AI research
- **🗂️ Catalog** — Dataset management & tagging

### Tier 6 — Wow Factor
- **🤖 Agent Builder** — Create custom AI agents
- **📊 Chart Builder** — Interactive chart creator (8 types)
- **🔄 Scheduled** — Automated report delivery (Email/Discord/Slack)
- **⚙️ Settings** — Multi-language (EN/ID), model config, reset

---

## 🤖 9 AI Agents

| # | Agent | Role |
|---|-------|------|
| 1 | 🔍 Data Quality Auditor | Data completeness & integrity check |
| 2 | 📊 Data Analyst | Statistical analysis & patterns |
| 3 | 🎯 Anomaly Hunter | Outlier & anomaly detection |
| 4 | 💡 Insight Generator | Business implications |
| 5 | 🔮 Predictive Analyst | Trends & forecasting |
| 6 | 📋 Strategy Architect | KPIs & action plans |
| 7 | 🌐 Competitive Researcher | Market context |
| 8 | 📊 Visualization Advisor | Chart recommendations |
| 9 | 📝 Report Writer | Executive summary |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.ai/) installed

### Installation

```bash
cd universal-analytics-ai

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt

copy .env.example .env
```

### Setup Ollama

```bash
ollama pull qwen2:7b-instruct-q4_K_M
ollama serve
```

### Run

```bash
streamlit run app.py
```

---

## 🛠️ Tech Stack

| Category | Technologies |
|----------|-------------|
| **Frontend** | Streamlit, Custom CSS (Glassmorphism) |
| **AI/LLM** | Ollama (Qwen, Llama) |
| **Agents** | CrewAI, LangChain |
| **Data** | Pandas, NumPy, scikit-learn |
| **Statistics** | statsmodels, scipy |
| **Database** | SQLAlchemy, SQLite, PostgreSQL, MySQL |
| **Parsing** | pdfplumber, python-docx, python-pptx |
| **Viz** | Matplotlib, Seaborn |
| **RAG** | FAISS, Sentence Transformers |
| **Reports** | ReportLab (PDF), python-pptx |

---

## 📁 Project Structure

```
universal-analytics-ai/
├── app.py                      # Main app (19 pages)
├── config.py                   # Configuration
├── requirements.txt
├── agents/
│   ├── llm_config.py           # Ollama LLM setup
│   ├── agent_definitions.py    # 9 CrewAI agents
│   └── crew_pipeline.py        # 9-agent pipeline
├── chat/
│   └── chat_engine.py          # RAG chat engine
├── modules/
│   ├── file_parser.py          # Multi-format parsing
│   ├── data_manager.py         # SQLite management
│   ├── data_profiler.py        # Auto data profiling
│   ├── email_sender.py         # Email delivery
│   └── webhook_notifier.py     # Discord/Slack webhooks
├── reports/
│   ├── pdf_report.py           # PDF generation
│   └── pptx_report.py          # PowerPoint generation
└── ui/
    ├── styles.py               # Dark glassmorphism theme
    ├── page_upload.py           # Data upload
    ├── page_analysis.py         # 9-agent analysis
    ├── page_dashboard.py        # Auto dashboard
    ├── page_predict.py          # Predictive analytics
    ├── page_timeseries.py       # Time series decomposition
    ├── page_abtest.py           # A/B test analyzer
    ├── page_sentiment.py        # Sentiment analysis
    ├── page_story.py            # Data storytelling
    ├── page_chat.py             # AI chat
    ├── page_sql.py              # NL → SQL
    ├── page_database.py         # Database connector
    ├── page_websearch.py        # Web search
    ├── page_agent_builder.py    # Custom agent builder
    ├── page_chart_builder.py    # Interactive charts
    ├── page_reports.py          # Report exports
    ├── page_scheduled.py        # Scheduled delivery
    ├── page_catalog.py          # Data catalog
    ├── page_history.py          # Session history
    └── page_settings.py         # Settings & language
```

---

## 📝 License

MIT License — Free to use and modify.

---

<p align="center">
  Built with ❤️ using CrewAI + Ollama + Streamlit
</p>
