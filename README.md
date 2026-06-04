# Element EXAP Assessment & Market Intelligence Platform

An end-to-end AI-powered platform for **EXAP fire door compliance assessment** and **real-time market forecasting**, built on Databricks.

## Screenshots

### EXAP Assessment Chat
![Assessment Chat](docs/screenshots/assessment-chat.png)

### Market Intelligence — Knowledge Graph & Live News Feed
![Intelligence Dashboard](docs/screenshots/intelligence-dashboard.png)

### End-to-End Market Forecast
![Forecast Dashboard](docs/screenshots/forecast-dashboard.png)

## What It Does

| Capability | Description |
|---|---|
| **EXAP Assessment Chatbot** | LLM-driven decision tree that evaluates whether a proposed fire door modification is compliant under BS EN 15269 / EN 1634 rules |
| **Market Intelligence** | Real-time news scraping (Nimble + Tavily APIs) across aerospace, automotive, semiconductor, oil & gas, wind, and medical sectors |
| **Business Forecasting** | Client priority scoring, stock growth signals, and demand projections connected to live news events |
| **Knowledge Graph** | Interactive network visualization showing connections between companies, markets, regulations, and Element's testing services |
| **Document Pipeline** | Upload PDFs/emails → LLM extraction → gap detection → follow-up email drafting → iterative refinement |

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React + Tailwind)               │
│  ┌──────────┐ ┌──────────────┐ ┌──────────┐ ┌────────────────┐ │
│  │Assessment│ │ Intelligence │ │ Forecast │ │   Pipeline     │ │
│  │  Chat    │ │  Dashboard   │ │  & Graph │ │  (Doc Extract) │ │
│  └──────────┘ └──────────────┘ └──────────┘ └────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
                     FastAPI + LangGraph
                              │
┌─────────────────────────────────────────────────────────────────┐
│                     Backend Services                             │
│  ┌───────────────┐ ┌────────────────┐ ┌──────────────────────┐ │
│  │ LangGraph     │ │ Market Intel   │ │ Document Extraction  │ │
│  │ Orchestrator  │ │ Service        │ │ Pipeline             │ │
│  │ (Router →     │ │ (Nimble/Tavily │ │ (Parse → Extract →   │ │
│  │  Tree/QA/     │ │  + LLM)        │ │  Gaps → Email)       │ │
│  │  Extract)     │ │                │ │                      │ │
│  └───────────────┘ └────────────────┘ └──────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────┐
│                    Databricks Platform                           │
│  ┌──────────────┐ ┌──────────────┐ ┌─────────────────────────┐ │
│  │ Foundation   │ │ Unity Catalog│ │ SQL Warehouse           │ │
│  │ Model API   │ │ (Rules,State,│ │ (Query execution)       │ │
│  │ (Llama 3.3  │ │  Sessions,   │ │                         │ │
│  │  70B)       │ │  Pipeline)   │ │                         │ │
│  └──────────────┘ └──────────────┘ └─────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Quick Start (Deploy to Databricks)

### Prerequisites

- A Databricks workspace with:
  - **Serverless SQL Warehouse** (or any SQL warehouse)
  - **Foundation Model API** access (Llama 3.3 70B Instruct)
  - **Unity Catalog** enabled
- Databricks CLI installed and authenticated
- (Optional) Nimble API key and Tavily API key for live market intelligence

### 1. Clone the Repository

```bash
git clone https://github.com/VGokulPillai/end-to-end-market-forecast-and-exap-chatbot.git
cd end-to-end-market-forecast-and-exap-chatbot
```

### 2. Configure Environment

Edit `app/config.py` or set environment variables:

```bash
export DATABRICKS_HOST="https://your-workspace.cloud.databricks.com"
export DATABRICKS_WAREHOUSE_ID="your-warehouse-id"
export WARWICK_CATALOG="your_catalog"
export WARWICK_SCHEMA="your_schema"
export WARWICK_MODEL_ENDPOINT="databricks-meta-llama-3-3-70b-instruct"
```

For market intelligence (optional):
```bash
export TAVILY_API_KEY="tvly-..."
export NIMBLE_API_KEY="..."
```

### 3. Deploy as Databricks App

```bash
# Install Databricks CLI if not already installed
pip install databricks-cli

# Deploy the app
databricks apps deploy element-exap-forecast --source-code-path ./app
```

Or using Databricks Asset Bundles:
```bash
databricks bundle deploy -t dev
databricks bundle run -t dev
```

### 4. Run Locally (Development)

```bash
cd app
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Open `http://localhost:8000` in your browser.

## Project Structure

```
app/
├── main.py                          # FastAPI entry point
├── config.py                        # Configuration & environment vars
├── requirements.txt                 # Python dependencies
├── app.yaml                         # Databricks App manifest
│
├── agent/                           # LangGraph orchestration
│   ├── graph.py                     # StateGraph definition & routing
│   ├── nodes.py                     # All agent nodes (router, QA, tree, extraction...)
│   └── state.py                     # Assessment state schema
│
├── routes/                          # API endpoints
│   ├── chat.py                      # Chat conversation endpoints
│   ├── pipeline.py                  # Document extraction pipeline
│   ├── market.py                    # Market intelligence & forecast
│   ├── assessment.py                # EXAP assessment
│   ├── decision_tree.py             # Decision tree engine
│   ├── evidence.py                  # Evidence search
│   ├── report.py                    # PDF report generation
│   └── health.py                    # Health check
│
├── services/                        # Business logic
│   ├── llm_service.py               # Databricks Foundation Model API wrapper
│   ├── market_intelligence_service.py  # News scraping & analysis
│   ├── nimble_search.py             # Nimble API integration
│   ├── tavily_search.py             # Tavily API integration
│   ├── decision_tree_service.py     # UC-backed decision tree engine
│   ├── file_parser_service.py       # PDF/DOCX/XLSX/image parsing
│   ├── extraction_agent_service.py  # LLM-powered field extraction
│   ├── gap_detection_service.py     # Missing info identification
│   ├── email_draft_service.py       # Follow-up email generation
│   ├── pipeline_state_service.py    # Extraction pipeline state
│   ├── rule_engine.py               # EXAP rule evaluation
│   ├── report_service.py            # PDF report generation
│   └── ...
│
├── models/                          # Pydantic schemas
│   └── schemas.py
│
├── repositories/                    # Data access layer
│   └── uc_repository.py             # Unity Catalog SQL execution
│
└── frontend/
    └── dist/
        ├── index.html               # Single-page app entry
        └── assets/
            └── index.js             # React frontend (CDN-based)
```

## Features in Detail

### EXAP Assessment Chat
- Conversational decision tree guided by UC-stored rules
- LLM-validated inputs with structured value entry
- Supports FD30/FD60/FD90 door configurations
- Generates formal PDF assessment reports
- Covers height, width, thickness, glazing, hardware, and seal modifications

### Market Intelligence Dashboard
- Real-time news from Nimble and Tavily APIs
- LLM-enriched analysis connecting news to Element's business
- Covers: aerospace, automotive, semiconductor, oil & gas, wind energy, medical devices
- Geopolitics, M&A, VIP visits, regulatory changes
- Interactive SVG knowledge graph

### Business Forecast
- Client priority scoring based on sector growth
- Stock/growth signal tracking
- News-connected demand projections
- Sector heatmap visualization

### Document Extraction Pipeline
- Upload PDFs, Word docs, Excel, images, or paste email text
- LLM extracts structured EXAP fields with confidence scores
- Gap detection with priority assignment
- Automated follow-up email drafting
- Iterative refinement when customer replies

## API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/api/chat/message` | POST | Send message to LangGraph agent |
| `/api/chat/upload` | POST | Upload file for extraction in chat |
| `/api/pipeline/create` | POST | Create extraction case |
| `/api/pipeline/upload` | POST | Upload document to case |
| `/api/pipeline/extract/{id}` | POST | Run extraction agents |
| `/api/pipeline/draft-email/{id}` | POST | Draft follow-up email |
| `/api/pipeline/ingest-reply/{id}` | POST | Process customer reply |
| `/api/market/intel/scan` | POST | Trigger market intelligence scan |
| `/api/market/intel/events` | GET | Get cached intel events |
| `/api/market/knowledge-graph` | GET | Get knowledge graph data |
| `/api/decision-tree/start` | POST | Start decision tree session |
| `/api/report/generate` | POST | Generate PDF report |

## Tech Stack

- **Backend**: Python, FastAPI, LangGraph, LangChain
- **LLM**: Databricks Foundation Model API (Llama 3.3 70B Instruct)
- **Data**: Unity Catalog, Delta Tables, SQL Warehouse
- **Search**: Nimble API, Tavily API
- **Frontend**: React (CDN), Tailwind CSS, Chart.js
- **Deployment**: Databricks Apps

## License

Internal use only — Element Materials Technology / Databricks Field Engineering.
