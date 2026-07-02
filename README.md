# TalentLens: AI-Powered recruiting Intelligence Platform

TalentLens is a production-grade, enterprise SaaS platform built for modern recruitment teams. Moving beyond classic keyword matching, it ranks candidates using semantic AI, structured multi-agent verification, and explainable decision trees. Perfect for organizations scaling their engineering, design, and operations teams.

## 🚀 Key Features

- **Semantic Candidate Ranking**: Understand candidate profiles contextually.
- **Explainable AI**: Visual analytics showing why candidates matched and where skills overlap.
- **Multi-Agent Evaluation**: Agents cross-referencing experience, skills, and background checks.
- **Recruiter Dashboard**: Interactive visual workspace for tracking, comparing, and shortlisting.
- **Talent Analytics**: Visual charts on team fits, salary indices, candidate metrics.
- **Candidate Comparison**: Detailed side-by-side matrices comparing candidates against core metrics.
- **Export Capabilities**: Generate PDF briefs, CSV shortlists, and JSON exports.

---

## 🛠️ Architecture and Stack

TalentLens is structured as a monorepo for seamless fullstack development.

```
talentlens/
├── backend/            # FastAPI framework + AI integration layer
├── frontend/           # React SPA + TypeScript + Vite + Tailwind + ShadCN UI
├── docker/             # Docker configuration
├── scripts/            # Setup and dev automation scripts
├── docs/               # Platform architecture plans
└── Makefile            # Command automation console
```

- **Backend**: FastAPI (Python 3.11), SQLAlchemy, PostgreSQL/SQLite, Alembic, ChromaDB, Huggingface/OpenAI/Gemini.
- **Frontend**: React (Vite), TypeScript, Tailwind CSS, ShadCN UI, Chart.js/Recharts.
- **Deployment**: Docker, docker-compose, GitHub Actions.

---

## ⚡ Quick Start

### Prerequisites

- Node.js (v18+)
- Python (3.10+)
- Docker and Docker Compose (Optional)

### Installation & Run

1. **Clone the repository** and run automated setup:
   ```bash
   make setup
   ```

2. **Start Dev Workspace** (FastAPI and React Vite simultaneously):
   ```bash
   make dev
   ```

3. Open your browser:
   - Backend API Docs: `http://localhost:8000/docs`
   - Frontend Client: `http://localhost:5173`

---

## 🐋 Docker Orchestration

Alternatively, spin up the entire application inside Docker containers (including a PostgreSQL database):

```bash
make docker-up
```

Shutdown with:
```bash
make docker-down
```
