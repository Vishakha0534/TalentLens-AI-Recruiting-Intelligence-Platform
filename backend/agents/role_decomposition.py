"""Agent for Job Description Role Decomposition."""
from __future__ import annotations
import logging
from typing import Any, List, Optional, Set
from backend.app.schemas.ingestion import JobDescription

logger = logging.getLogger(__name__)

# Standard locations and synonyms for mapping
LOCATION_MAPPINGS = {
    "bengaluru": ["bengaluru", "bangalore", "blr"],
    "delhi ncr": ["delhi", "noida", "gurugram", "gurgaon", "ncr", "ghaziabad", "faridabad"],
    "pune": ["pune"],
    "mumbai": ["mumbai", "bombay"],
    "hyderabad": ["hyderabad"],
    "chennai": ["chennai", "madras"],
    "kolkata": ["kolkata", "calcutta"],
}

SENIORITY_KEYWORDS = {
    "senior": ["senior", "sr", "sr.", "lead", "staff", "principal", "architect", "manager", "head", "director"],
    "mid": ["mid", "intermediate"],
    "junior": ["junior", "jr", "jr.", "entry", "associate", "intern"],
}

class RoleDecompositionAgent:
    """Agent that handles extracting expectation structures from the Job Description."""

    def __init__(self, jd: Optional[JobDescription]):
        self.jd = jd
        self.title = ""
        self.company = ""
        self.required_skills: Set[str] = set()
        self.preferred_skills: Set[str] = set()
        self.min_experience: int = 0
        self.preferred_locations: List[str] = []
        self.seniority_levels: List[str] = []

        if jd:
            self.decompose()

    def decompose(self) -> None:
        """Extract structured expectation layers from the Raw/Structured Job Description."""
        if not self.jd:
            return

        self.title = self.jd.title or ""
        self.company = self.jd.company or ""
        self.min_experience = self.jd.min_experience or 0

        # Extract and normalize skills
        from backend.services.parsers.candidate_parser import normalize_skills
        self.required_skills = set(normalize_skills(self.jd.required_skills))
        self.preferred_skills = set(normalize_skills(self.jd.preferred_skills))

        # Backup: Extract skills from bullet points in sections if we have them but required_skills is empty
        if not self.required_skills and self.jd.sections:
            for sec_name, sec_content in self.jd.sections.items():
                if "qualification" in sec_name.lower() or "requirement" in sec_name.lower():
                    # Parse lines
                    for line in sec_content.split("\n"):
                        # Extract technologies like python, pytorch etc.
                        line_normalized = normalize_skills(line.replace(",", " ").split())
                        for sk in line_normalized:
                            if sk and len(sk) > 1:
                                self.required_skills.add(sk)

        # Extract seniority level from title
        title_lower = self.title.lower()
        for level, keywords in SENIORITY_KEYWORDS.items():
            for kw in keywords:
                if kw in title_lower:
                    self.seniority_levels.append(level)
                    break

        if not self.seniority_levels:
            # Default seniority level based on min_experience if title has no clear keyword
            if self.min_experience >= 5:
                self.seniority_levels.append("senior")
            elif self.min_experience >= 2:
                self.seniority_levels.append("mid")
            else:
                self.seniority_levels.append("junior")

        # Map preferred locations
        loc = self.jd.location
        if loc:
            loc_lower = loc.lower()
            found = False
            for canonical, syns in LOCATION_MAPPINGS.items():
                for syn in syns:
                    if syn in loc_lower:
                        self.preferred_locations.append(canonical)
                        found = True
                        break
            if not found:
                self.preferred_locations.append(loc)
        else:
            # Check sections for location info
            loc_section = self.jd.sections.get("Location & Compensation", "")
            if loc_section:
                loc_lower = loc_section.lower()
                for canonical, syns in LOCATION_MAPPINGS.items():
                    for syn in syns:
                        if syn in loc_lower:
                            self.preferred_locations.append(canonical)
                            break

        logger.info(
            "Decomposed JD: title=%s, min_exp=%d, req_skills=%s, fav_locations=%s",
            self.title, self.min_experience, list(self.required_skills), self.preferred_locations
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert decomposition details to dictionary."""
        return {
            "title": self.title,
            "company": self.company,
            "required_skills": list(self.required_skills),
            "preferred_skills": list(self.preferred_skills),
            "min_experience": self.min_experience,
            "preferred_locations": self.preferred_locations,
            "seniority_levels": self.seniority_levels,
        }
