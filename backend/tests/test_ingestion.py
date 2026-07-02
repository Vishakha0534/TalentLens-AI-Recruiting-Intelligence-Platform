"""Comprehensive tests for the data ingestion pipeline."""
import json
import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# ── Test JSONL Parser ────────────────────────────────────────────────────────

class TestJSONLParser:
    def test_parse_valid_jsonl(self, tmp_path):
        from backend.services.parsers import parse_jsonl
        f = tmp_path / "test.jsonl"
        f.write_text('{"id": 1}\n{"id": 2}\n{"id": 3}\n')
        records = parse_jsonl(f)
        assert len(records) == 3
        assert records[0]["id"] == 1

    def test_parse_empty_file(self, tmp_path):
        from backend.services.parsers import parse_jsonl
        f = tmp_path / "empty.jsonl"
        f.write_text("")
        records = parse_jsonl(f)
        assert records == []

    def test_parse_recovers_from_bad_lines(self, tmp_path):
        from backend.services.parsers import parse_jsonl
        f = tmp_path / "mixed.jsonl"
        f.write_text('{"id": 1}\nBAD LINE\n{"id": 3}\n')
        records = parse_jsonl(f)
        assert len(records) == 2

    def test_file_not_found(self):
        from backend.services.parsers import parse_jsonl
        with pytest.raises(FileNotFoundError):
            parse_jsonl("/nonexistent/file.jsonl")


# ── Test CSV Parser ──────────────────────────────────────────────────────────

class TestCSVParser:
    def test_parse_csv(self, tmp_path):
        from backend.services.parsers import parse_csv_file
        f = tmp_path / "test.csv"
        f.write_text("name,age\nAlice,30\nBob,25\n")
        rows = parse_csv_file(f)
        assert len(rows) == 2
        assert rows[0]["name"] == "Alice"


# ── Test Schema Validator ────────────────────────────────────────────────────

class TestSchemaValidator:
    def test_valid_candidate(self, tmp_path):
        from backend.services.parsers import validate_against_schema, load_json_schema
        schema_path = Path("data/candidate_schema.json")
        if not schema_path.exists():
            pytest.skip("Schema file not present")
        schema = load_json_schema(schema_path)
        valid = {
            "candidate_id": "CAND_0000001",
            "profile": {"current_title": "Engineer"},
            "career_history": [],
            "skills": ["Python"]
        }
        errors = validate_against_schema(valid, schema)
        assert errors == []

    def test_invalid_candidate(self):
        from backend.services.parsers import validate_against_schema
        schema = {
            "type": "object",
            "required": ["candidate_id"],
            "properties": {"candidate_id": {"type": "string"}}
        }
        errors = validate_against_schema({}, schema)
        assert len(errors) > 0


# ── Test Candidate Parser ────────────────────────────────────────────────────

class TestCandidateParser:
    def test_parse_full_candidate(self):
        from backend.services.parsers.candidate_parser import parse_candidate
        raw = {
            "candidate_id": "CAND_0000001",
            "profile": {
                "current_title": "ML Engineer",
                "years_of_experience": 5,
                "location": "Bengaluru",
                "country": "India",
                "headline": "ML Engineer with 5+ years"
            },
            "career_history": [
                {"title": "ML Engineer", "company": "Razorpay", "duration_months": 24, "is_current": True}
            ],
            "education": [
                {"degree": "B.Tech", "field_of_study": "CS", "institution": "IIT Bombay", "graduation_year": 2019}
            ],
            "skills": ["Python", "PyTorch", "python"],
            "redrob_signals": {
                "recruiter_response_rate": 0.8,
                "open_to_work_flag": True,
                "notice_period_days": 30,
                "github_activity_score": 75,
                "willing_to_relocate": True
            }
        }
        candidate = parse_candidate(raw)
        assert candidate.candidate_id == "CAND_0000001"
        assert candidate.profile.current_title == "Ml Engineer"  # title-cased
        assert len(candidate.skills) == 2  # "python" deduped with "Python"
        assert candidate.quality.is_honeypot is False

    def test_parse_with_missing_fields(self):
        from backend.services.parsers.candidate_parser import parse_candidate
        raw = {"candidate_id": "CAND_0000002", "profile": {}, "skills": []}
        candidate = parse_candidate(raw)
        assert candidate.profile.current_title == "Unknown"
        assert "profile.current_title" in candidate.quality.missing_fields
        assert "career_history" in candidate.quality.missing_fields

    def test_honeypot_detection(self):
        from backend.services.parsers.candidate_parser import parse_candidate
        raw = {
            "candidate_id": "CAND_HONEYPOT",
            "profile": {"current_title": "Engineer", "years_of_experience": 1},
            "career_history": [{"title": "Intern", "company": "Startup", "duration_months": 3}],
            "education": [{"graduation_year": 2030}],
            "skills": ["Python","PyTorch","TensorFlow","FastAPI","Django","React","TypeScript",
                        "Go","Rust","Kubernetes","Docker","AWS","GCP","Azure","PostgreSQL","MongoDB"],
            "redrob_signals": {"github_activity_score": 99, "recruiter_response_rate": 0.99}
        }
        candidate = parse_candidate(raw)
        assert candidate.quality.is_honeypot is True
        assert len(candidate.quality.honeypot_reasons) >= 2

    def test_title_normalization(self):
        from backend.services.parsers.candidate_parser import normalize_title
        assert normalize_title("sr. engg") == "Senior Engineer"
        assert normalize_title("jr dev") == "Junior Developer"

    def test_skills_normalization(self):
        from backend.services.parsers.candidate_parser import normalize_skills
        result = normalize_skills(["Python", "python", "py", "k8s", "kubernetes"])
        assert "Python" in result
        assert "Kubernetes" in result
        assert len(result) == 2  # deduped


# ── Test DatasetLoader ───────────────────────────────────────────────────────

class TestDatasetLoader:
    def test_load_all(self):
        from backend.services.dataset_loader import DatasetLoader
        loader = DatasetLoader("data")
        stats = loader.load_all()
        assert stats.total_candidates == 50
        assert stats.honeypot_count >= 1
        assert len(stats.files_loaded) >= 4

    def test_get_candidate_by_id(self):
        from backend.services.dataset_loader import DatasetLoader
        loader = DatasetLoader("data")
        loader.load_all()
        c = loader.get_candidate("CAND_0000001")
        assert c is not None
        assert c.candidate_id == "CAND_0000001"

    def test_get_candidate_not_found(self):
        from backend.services.dataset_loader import DatasetLoader
        loader = DatasetLoader("data")
        loader.load_all()
        assert loader.get_candidate("CAND_9999999") is None

    def test_get_job_description(self):
        from backend.services.dataset_loader import DatasetLoader
        loader = DatasetLoader("data")
        loader.load_all()
        jd = loader.get_job_description()
        assert jd is not None
        assert len(jd.sections) > 0

    def test_reload(self):
        from backend.services.dataset_loader import DatasetLoader
        loader = DatasetLoader("data")
        loader.load_all()
        stats = loader.reload()
        assert stats.total_candidates == 50


# ── Test API Endpoints ───────────────────────────────────────────────────────

class TestIngestionAPI:
    @pytest.fixture(autouse=True)
    def setup_client(self):
        """Create a test client and pre-load the dataset."""
        import backend.services.dataset_loader as dl
        dl._loader = None  # reset singleton
        from backend.app.main import app
        self.client = TestClient(app)
        # Trigger load
        self.client.post("/api/v1/ingestion/reload")

    def test_status(self):
        r = self.client.get("/api/v1/ingestion/status")
        assert r.status_code == 200
        assert r.json()["loaded"] is True

    def test_list_candidates(self):
        r = self.client.get("/api/v1/ingestion/candidates")
        assert r.status_code == 200
        data = r.json()
        assert data["total"] == 50
        assert len(data["candidates"]) == 20  # default page_size

    def test_list_candidates_pagination(self):
        r = self.client.get("/api/v1/ingestion/candidates?page=2&page_size=10")
        assert r.status_code == 200
        data = r.json()
        assert len(data["candidates"]) == 10

    def test_list_honeypots(self):
        r = self.client.get("/api/v1/ingestion/candidates?honeypot_only=true")
        assert r.status_code == 200
        data = r.json()
        assert data["total"] >= 1

    def test_get_single_candidate(self):
        r = self.client.get("/api/v1/ingestion/candidates/CAND_0000001")
        assert r.status_code == 200
        assert r.json()["candidate_id"] == "CAND_0000001"

    def test_get_candidate_not_found(self):
        r = self.client.get("/api/v1/ingestion/candidates/CAND_9999999")
        assert r.status_code == 404

    def test_job_description(self):
        r = self.client.get("/api/v1/ingestion/job-description")
        assert r.status_code == 200
        assert "sections" in r.json()

    def test_schema(self):
        r = self.client.get("/api/v1/ingestion/schema")
        assert r.status_code == 200
        assert "properties" in r.json()

    def test_stats(self):
        r = self.client.get("/api/v1/ingestion/stats")
        assert r.status_code == 200
        data = r.json()
        assert data["total_candidates"] == 50

    def test_reload(self):
        r = self.client.post("/api/v1/ingestion/reload")
        assert r.status_code == 200
        assert r.json()["stats"]["total_candidates"] == 50
