"""DatasetLoader: orchestrates loading all India Runs dataset files."""
from __future__ import annotations
import logging
import re
from pathlib import Path
from typing import Optional

from backend.app.schemas.ingestion import (
    Candidate, JobDescription, SubmissionSpec, IngestionStats,
)
from backend.services.parsers import (
    parse_jsonl, parse_docx, extract_bullet_items,
    parse_csv_file, load_json_schema, validate_against_schema,
)
from backend.services.parsers.candidate_parser import parse_candidate

logger = logging.getLogger(__name__)


class DatasetLoader:
    """Singleton-style loader for the full India Runs dataset."""

    def __init__(self, data_dir: str | Path = "data"):
        self.data_dir = Path(data_dir)
        self._candidates: list[Candidate] = []
        self._job_description: Optional[JobDescription] = None
        self._submission_spec: Optional[SubmissionSpec] = None
        self._schema: dict = {}
        self._stats: Optional[IngestionStats] = None
        self._loaded = False
        self._parse_errors = 0

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def load_all(self) -> IngestionStats:
        """Load and parse all dataset files."""
        logger.info("Loading dataset from %s", self.data_dir)
        self._candidates = []
        self._parse_errors = 0
        files_loaded: list[str] = []

        # 1. Load schema
        schema_path = self.data_dir / "candidate_schema.json"
        if schema_path.exists():
            self._schema = load_json_schema(schema_path)
            files_loaded.append("candidate_schema.json")

        # 2. Parse candidates
        jsonl_path = self.data_dir / "candidates.jsonl"
        if jsonl_path.exists():
            raw_candidates = parse_jsonl(jsonl_path)
            for raw in raw_candidates:
                try:
                    # Validate against schema if available
                    if self._schema:
                        errors = validate_against_schema(raw, self._schema)
                        if errors:
                            logger.warning("Schema errors for %s: %s",
                                           raw.get("candidate_id", "?"), errors)
                    candidate = parse_candidate(raw)
                    self._candidates.append(candidate)
                except Exception as e:
                    self._parse_errors += 1
                    logger.error("Failed to parse candidate: %s", e)
            files_loaded.append("candidates.jsonl")

        # 3. Parse job description
        jd_path = self.data_dir / "job_description.docx"
        if jd_path.exists():
            self._job_description = self._parse_job_description(jd_path)
            files_loaded.append("job_description.docx")

        # 4. Parse submission spec
        spec_path = self.data_dir / "submission_spec.docx"
        if spec_path.exists():
            self._submission_spec = self._parse_submission_spec(spec_path)
            files_loaded.append("submission_spec.docx")

        # 5. Parse signals doc (informational)
        signals_path = self.data_dir / "redrob_signals_doc.docx"
        if signals_path.exists():
            parse_docx(signals_path)  # just validate it parses
            files_loaded.append("redrob_signals_doc.docx")

        # 6. Parse sample submission CSV
        csv_path = self.data_dir / "sample_submission.csv"
        if csv_path.exists():
            parse_csv_file(csv_path)  # validate it parses
            files_loaded.append("sample_submission.csv")

        # Build stats
        missing_summary: dict[str, int] = {}
        for c in self._candidates:
            for field in c.quality.missing_fields:
                missing_summary[field] = missing_summary.get(field, 0) + 1

        honeypot_count = sum(1 for c in self._candidates if c.quality.is_honeypot)
        self._stats = IngestionStats(
            total_candidates=len(self._candidates),
            valid_candidates=len(self._candidates) - honeypot_count,
            honeypot_count=honeypot_count,
            parse_errors=self._parse_errors,
            missing_value_summary=missing_summary,
            files_loaded=files_loaded,
        )
        self._loaded = True
        logger.info("Dataset loaded: %d candidates, %d honeypots, %d errors",
                     len(self._candidates), honeypot_count, self._parse_errors)
        return self._stats

    def _parse_job_description(self, path: Path) -> JobDescription:
        """Parse the JD docx into a structured JobDescription."""
        sections = parse_docx(path)
        title = None
        for key in sections:
            if "job description" in key.lower() or "role" in key.lower():
                title_match = re.search(r"^(.+?)(?:\s*[—–-]\s*Job Description)?$", key)
                if title_match:
                    title = title_match.group(1).strip()
                break
        # Extract first heading as title if not found
        if not title and sections:
            first_key = next(iter(sections))
            title = first_key

        required_skills = extract_bullet_items(sections, "Required Qualifications")
        preferred_skills = extract_bullet_items(sections, "Preferred Qualifications")

        # Extract min experience from required qualifications
        min_exp = None
        for item in required_skills:
            match = re.search(r"(\d+)\+?\s*years", item, re.IGNORECASE)
            if match:
                min_exp = int(match.group(1))
                break

        # Extract location
        location = None
        loc_section = sections.get("Location & Compensation", "")
        loc_match = re.search(r"Location:\s*(.+?)(?:\s*\(|$)", loc_section)
        if loc_match:
            location = loc_match.group(1).strip()

        # Extract company
        company = sections.get("Company", "").split(".")[0].strip() if "Company" in sections else None

        return JobDescription(
            title=title,
            company=company,
            sections=sections,
            required_skills=required_skills,
            preferred_skills=preferred_skills,
            min_experience=min_exp,
            location=location,
        )

    def _parse_submission_spec(self, path: Path) -> SubmissionSpec:
        """Parse the submission spec docx."""
        sections = parse_docx(path)
        return SubmissionSpec(
            output_fields=extract_bullet_items(sections, "Output Format"),
            ranking_rules=extract_bullet_items(sections, "Ranking Rules"),
            constraints=extract_bullet_items(sections, "Constraints"),
        )

    def get_candidates(self) -> list[Candidate]:
        if not self._loaded:
            self.load_all()
        return self._candidates

    def get_candidate(self, candidate_id: str) -> Optional[Candidate]:
        for c in self.get_candidates():
            if c.candidate_id == candidate_id:
                return c
        return None

    def get_job_description(self) -> Optional[JobDescription]:
        if not self._loaded:
            self.load_all()
        return self._job_description

    def get_schema(self) -> dict:
        if not self._loaded:
            self.load_all()
        return self._schema

    def get_stats(self) -> IngestionStats:
        if not self._loaded:
            self.load_all()
        return self._stats or IngestionStats()

    def reload(self) -> IngestionStats:
        """Hot-reload all dataset files from disk."""
        self._loaded = False
        return self.load_all()


# Module-level singleton
_loader: Optional[DatasetLoader] = None


def get_dataset_loader(data_dir: str | Path = "data") -> DatasetLoader:
    """Get or create the singleton DatasetLoader."""
    global _loader
    if _loader is None:
        _loader = DatasetLoader(data_dir)
    return _loader
