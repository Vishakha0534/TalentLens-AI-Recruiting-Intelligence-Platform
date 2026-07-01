# TalentLens – AI-powered Recruiting Intelligence Platform

> **Think like a Recruiter. Not like an ATS.**

TalentLens is an enterprise-grade AI Recruiting Intelligence Platform that intelligently evaluates and ranks candidates using semantic reasoning, multi-agent AI, explainable intelligence, and behavioral signals instead of traditional keyword matching.

Unlike conventional Applicant Tracking Systems (ATS), TalentLens understands **candidate potential**, **career trajectory**, **technical depth**, **achievement quality**, and **role compatibility** to generate recruiter-grade hiring recommendations.

Built as a complete end-to-end solution for the **India Runs Data & AI Challenge**, the platform demonstrates how AI can assist recruiters by providing transparent, explainable, and context-aware hiring decisions.

---

# 🚀 Problem Statement

Modern Applicant Tracking Systems primarily depend on keyword matching and rigid rule-based filtering.

This creates several challenges:

- Highly qualified candidates are rejected due to missing keywords.
- Career changers are overlooked.
- Candidate potential is ignored.
- Rankings lack explainability.
- Recruiters spend significant time manually screening resumes.
- Traditional ATS cannot understand context or infer transferable skills.

TalentLens addresses these limitations by introducing an AI-powered recruiting intelligence layer capable of reasoning like an experienced hiring committee.

---

# 💡 Solution Overview

TalentLens transforms the hiring workflow into an intelligent decision-making process.

Instead of simply matching resumes with job descriptions, the platform:

- Parses candidate profiles
- Understands job requirements
- Evaluates candidates using specialized AI agents
- Generates recruiter-grade explanations
- Produces transparent candidate rankings
- Supports hiring decisions with explainable insights

---

# ✨ Key Features

## Intelligent Candidate Ranking

- Multi-dimensional ranking
- Context-aware scoring
- Semantic skill matching
- Career trajectory analysis
- Dynamic weighting
- Explainable rankings

---

## Multi-Agent AI Architecture

Specialized AI agents independently evaluate each candidate:

- Technical Competency Agent
- Experience Quality Agent
- Achievement Intelligence Agent
- Career Growth Agent
- Risk Assessment Agent
- Meta Ranking Agent

---

## Explainable AI

Every ranking includes:

- Recruiter Summary
- Strengths
- Weaknesses
- Risk Analysis
- Interview Recommendations
- Confidence Scores
- Ranking Justification

---

## Candidate Intelligence

The platform extracts:

- Technical skills
- Career history
- Education
- Certifications
- Behavioral signals
- Experience quality
- Production achievements
- Growth trajectory
- Leadership indicators

---

## Recruiter Dashboard

Enterprise dashboard includes:

- Candidate Rankings
- Search
- Filters
- Recruiter Brief
- Candidate Comparison
- Analytics
- Risk Indicators
- Hiring Recommendations

---

## Candidate Comparison Engine

Compare two candidates across:

- Technical Skills
- Experience
- Career Growth
- Achievements
- Risk
- Availability
- Hiring Suitability

---

## Evaluation Framework

Supports:

- Precision@K
- Recall@K
- MAP
- MRR
- NDCG
- Spearman Correlation

---

# 🏗 System Architecture

```
                     Job Description
                           │
                           ▼
                  Role Decomposition
                           │
                           ▼
                  Candidate Parsing
                           │
                           ▼
              Candidate Intelligence Layer
                           │
        ┌──────────┬──────────┬──────────┐
        ▼          ▼          ▼          ▼
 Technical     Experience   Growth     Risk
   Agent         Agent      Agent      Agent
        └──────────┬──────────┬──────────┘
                   ▼
            Meta Ranking Engine
                   │
                   ▼
        Explainability & Insights
                   │
                   ▼
           Recruiter Dashboard
```

---

# 📂 Project Structure

```
TalentLens/

backend/
frontend/
database/
agents/
ranking/
evaluation/
api/
services/
models/
repositories/
middleware/
utils/
embeddings/
prompts/
configs/
tests/
scripts/
docs/
docker/
.github/
```

---

# 🛠 Tech Stack

## Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- SQLite
- PostgreSQL

---

## AI & Machine Learning

- Sentence Transformers
- Transformers
- scikit-learn
- XGBoost
- LightGBM
- FAISS
- spaCy
- Pandas
- NumPy

---

## Frontend

- React
- TypeScript
- Tailwind CSS
- ShadCN UI
- React Query
- Axios
- Recharts
- Framer Motion

---

## DevOps

- Docker
- Docker Compose
- GitHub Actions
- Ruff
- Black
- Pytest

---

# 📊 Dataset

This project is built using the official dataset provided for the **India Runs Data & AI Challenge**.

Dataset components include:

- Candidate Profiles
- Job Description
- Behavioral Signals
- Candidate Schema
- Submission Specification

---

# 📈 AI Ranking Pipeline

```
Job Description
      │
      ▼
Role Understanding
      │
      ▼
Candidate Intelligence
      │
      ▼
Multi-Agent Evaluation
      │
      ▼
Ranking Engine
      │
      ▼
Explainability Layer
      │
      ▼
Recruiter Dashboard
```

---

# 📷 Platform Modules

- Dashboard
- Candidate Explorer
- Candidate Ranking
- Recruiter Brief
- Candidate Comparison
- Hiring Analytics
- Evaluation Dashboard
- Submission Generator

---

# 🚀 Getting Started

## Clone Repository

```bash
git clone https://github.com/<username>/TalentLens-AI-Recruiting-Intelligence-Platform.git
```

## Backend

```bash
cd backend

pip install -r requirements.txt

uvicorn main:app --reload
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

---

# 🧪 Testing

```bash
pytest
```

---

# 📦 Build

```bash
docker-compose up --build
```

---

# 🎯 Challenge Objectives

- Intelligent Candidate Ranking
- Explainable AI
- Recruiter Decision Support
- Context-Aware Hiring
- Semantic Resume Understanding
- Production-Ready Architecture

---

# 🔮 Future Enhancements

- ATS Integration
- LinkedIn Integration
- LLM Fine-Tuning
- Skill Knowledge Graph
- Team Hiring Analytics
- AI Interview Copilot
- Workforce Intelligence
- Real-time Collaboration

---

# 🤝 Contributing

Contributions, feature requests, and suggestions are welcome.

Please open an issue before submitting a pull request.

---

# 📄 License

This project is released under the MIT License.

---

# 👩‍💻 Author

**Vishakha Solanki**

B.Tech CSE (AI & ML)

Data Science Intern

Passionate about Artificial Intelligence, Machine Learning, Full Stack Development, and Building Intelligent Systems.

---

⭐ If you found this project interesting, consider giving it a Star.
