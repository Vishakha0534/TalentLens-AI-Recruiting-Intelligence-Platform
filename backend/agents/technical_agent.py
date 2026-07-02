"""Technical Agent: evaluates technical skill matching and alignment."""
from __future__ import annotations
import logging
from typing import Any, Dict
from backend.app.schemas.ingestion import Candidate
from backend.agents.role_decomposition import RoleDecompositionAgent

logger = logging.getLogger(__name__)

class TechnicalAgent:
    """Agent evaluating candidate's technical skills alignment."""

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp

    def evaluate(self, candidate: Candidate) -> Dict[str, Any]:
        """Evaluate tech skills of candidate against JD requirements.

        Returns details containing score, matched/missing required/preferred skills.
        """
        candidate_skills = {s.lower() for s in candidate.skills}
        req_skills_set = {s.lower() for s in self.role_decomp.required_skills}
        pref_skills_set = {s.lower() for s in self.role_decomp.preferred_skills}

        matched_req = []
        missing_req = []
        for s in self.role_decomp.required_skills:
            if s.lower() in candidate_skills:
                matched_req.append(s)
            else:
                missing_req.append(s)

        matched_pref = []
        for s in self.role_decomp.preferred_skills:
            if s.lower() in candidate_skills:
                matched_pref.append(s)

        # Compute match scores
        req_score = 1.0
        if req_skills_set:
            req_score = len(matched_req) / len(req_skills_set)

        pref_score = 1.0
        if pref_skills_set:
            pref_score = len(matched_pref) / len(pref_skills_set)

        # Combined weight: 70% required, 30% preferred.
        # If no preferred skills are listed in the JD, required skills represent 100%.
        if pref_skills_set:
            score = 0.7 * req_score + 0.3 * pref_score
        else:
            score = req_score

        # Cap score to 0.0 - 1.0
        score = max(0.0, min(1.0, score))

        # Check for adjacent tools or partial matches
        # If candidate has OpenAI / HuggingFace but JD wants LLM Fine-tuning or general NLP,
        # we can award a small bonus if missing required skills are partially covered by adjacent skills.
        bonus = 0.0
        adjacencies = {
            "pytorch": ["tensorflow", "keras", "deep learning"],
            "tensorflow": ["pytorch", "keras", "deep learning"],
            "fastapi": ["django", "flask", "apis"],
            "django": ["fastapi", "flask", "apis"],
            "chromadb": ["pinecone", "milvus", "qdrant", "vector databases"],
            "pinecone": ["chromadb", "milvus", "qdrant", "vector databases"],
            "vector databases": ["chromadb", "pinecone", "milvus", "qdrant"],
            "langchain": ["llamaindex", "crewai", "multi-agent systems"],
            "transformers": ["huggingface", "llm fine-tuning", "bert", "gpt"],
            "llm fine-tuning": ["transformers", "huggingface", "nlp"],
            "nlp": ["transformers", "huggingface", "llm fine-tuning"]
        }

        for missing in missing_req:
            m_lower = missing.lower()
            if m_lower in adjacencies:
                related = adjacencies[m_lower]
                for r in related:
                    if r in candidate_skills:
                        bonus += 0.05
                        break
        
        score = min(1.0, score + bonus)

        return {
            "score": round(score, 4),
            "matched_required": matched_req,
            "missing_required": missing_req,
            "matched_preferred": matched_pref,
            "candidate_skills_count": len(candidate_skills),
        }
