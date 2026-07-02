"""Location Agent: evaluates candidate location alignment with JD requirements."""
from __future__ import annotations
import logging
from typing import Any, Dict

from backend.app.schemas.ingestion import Candidate
from backend.agents.role_decomposition import RoleDecompositionAgent, LOCATION_MAPPINGS

logger = logging.getLogger(__name__)

# Reverse-map: build a lookup of synonym → canonical region
_SYN_TO_REGION: Dict[str, str] = {}
for canonical, syns in LOCATION_MAPPINGS.items():
    for s in syns:
        _SYN_TO_REGION[s] = canonical


def _normalize_location(loc: str | None) -> str | None:
    """Return canonical region name for a given location string."""
    if not loc:
        return None
    loc_lower = loc.lower().strip()
    # Direct synonym lookup
    if loc_lower in _SYN_TO_REGION:
        return _SYN_TO_REGION[loc_lower]
    # Partial match (e.g., "Bengaluru, India" → "bengaluru")
    for syn, region in _SYN_TO_REGION.items():
        if syn in loc_lower:
            return region
    return loc_lower


class LocationAgent:
    """Agent evaluating candidate's location alignment with job requirements."""

    def __init__(self, role_decomp: RoleDecompositionAgent):
        self.role_decomp = role_decomp

    def evaluate(self, candidate: Candidate) -> Dict[str, Any]:
        """Score candidate location match against preferred JD locations.

        Scoring logic:
        - Exact canonical match: 1.0
        - Same broad region (e.g., Delhi NCR cities): 0.85
        - Different city but willing to relocate: 0.6
        - Different city, not willing to relocate: 0.2
        - No location data: 0.5 (neutral)
        - No JD location preference: 1.0 (irrelevant)
        """
        jd_locations = self.role_decomp.preferred_locations
        if not jd_locations:
            return {
                "score": 1.0,
                "is_exact_match": False,
                "is_region_match": False,
                "willing_to_relocate": bool(
                    candidate.redrob_signals.willing_to_relocate
                ),
                "candidate_location": candidate.profile.location,
                "jd_preferred_locations": [],
                "reason": "No location preference specified in JD",
            }

        cand_loc = candidate.profile.location
        cand_canonical = _normalize_location(cand_loc)
        willing = bool(candidate.redrob_signals.willing_to_relocate)

        if not cand_canonical:
            # Unknown candidate location — moderate score, boosted if willing to relocate
            score = 0.6 if willing else 0.4
            return {
                "score": round(score, 4),
                "is_exact_match": False,
                "is_region_match": False,
                "willing_to_relocate": willing,
                "candidate_location": cand_loc,
                "jd_preferred_locations": jd_locations,
                "reason": "Candidate location unknown",
            }

        # Check for exact or region match
        is_exact = cand_canonical in jd_locations
        is_region = False

        if not is_exact:
            # Check if candidate city falls within a broader JD region
            # e.g., candidate in "noida" and JD wants "delhi ncr"
            for jd_loc in jd_locations:
                jd_syns = set(LOCATION_MAPPINGS.get(jd_loc, []))
                cand_syns = set(LOCATION_MAPPINGS.get(cand_canonical, []))
                if jd_syns & cand_syns:
                    is_region = True
                    break

        if is_exact:
            score = 1.0
            reason = f"Exact location match: {cand_canonical}"
        elif is_region:
            score = 0.85
            reason = f"Regional proximity match ({cand_canonical} ↔ {', '.join(jd_locations)})"
        elif willing:
            score = 0.6
            reason = f"Different location ({cand_canonical}) but willing to relocate"
        else:
            score = 0.2
            reason = f"Location mismatch ({cand_canonical} vs {', '.join(jd_locations)}), not willing to relocate"

        return {
            "score": round(score, 4),
            "is_exact_match": is_exact,
            "is_region_match": is_region,
            "willing_to_relocate": willing,
            "candidate_location": cand_loc,
            "jd_preferred_locations": jd_locations,
            "reason": reason,
        }
