"""Meta Agent: high-level orchestrator that aggregates results from specialized agents."""
from __future__ import annotations
import logging
import re
import math
from collections import Counter
from typing import Any, Dict, List, Optional
from backend.app.schemas.ingestion import Candidate
from backend.agents.role_decomposition import RoleDecompositionAgent
from backend.agents.technical_agent import TechnicalAgent
from backend.agents.experience_agent import ExperienceAgent
from backend.agents.achievement_agent import AchievementAgent
from backend.agents.growth_agent import GrowthAgent
from backend.agents.risk_agent import RiskAgent

logger = logging.getLogger(__name__)

# List of English stop words to exclude from semantic similarity vectors
STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "arent", "as", "at",
    "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", "cant", "cannot", "could",
    "couldnt", "did", "didnt", "do", "does", "doesnt", "doing", "dont", "down", "during", "each", "few", "for",
    "from", "further", "had", "hadnt", "has", "hasnt", "have", "havent", "having", "he", "hed", "hell", "hes",
    "her", "here", "heres", "hers", "herself", "him", "himself", "his", "how", "hows", "i", "id", "ill", "im",
    "ive", "if", "in", "into", "is", "isnt", "it", "its", "itself", "lets", "me", "more", "most", "mustnt", "my",
    "myself", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours",
    "ourselves", "out", "over", "own", "same", "shant", "she", "shed", "shell", "shes", "should", "shouldnt",
    "so", "some", "such", "than", "that", "thats", "the", "their", "theirs", "them", "themselves", "then",
    "there", "theres", "these", "they", "theyd", "theyll", "theyre", "theyve", "this", "those", "through",
    "to", "too", "under", "until", "up", "very", "was", "wasnt", "we", "wed", "well", "were", "weve", "werent",
    "what", "whats", "when", "whens", "where", "wheres", "which", "while", "who", "whos", "whom", "why", "whys",
    "with", "wont", "would", "wouldnt", "you", "youd", "youll", "youre", "youve", "your", "yours", "yourself",
    "yourselves"
}

def tokenize_and_clean(text: str) -> List[str]:
    """Tokenize text and remove stop words."""
    if not text:
        return []
    words = re.findall(r"\b[a-zA-Z0-9_\-\+']+\b", text.lower())
    return [w for w in words if w not in STOP_WORDS and len(w) > 1]

def calculate_cosine(tokens1: List[str], tokens2: List[str]) -> float:
    """Calculate basic cosine similarity of term frequency vectors."""
    if not tokens1 or not tokens2:
        return 0.0
    c1 = Counter(tokens1)
    c2 = Counter(tokens2)
    words = set(c1.keys()).union(set(c2.keys()))
    dot = sum(c1.get(w, 0) * c2.get(w, 0) for w in words)
    mag1 = math.sqrt(sum(v**2 for v in c1.values()))
    mag2 = math.sqrt(sum(v**2 for v in c2.values()))
    if mag1 * mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)

class MetaAgent:
    """Orchestrator pulling together all specialized agents to compute final ranking scores."""

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp
        self.tech_agent = TechnicalAgent(role_decomp)
        self.exp_agent = ExperienceAgent(role_decomp)
        self.ach_agent = AchievementAgent(role_decomp)
        self.growth_agent = GrowthAgent(role_decomp)
        self.risk_agent = RiskAgent(role_decomp)

    def build_candidate_narrative(self, candidate: Candidate) -> str:
        """Combine Candidate headline, skills, education, and career history for similarity comparison."""
        parts = []
        if candidate.profile.headline:
            parts.append(candidate.profile.headline)
        if candidate.skills:
            parts.append(" ".join(candidate.skills))
        
        for entry in candidate.career_history:
            if entry.title:
                parts.append(entry.title)
            if entry.description:
                parts.append(entry.description)
            if entry.industry:
                parts.append(entry.industry)

        for edu in candidate.education:
            if edu.degree:
                parts.append(edu.degree)
            if edu.field_of_study:
                parts.append(edu.field_of_study)

        return " ".join(parts)

    def build_jd_text(self) -> str:
        """Combine Job Description title and sections for similarity comparison."""
        parts = []
        if self.role_decomp.title:
            parts.append(self.role_decomp.title)
        
        if self.role_decomp.jd and self.role_decomp.jd.sections:
            for title, content in self.role_decomp.jd.sections.items():
                parts.append(title)
                parts.append(content)
        
        # Add required/preferred skills to weight them in text
        if self.role_decomp.required_skills:
            parts.append(" ".join(self.role_decomp.required_skills))
        if self.role_decomp.preferred_skills:
            parts.append(" ".join(self.role_decomp.preferred_skills))

        return " ".join(parts)

    def evaluate(self, candidate: Candidate) -> Dict[str, Any]:
        """Orchestrate specialized evaluations and compute weighted final scores."""
        # 1. Invoke specialized agents
        tech_res = self.tech_agent.evaluate(candidate)
        exp_res = self.exp_agent.evaluate(candidate)
        ach_res = self.ach_agent.evaluate(candidate)
        growth_res = self.growth_agent.evaluate(candidate)
        risk_res = self.risk_agent.evaluate(candidate)

        # 2. Compute Career Narrative Semantic Similarity (40% weight)
        cand_narrative = self.build_candidate_narrative(candidate)
        jd_text = self.build_jd_text()
        
        tokens_cand = tokenize_and_clean(cand_narrative)
        tokens_jd = tokenize_and_clean(jd_text)
        
        raw_similarity = calculate_cosine(tokens_cand, tokens_jd)
        
        # Adjust similarity with skill alignment from TechAgent to make it specialized
        # e.g., semantic similarity should be higher if tech skills align well
        semantic_score = 0.7 * raw_similarity + 0.3 * tech_res["score"]
        semantic_score = max(0.0, min(1.0, semantic_score))

        # 3. Compute Behavioral Signals Score (60% weight)
        signals = candidate.redrob_signals
        
        # notice period scoring: immediate (0 days) is 1.0, 90 days is 0.0
        notice = signals.notice_period_days
        if notice is None:
            notice = 30  # default/average
        notice_score = 1.0 - (notice / 90.0)
        notice_score = max(0.0, min(1.0, notice_score))

        recruiter_response = signals.recruiter_response_rate or 0.0
        github_val = (signals.github_activity_score or 0.0) / 100.0
        open_to_work = 1.0 if signals.open_to_work_flag else 0.0
        willing_to_relocate = 1.0 if signals.willing_to_relocate else 0.0

        # Weights sum to 0.60
        behavioral_score = (
            0.20 * notice_score + 
            0.15 * recruiter_response + 
            0.10 * github_val + 
            0.10 * open_to_work + 
            0.05 * willing_to_relocate
        )

        # 4. Aggregate Overall Score
        # Match weight allocations exactly: 0.60 behavioral + 0.40 semantic similarity
        overall_score = behavioral_score + (semantic_score * 0.40)
        overall_score = max(0.0, min(1.0, overall_score))

        # 5. Apply Honeypot penalty if flagged
        is_honeypot = risk_res["is_honeypot"]
        if is_honeypot:
            # Drop the overall score to a low threshold, preserving relative order slightly
            overall_score = min(0.05, overall_score * 0.1)

        # 6. Overall Confidence Calculation
        # Confidence score based on data completeness
        conf_score = 0.0
        if candidate.profile.location:
            conf_score += 0.2
        if candidate.education:
            conf_score += 0.2
        if candidate.skills:
            conf_score += 0.2
        # Check if descriptions exist in career history
        has_descs = any(entry.description for entry in candidate.career_history)
        if has_descs:
            conf_score += 0.4
        elif candidate.career_history:
            conf_score += 0.2  # title & company only

        # 7. Generate Structured Explainability Insights
        strengths = []
        gaps = []
        red_flags = []

        # Strengths
        if tech_res["score"] > 0.7:
            strengths.append(f"Highly aligned technical skills: matched {len(tech_res['matched_required'])} required skills")
        elif len(tech_res["matched_required"]) > 0:
            strengths.append(f"Matched required skills: {', '.join(tech_res['matched_required'])}")

        if exp_res["years_of_experience"] >= exp_res["min_experience_required"] and exp_res["min_experience_required"] > 0:
            strengths.append(f"Meets or exceeds required experience of {exp_res['min_experience_required']} years (has {exp_res['years_of_experience']} years)")
        
        if ach_res["quantified_metrics_count"] >= 2:
            strengths.append("Career history contains strong quantified business metrics")

        if growth_res["promotions_count"] > 0:
            strengths.append(f"Demonstrated career progression with {growth_res['promotions_count']} title promotions")

        if signals.open_to_work_flag:
            strengths.append("Actively open to new opportunities ('Open to work')")

        # Gaps
        if tech_res["missing_required"]:
            gaps.append(f"Missing required skills: {', '.join(tech_res['missing_required'])}")
        
        if exp_res["years_of_experience"] < exp_res["min_experience_required"]:
            gaps.append(f"Underexperienced: Has {exp_res['years_of_experience']} years vs required {exp_res['min_experience_required']} years")

        # Red Flags
        if is_honeypot:
            red_flags.append(f"Synthetic Profile Indicator (Honeypot): {', '.join(risk_res['honeypot_reasons'])}")
        if risk_res["career_gaps"]:
            for gap in risk_res["career_gaps"][:2]:
                red_flags.append(gap)
        if risk_res["is_job_hopper"]:
            red_flags.append(f"Frequent short tenures (job hoppings): {len(risk_res['short_tenures'])} roles under 6 months")

        # Rationale
        if is_honeypot:
            rationale = "Flagged as a synthetic or honeypot profile. Downranked to the lowest index."
        elif overall_score >= 0.75:
            rationale = "Outstanding fit displaying rich experience, active skills match, strong notice availability, and progressive career history."
        elif overall_score >= 0.50:
            rationale = "A solid contender meeting core operational requirements but lacking some secondary preferred skills or tenure length."
        else:
            rationale = "Candidate shows low technical/skill alignment or significant risk indicators (e.g. gaps/hopping) that outweigh signals."

        return {
            "overall_score": round(overall_score, 4),
            "confidence_score": round(conf_score, 2),
            "is_honeypot": is_honeypot,
            "behavioral_details": {
                "score": round(behavioral_score, 4),
                "notice_period_days": notice,
                "recruiter_response_rate": recruiter_response,
                "github_activity_score": signals.github_activity_score,
                "open_to_work": signals.open_to_work_flag,
                "willing_to_relocate": signals.willing_to_relocate,
            },
            "semantic_details": {
                "similarity_score": round(raw_similarity, 4),
                "skills_adjusted_score": round(semantic_score, 4),
            },
            "sub_agents": {
                "technical": tech_res,
                "experience": exp_res,
                "achievements": ach_res,
                "growth": growth_res,
                "risk": risk_res,
            },
            "explainability": {
                "strengths": strengths,
                "gaps": gaps,
                "risk_red_flags": red_flags,
                "recommendation_rationale": rationale,
            }
        }
