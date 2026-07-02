"""Unit tests for the AI specialized agents and ranking engine."""
from __future__ import annotations
import pytest
from backend.app.schemas.ingestion import (
    Candidate, CandidateProfile, CareerEntry, Education,
    RedrobSignals, QualityMetadata, JobDescription
)
from backend.agents.role_decomposition import RoleDecompositionAgent
from backend.agents.technical_agent import TechnicalAgent
from backend.agents.experience_agent import ExperienceAgent
from backend.agents.achievement_agent import AchievementAgent
from backend.agents.growth_agent import GrowthAgent
from backend.agents.risk_agent import RiskAgent
from backend.agents.meta_agent import MetaAgent
from backend.agents.ranking_engine import RankingEngine

@pytest.fixture
def sample_jd():
    return JobDescription(
        title="Senior Python Web Developer",
        company="TechCorp",
        sections={
            "Role Overview": "We want an experienced developer specializing in backend Python products.",
            "Qualifications": "Requires 5+ years of experience. Must know Python, PyTorch, FastAPI. Preferred: PostgreSQL."
        },
        required_skills=["Python", "PyTorch", "FastAPI"],
        preferred_skills=["PostgreSQL"],
        min_experience=5,
        location="Bengaluru"
    )

@pytest.fixture
def sample_candidate_standard():
    return Candidate(
        candidate_id="CAND_STD",
        profile=CandidateProfile(
            current_title="Senior Python Engineer",
            years_of_experience=6.0,
            location="Bengaluru",
            country="India",
            headline="Backend Developer with 6 years experience"
        ),
        career_history=[
            CareerEntry(
                title="Senior Python Engineer",
                company="StartupX",
                description="Led backend development. Optimized database queries, improving performance by 40%. Scaled API to 10k users.",
                duration_months=24,
                is_current=True,
                start_date="2024-07-01",
                end_date=None
            ),
            CareerEntry(
                title="Python Developer",
                company="CorpY",
                description="Developed APIs. Built services in Django. Saved 20 hours per week of manual data entry.",
                duration_months=36,
                is_current=False,
                start_date="2021-06-01",
                end_date="2024-06-01"
            )
        ],
        education=[
            Education(
                degree="B.E.",
                field_of_study="Computer Science",
                institution="IIT",
                graduation_year=2021
            )
        ],
        skills=["Python", "FastAPI", "PostgreSQL", "Django"],
        redrob_signals=RedrobSignals(
            recruiter_response_rate=0.9,
            open_to_work_flag=True,
            notice_period_days=15,
            github_activity_score=80,
            willing_to_relocate=True
        ),
        quality=QualityMetadata(
            is_honeypot=False,
            honeypot_reasons=[],
            missing_fields=[],
            normalization_applied=[]
        )
    )

@pytest.fixture
def sample_candidate_honeypot():
    return Candidate(
        candidate_id="CAND_HONEY",
        profile=CandidateProfile(
            current_title="Junior Engineer",
            years_of_experience=1.0,
            location="Pune",
            country="India"
        ),
        career_history=[
            CareerEntry(
                title="Junior Dev",
                company="SmallCorp",
                duration_months=6,
                is_current=True
            )
        ],
        education=[
            Education(
                graduation_year=2028  # Future year
            )
        ],
        skills=["Python", "FastAPI", "React", "K8s", "Docker", "AWS", "Go", "Rust", "TensorFlow", "PyTorch", "Spark", "NoSQL", "Git"],
        redrob_signals=RedrobSignals(
            recruiter_response_rate=0.99,
            open_to_work_flag=True,
            notice_period_days=0,
            github_activity_score=98,
            willing_to_relocate=True
        ),
        quality=QualityMetadata(
            is_honeypot=True,
            honeypot_reasons=["Future graduation year", "Excessive skills for experience", "GitHub score > 95 with low experience"],
            missing_fields=[],
            normalization_applied=[]
        )
    )

class TestSpecializedAgents:
    def test_role_decomposition(self, sample_jd):
        agent = RoleDecompositionAgent(sample_jd)
        assert agent.min_experience == 5
        assert "Python" in agent.required_skills
        assert "PyTorch" in agent.required_skills
        assert "FastAPI" in agent.required_skills
        assert "PostgreSQL" in agent.preferred_skills
        assert "senior" in agent.seniority_levels
        assert "bengaluru" in agent.preferred_locations

    def test_technical_agent(self, sample_jd, sample_candidate_standard):
        jd_decomp = RoleDecompositionAgent(sample_jd)
        agent = TechnicalAgent(jd_decomp)
        res = agent.evaluate(sample_candidate_standard)
        assert "Python" in res["matched_required"]
        assert "FastAPI" in res["matched_required"]
        assert "PyTorch" in res["missing_required"]
        assert "PostgreSQL" in res["matched_preferred"]
        # Required matched: 2/3 (66%). Preferred matched: 1/1 (100%).
        # Score calculation: 0.7 * (2/3) + 0.3 * 1.0 = ~0.767
        # PyTorch is missing, but related is TensorFlow etc. Standard candidate has Python/FastAPI/Postgres/Django.
        assert res["score"] > 0.7
        assert res["score"] <= 1.0

    def test_experience_agent(self, sample_jd, sample_candidate_standard):
        jd_decomp = RoleDecompositionAgent(sample_jd)
        agent = ExperienceAgent(jd_decomp)
        res = agent.evaluate(sample_candidate_standard)
        assert res["years_of_experience"] == 6.0
        assert "senior" in res["detected_seniority_title"]
        assert res["score"] >= 0.9

    def test_achievement_agent(self, sample_jd, sample_candidate_standard):
        jd_decomp = RoleDecompositionAgent(sample_jd)
        agent = AchievementAgent(jd_decomp)
        res = agent.evaluate(sample_candidate_standard)
        assert res["action_verbs_count"] >= 3  # Led, Optimized, Scaled, Developed, Built, Saved
        assert res["quantified_metrics_count"] >= 2  # 40%, 10k
        assert res["score"] >= 0.6

    def test_growth_agent(self, sample_jd, sample_candidate_standard):
        jd_decomp = RoleDecompositionAgent(sample_jd)
        agent = GrowthAgent(jd_decomp)
        res = agent.evaluate(sample_candidate_standard)
        # Standard: developer -> senior engineer (index 1 -> index 0: promotions count = 1)
        assert res["promotions_count"] == 1
        assert res["score"] >= 0.6

    def test_risk_agent(self, sample_jd, sample_candidate_standard, sample_candidate_honeypot):
        jd_decomp = RoleDecompositionAgent(sample_jd)
        agent = RiskAgent(jd_decomp)
        
        # Standard candidate
        res_std = agent.evaluate(sample_candidate_standard)
        assert res_std["is_honeypot"] is False
        assert res_std["score"] == 0.0  # no risks

        # Honeypot candidate
        res_honey = agent.evaluate(sample_candidate_honeypot)
        assert res_honey["is_honeypot"] is True
        assert res_honey["score"] == 1.0

    def test_meta_agent(self, sample_jd, sample_candidate_standard, sample_candidate_honeypot):
        jd_decomp = RoleDecompositionAgent(sample_jd)
        agent = MetaAgent(jd_decomp)
        
        # Standard
        res_std = agent.evaluate(sample_candidate_standard)
        assert res_std["overall_score"] > 0.6
        assert len(res_std["explainability"]["strengths"]) > 0
        assert len(res_std["explainability"]["gaps"]) > 0
        
        # Honeypot
        res_honey = agent.evaluate(sample_candidate_honeypot)
        assert res_honey["is_honeypot"] is True
        assert res_honey["overall_score"] <= 0.05

    def test_ranking_engine(self, sample_jd, sample_candidate_standard, sample_candidate_honeypot):
        engine = RankingEngine(sample_jd)
        results = engine.rank_candidates([sample_candidate_honeypot, sample_candidate_standard])
        
        # Candidate Standard must be rank 1, Honeypot must be rank 2
        assert len(results) == 2
        assert results[0]["candidate_id"] == "CAND_STD"
        assert results[0]["rank"] == 1
        assert results[1]["candidate_id"] == "CAND_HONEY"
        assert results[1]["rank"] == 2
        # Tie breaking check
        cand_tie1 = sample_candidate_standard
        import copy
        cand_tie2 = copy.deepcopy(sample_candidate_standard)
        cand_tie2.candidate_id = "CAND_STD_Z"
        
        results_tie = engine.rank_candidates([cand_tie2, cand_tie1])
        assert results_tie[0]["candidate_id"] == "CAND_STD"  # alphabetical sorting: CAND_STD before CAND_STD_Z
