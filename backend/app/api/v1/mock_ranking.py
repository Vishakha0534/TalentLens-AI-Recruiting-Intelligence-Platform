from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict
import random

router = APIRouter()

# --- MOCK DATA GENERATION ---

def generate_mock_candidates(count=20, query: str = None, min_score: int = None):
    candidates = []
    base_names = [
        "Alex Chen", "Samantha Davis", "Jordan Lee", "Casey Smith", "Taylor Swift", 
        "Morgan Freeman", "Jamie Lannister", "Chris Martin", "Riley Reid", "Avery Jenkins"
    ]
    strengths = ["Deep Python expertise", "Scalable System Design", "Agile Leadership", "React & Frontend Polish", "Cloud Infrastructure (AWS)", "Data Pipeline Engineering", "Cross-functional communication"]
    gaps = ["Lacks specific industry context", "Limited senior management experience", "No Kubernetes exposure", "Requires remote flexibility", "Junior in Go"]

    for i in range(count):
        score = random.uniform(0.60, 0.99)
        name = base_names[i % len(base_names)] + f" ({i})"
        candidate_id = f"can_{(100+i)}"
        
        # apply filters
        if min_score and (score * 100) < min_score:
            continue
        if query and query.lower() not in name.lower() and query.lower() not in candidate_id.lower():
            continue

        candidates.append({
            "candidate_id": candidate_id,
            "name": name,
            "rank": 0, # will be assigned after sorting
            "score": score,
            "is_honeypot": random.random() > 0.9,
            "top_strength": random.choice(strengths),
            "top_gap": random.choice(gaps)
        })

    candidates.sort(key=lambda x: x["score"], reverse=True)
    for idx, c in enumerate(candidates):
        c["rank"] = idx + 1
        
    return candidates

# Cache the mock globally so it's consistent across requests
GLOBAL_CANDIDATES = generate_mock_candidates(50)

# --- ROUTES ---

class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/auth/login")
def login(req: LoginRequest):
    if req.username and req.password:
        return {"access_token": "mock_jwt_token_12345", "token_type": "bearer", "user": {"name": req.username, "role": "recruiter"}}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@router.get("/rankings/{ranking_id}/top")
def get_top_candidates(
    ranking_id: int, 
    q: Optional[str] = None, 
    min_score: Optional[int] = None
):
    filtered = []
    for c in GLOBAL_CANDIDATES:
        if min_score and (c["score"] * 100) < min_score:
            continue
        if q and q.lower() not in c["name"].lower() and q.lower() not in c["candidate_id"].lower() and q.lower() not in c["top_strength"].lower():
            continue
        filtered.append(c)

    return {
        "pipeline_stats": {
            "total_candidates": len(GLOBAL_CANDIDATES)
        },
        "top_candidates": filtered[:10]
    }

@router.get("/rankings/{ranking_id}/candidates/{cand_id}/report")
def get_candidate_report(ranking_id: int, cand_id: str):
    cand = next((c for c in GLOBAL_CANDIDATES if c["candidate_id"] == cand_id), None)
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found")

    return {
        "candidate_id": cand["name"],
        "rank": cand["rank"],
        "total_candidates": len(GLOBAL_CANDIDATES),
        "overall_score": cand["score"],
        "is_honeypot": cand["is_honeypot"],
        "explainability": {
            "recommendation_rationale": "Strong foundational engineering skills matching 90% of JD core requirements, though lacking some specific domain expertise.",
            "strengths": [cand["top_strength"], "Quick learner based on GitHub activity", "Positive behavioral signals in cover letter"],
            "gaps": [cand["top_gap"], "Expected compensation may be near top of band"]
        },
        "technical_assessment": {
            "matched_required": ["Python", "Docker", "SQL", "System Design"],
            "missing_required": ["Kubernetes", "GraphQL"]
        },
        "experience_assessment": {
            "years_of_experience": random.randint(3, 12)
        },
        "availability_assessment": {
            "notice_period_days": random.choice([15, 30, 60, 0])
        },
        "scoring_summary": {
            "dimension_scores": {
                "technical_fit": random.uniform(0.7, 0.99),
                "experience": random.uniform(0.6, 0.99),
                "career_growth": random.uniform(0.5, 0.9),
                "achievements": random.uniform(0.7, 0.95),
                "behavior_signals": random.uniform(0.8, 1.0),
                "risk": random.uniform(0.8, 1.0),
                "location": random.uniform(0.5, 1.0),
                "availability": random.uniform(0.6, 1.0),
                "semantic_similarity": random.uniform(0.7, 0.99),
                "role_context": random.uniform(0.75, 0.99)
            },
             "weights_applied": {
                 "technical_fit": 0.2, "experience": 0.15, "career_growth": 0.05, 
                 "achievements": 0.1, "behavior_signals": 0.1, "risk": 0.1,
                 "location": 0.1, "availability": 0.05, "semantic_similarity": 0.1, "role_context": 0.05
             }
        }
    }

@router.get("/rankings/{ranking_id}/delta/{cand1}/{cand2}")
def get_comparison(ranking_id: int, cand1: str, cand2: str):
    c1 = next((c for c in GLOBAL_CANDIDATES if c["candidate_id"] == cand1), None)
    c2 = next((c for c in GLOBAL_CANDIDATES if c["candidate_id"] == cand2), None)
    
    name1 = c1["name"] if c1 else cand1
    name2 = c2["name"] if c2 else cand2

    dims = ["technical_fit", "experience", "communication", "leadership", "culture_fit"]
    deltas = {}
    
    for d in dims:
        s1 = random.uniform(0.6, 0.99)
        s2 = random.uniform(0.6, 0.99)
        deltas[d] = {
            "a": s1,
            "b": s2,
            "raw_delta": abs(s1 - s2),
            "winner": "A" if s1 > s2 else "B"
        }

    return {
        "candidate_a": name1,
        "candidate_b": name2,
        "deltas": deltas,
        "summary": f"While {name1} excels in deep technical implementation, {name2} demonstrates higher maturity in leadership and cross-functional communication."
    }

@router.get("/rankings/{ranking_id}/summary")
def get_analytics_summary(ranking_id: int):
    return {
        "pipeline_stats": {
            "total_candidates": len(GLOBAL_CANDIDATES),
            "average_score": sum([c["score"] for c in GLOBAL_CANDIDATES]) / len(GLOBAL_CANDIDATES),
            "top_10_percent_count": int(len(GLOBAL_CANDIDATES) * 0.1),
            "honeypots_identified": sum([1 for c in GLOBAL_CANDIDATES if c["is_honeypot"]])
        },
        "top_highlights": [
            "The candidate pool over-indexes on Python/Backend skills.",
            "Average expected tenure derived from resume velocity is 2.4 years.",
            "A spike in applications from remote-first engineers detected."
        ],
        "key_talent_gaps": [
            "Senior architects are underrepresented in this sample.",
            "Only 15% meet the strict 30-day notice period constraint."
        ],
        "location_insights": {
            "San Francisco": 45,
            "New York": 32,
            "London": 15,
            "Remote": 120
        },
        "score_buckets": {
            "90-100": 15,
            "75-90": 45,
            "50-75": 120,
            "<50": 30
        }
    }
