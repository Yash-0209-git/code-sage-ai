# 🧙‍♂️ code-sage-ai

> **Whole-Project AI Analyzer, Codebase Debugger & Domain Feature Strategist Engine**

`code-sage-ai` is an advanced AI-powered developer tool designed to analyze entire project codebases. By uploading a `.zip` archive of a software project, developers receive instant **architectural explanations**, **framework/domain classification**, **deep bug & security audits**, **domain-specific feature roadmaps**, and **interactive codebase RAG Q&A** powered by **Groq's Llama 3.3 70B** model.

---

## 🌟 Key Features

* **📦 ZIP Project Ingestion & Unpacking**: Drag-and-drop `.zip` files containing complete project directories for instant extraction and analysis.
* **🤖 Groq LLM Engine (`llama-3.3-70b-versatile`)**: Ultra-fast AI inference powering codebase explanations, architectural assessments, and debugging guidance.
* **⚡ Hybrid RAG Q&A Debugger**: Combines Cosine Similarity Vector Search + BM25/TF-IDF Keyword Relevance over 100% of uploaded code chunks to answer technical questions with exact source code references.
* **🏗️ Multi-Language AST Code Parser**: AST Symbol indexing and dependency graph generation supporting **Python**, **JavaScript**, **TypeScript**, **Java**, **C++**, and **C#**.
* **🛡️ Static Security & Vulnerability Scanners**: Automated rule scanners detecting hardcoded secrets (AWS keys, JWT secrets, RSA keys), SQL injections, unsafe `eval()` execution, and code quality flaws.
* **🚀 Domain-Specific Feature Roadmap**: Automatically classifies project domains (*Personal Portfolio*, *REST API Backend*, *E-Commerce*, *Web Application*) and generates 5–7 actionable, domain-tailored feature recommendations.
* **👥 6-Agent AI Review Workspace**: Parallel multi-agent review system featuring **Planner**, **Architect**, **Security Auditor**, **Code Reviewer**, **Documentation Specialist**, and **Review Coordinator** agents.
* **🎨 Glassmorphism Web Interface**: Dark mode responsive single-page web dashboard built with vanilla CSS design tokens (`frontend/index.html`).

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    User([Developer / User]) -->|Uploads Project ZIP| WebUI[Frontend Dashboard\nfrontend/index.html]
    WebUI -->|POST /api/v1/projects/upload-zip| FastAPI[FastAPI Backend\nbackend/app/main.py]
    
    subgraph Storage & Parsing Layer
        FastAPI --> ZipService[Zip Storage Service]
        ZipService --> ExtractedRepo[(Extracted Codebase)]
        ExtractedRepo --> ASTParser[Multi-Language AST Parsers\nPython / JS / Java / C++ / C#]
        ExtractedRepo --> StaticScanner[Static Analysis Scanners\nSecret / Vulnerability / Quality]
    end

    subgraph AI & Knowledge Layer
        ExtractedRepo --> Chunker[Code Chunker & Embeddings]
        Chunker --> VectorStore[Hybrid Vector Store\nVector + Keyword RAG]
        FastAPI --> AnalyzerAgent[Project Analyzer Agent]
        FastAPI --> MultiAgentEngine[6-Agent AI Orchestrator]
    end

    subgraph LLM Provider
        AnalyzerAgent --> Groq[Groq API\nLlama 3.3 70B Versatile]
        MultiAgentEngine --> Groq
        VectorStore --> Groq
    end

    Groq -->|Detailed Structured Report & Q&A Response| WebUI
```

---

## 📁 Repository Structure

```
code-sage-ai/
├── backend/
│   ├── app/
│   │   ├── ai_agents/              # AI Agents (Planner, Architect, Security, Project Analyzer)
│   │   ├── api/                    # FastAPI REST Routers (auth, projects, reviews, chat, reports)
│   │   ├── application/            # Application Use Cases & Schemas
│   │   ├── domain/                 # Domain Entities & Interfaces
│   │   ├── infrastructure/         # AST Parsers, Indexer, Storage, Vector Store, LLM Client
│   │   ├── review_engine/          # Parallel Multi-Agent Orchestrator
│   │   ├── shared/                 # Config, Security, JWT, Logging, Exceptions
│   │   └── tests/                  # Pytest Unit & Integration Test Suite
│   ├── app.db                      # SQLite Database
│   └── requirements.txt            # Backend Python Dependencies
├── frontend/
│   ├── index.html                  # Single-Page Web Dashboard UI
│   ├── services/
│   │   └── api.js                  # Frontend HTTP API Client
│   └── styles/
│       └── globals.css             # Glassmorphism Design Tokens & CSS Variables
├── docs/                           # Architecture Docs & API Specifications
├── .env.example                    # Environment Variable Template
├── .gitignore                      # Git Ignore Configuration
├── pyproject.toml                  # Pytest Configuration
└── README.md                       # Project Documentation
```

---

## 🚀 Getting Started

### Prerequisites

- **Python**: `3.10` or higher
- **Groq API Key**: Obtain a free API key from [Groq Console](https://console.groq.com/)

### 1. Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/Yash-0209-git/code-sage-ai.git
cd code-sage-ai

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Add your **Groq API Key**:

```env
APP_NAME=code-sage-ai
ENV=development
DEBUG=True

# Security
SECRET_KEY=your_secret_jwt_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# LLM Configuration
GROQ_API_KEY=gsk_your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile

# Database
DATABASE_URL=sqlite+aiosqlite:///./backend/app.db
```

### 3. Run the Application

Start the FastAPI backend server:

```bash
python -m uvicorn backend.app.main:app --reload --port 8000
```

- **Interactive API Documentation (Swagger)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Check Endpoint**: [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)

### 4. Launch the Web Frontend Dashboard

Open `frontend/index.html` directly in your web browser, or serve it statically:

```bash
# Optional: Serve frontend statically
python -m http.server 3000 --directory frontend
```

Navigate to `http://localhost:3000` to access the interface.

---

## 🧪 Running Automated Tests

Run the complete test suite with Pytest:

```bash
python -m pytest backend/app/tests
```

**Test Coverage Summary**:
```
backend/app/tests/api/test_ai_reviews.py .                               [  4%]
backend/app/tests/api/test_auth.py .                                     [  9%]
backend/app/tests/api/test_features_api.py .                             [ 13%]
backend/app/tests/api/test_health.py ..                                  [ 22%]
backend/app/tests/api/test_projects.py .                                 [ 27%]
backend/app/tests/api/test_scans.py ..                                   [ 36%]
backend/app/tests/api/test_zip_analysis.py .                             [ 40%]
backend/app/tests/unit/test_ai_agents.py ..                              [ 50%]
backend/app/tests/unit/test_features.py .                                [ 54%]
backend/app/tests/unit/test_indexer.py ..                                [ 63%]
backend/app/tests/unit/test_parser.py ...                                [ 77%]
backend/app/tests/unit/test_security.py ..                               [ 86%]
backend/app/tests/unit/test_static_analysis.py ...                       [100%]

====================== 22 passed in 4.00s =======================
```

---

## 📡 API Reference Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/auth/register` | Register a new user account |
| `POST` | `/api/v1/auth/login` | Authenticate and obtain JWT access token |
| `POST` | `/api/v1/projects/upload-zip` | Upload project `.zip` file for whole-codebase AI analysis |
| `POST` | `/api/v1/projects/{id}/debug` | Ask RAG Q&A debugging questions about an uploaded project |
| `POST` | `/api/v1/reviews/scan-snippet` | Run real-time static security scan on a single code snippet |
| `POST` | `/api/v1/reviews/ai-review` | Execute 6-Agent parallel AI review on code |
| `POST` | `/api/v1/chat/query` | Perform RAG vector search Q&A across indexed codebase |
| `POST` | `/api/v1/reports/export` | Export structured PDF/Markdown audit reports |
| `GET`  | `/api/v1/analytics/projects/{id}` | Get project health score, tech debt rating, & language breakdown |
| `GET`  | `/api/v1/health` | Service health status check |

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
