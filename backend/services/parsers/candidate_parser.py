"""Domain-level candidate parser: assembles raw dict into a Candidate model."""
from __future__ import annotations
import logging
import re
from typing import Any

from backend.app.schemas.ingestion import (
    Candidate, CandidateProfile, CareerEntry, Education,
    RedrobSignals, QualityMetadata,
)

logger = logging.getLogger(__name__)

# ── Title Normalization ──────────────────────────────────────────────────────
TITLE_ALIASES = {
    "sr.": "Senior", "sr": "Senior", "jr.": "Junior", "jr": "Junior",
    "engg": "Engineer", "engg.": "Engineer", "dev": "Developer",
    "mgr": "Manager", "vp": "Vice President", "svp": "Senior Vice President",
}

def normalize_title(title: str) -> str:
    """Normalize a job title: expand abbreviations, fix casing."""
    if not title:
        return "Unknown"
    words = title.split()
    normalized = []
    for w in words:
        replacement = TITLE_ALIASES.get(w.lower())
        if replacement:
            normalized.append(replacement)
        else:
            normalized.append(w.title() if w.islower() or w.isupper() else w)
    return " ".join(normalized)


# ── Skills Normalization ─────────────────────────────────────────────────────
SKILL_ALIASES = {
    "js": "JavaScript", "ts": "TypeScript", "py": "Python",
    "k8s": "Kubernetes", "tf": "TensorFlow", "pt": "PyTorch",
    "postgres": "PostgreSQL", "mongo": "MongoDB",
    "react.js": "React", "reactjs": "React",
    "node.js": "Node.js", "nodejs": "Node.js",
    "vue.js": "Vue.js", "vuejs": "Vue.js",
}

def normalize_skills(skills: list[str]) -> list[str]:
    """Deduplicate, normalize casing, and resolve aliases."""
    seen: set[str] = set()
    result: list[str] = []
    for s in skills:
        s = s.strip()
        if not s:
            continue
        canonical = SKILL_ALIASES.get(s.lower(), s)
        key = canonical.lower()
        if key not in seen:
            seen.add(key)
            result.append(canonical)
    return result


# ── Sub-Parsers ──────────────────────────────────────────────────────────────

def parse_career_history(entries: list[dict[str, Any]]) -> list[CareerEntry]:
    """Parse and validate career history entries."""
    result = []
    for entry in entries:
        result.append(CareerEntry(
            title=normalize_title(entry.get("title", "Unknown")),
            company=entry.get("company", "Unknown"),
            description=entry.get("description"),
            duration_months=entry.get("duration_months"),
            is_current=entry.get("is_current", False),
            industry=entry.get("industry"),
            company_size=entry.get("company_size"),
            start_date=entry.get("start_date"),
            end_date=entry.get("end_date"),
        ))
    return result


def parse_education(entries: list[dict[str, Any]]) -> list[Education]:
    """Parse education entries."""
    result = []
    for entry in entries:
        result.append(Education(
            degree=entry.get("degree"),
            field_of_study=entry.get("field_of_study"),
            institution=entry.get("institution"),
            graduation_year=entry.get("graduation_year"),
            gpa=entry.get("gpa"),
        ))
    return result


def parse_signals(raw: dict[str, Any]) -> RedrobSignals:
    """Parse redrob behavioral signals with type coercion."""
    if not raw:
        return RedrobSignals()
    # Clamp values to valid ranges
    rr = raw.get("recruiter_response_rate")
    if rr is not None:
        rr = max(0.0, min(1.0, float(rr)))
    gas = raw.get("github_activity_score")
    if gas is not None:
        gas = max(0, min(100, int(gas)))
    npd = raw.get("notice_period_days")
    if npd is not None:
        npd = max(0, int(npd))
    return RedrobSignals(
        recruiter_response_rate=rr,
        open_to_work_flag=raw.get("open_to_work_flag"),
        notice_period_days=npd,
        github_activity_score=gas,
        willing_to_relocate=raw.get("willing_to_relocate"),
    )


# ── Missing Value Handler ────────────────────────────────────────────────────

def handle_missing_values(raw: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Fill defaults for missing fields, return list of missing field names."""
    missing: list[str] = []
    profile = raw.get("profile", {})
    if not profile.get("current_title"):
        profile["current_title"] = "Unknown"
        missing.append("profile.current_title")
    if profile.get("years_of_experience") is None:
        missing.append("profile.years_of_experience")
    if not profile.get("location"):
        missing.append("profile.location")
    if not profile.get("headline"):
        missing.append("profile.headline")
    raw["profile"] = profile
    if not raw.get("career_history"):
        raw["career_history"] = []
        missing.append("career_history")
    if not raw.get("education"):
        raw["education"] = []
        missing.append("education")
    if not raw.get("skills"):
        raw["skills"] = []
        missing.append("skills")
    if not raw.get("redrob_signals"):
        raw["redrob_signals"] = {}
        missing.append("redrob_signals")
    return raw, missing


# ── Honeypot Detector ────────────────────────────────────────────────────────

def detect_honeypot(raw: dict[str, Any]) -> tuple[bool, list[str]]:
    """Detect honeypot/synthetic profiles using heuristics."""
    reasons: list[str] = []
    profile = raw.get("profile", {})
    signals = raw.get("redrob_signals", {})
    career = raw.get("career_history", [])
    education = raw.get("education", [])
    skills = raw.get("skills", [])
    yoe = profile.get("years_of_experience")

    # Rule 1: Too many skills for too little experience
    if yoe is not None and yoe <= 2 and len(skills) > 12:
        reasons.append(f"Excessive skills ({len(skills)}) for {yoe} years experience")

    # Rule 2: High github + low experience
    gas = signals.get("github_activity_score")
    if gas is not None and gas > 95 and yoe is not None and yoe < 2:
        reasons.append(f"GitHub score {gas} with only {yoe}yr experience")

    # Rule 3: High recruiter response + thin career
    rr = signals.get("recruiter_response_rate")
    if rr is not None and rr > 0.95 and len(career) < 2:
        reasons.append(f"Recruiter response {rr} with only {len(career)} career entries")

    # Rule 4: Future graduation year
    for edu in education:
        gy = edu.get("graduation_year")
        if gy is not None and gy > 2026:
            reasons.append(f"Future graduation year: {gy}")

    # Rule 5: Self-reported YoE far exceeds career span
    if yoe is not None and career:
        total_months = sum(e.get("duration_months", 0) or 0 for e in career)
        computed_years = total_months / 12
        if yoe > computed_years + 5:
            reasons.append(f"Self-reported {yoe}yr vs computed {computed_years:.1f}yr from career")

    return len(reasons) > 0, reasons


# ── Main Candidate Parser ────────────────────────────────────────────────────

def parse_candidate(raw: dict[str, Any]) -> Candidate:
    """Parse a raw candidate dict into a fully validated Candidate model."""
    # Handle missing values
    raw, missing_fields = handle_missing_values(raw)

    # Detect honeypot
    is_honeypot, honeypot_reasons = detect_honeypot(raw)

    profile_data = raw.get("profile", {})
    normalizations: list[str] = []

    # Normalize title
    orig_title = profile_data.get("current_title", "Unknown")
    norm_title = normalize_title(orig_title)
    if norm_title != orig_title:
        normalizations.append(f"title: '{orig_title}' → '{norm_title}'")

    # Normalize skills
    raw_skills = raw.get("skills", [])
    norm_skills = normalize_skills(raw_skills)
    if len(norm_skills) != len(raw_skills):
        normalizations.append(f"skills: deduped {len(raw_skills)} → {len(norm_skills)}")

    return Candidate(
        candidate_id=raw.get("candidate_id", "CAND_UNKNOWN"),
        profile=CandidateProfile(
            current_title=norm_title,
            years_of_experience=profile_data.get("years_of_experience"),
            location=profile_data.get("location"),
            country=profile_data.get("country"),
            headline=profile_data.get("headline"),
        ),
        career_history=parse_career_history(raw.get("career_history", [])),
        education=parse_education(raw.get("education", [])),
        skills=norm_skills,
        redrob_signals=parse_signals(raw.get("redrob_signals", {})),
        quality=QualityMetadata(
            is_honeypot=is_honeypot,
            honeypot_reasons=honeypot_reasons,
            missing_fields=missing_fields,
            normalization_applied=normalizations,
        ),
    )
