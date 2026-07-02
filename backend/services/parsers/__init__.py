"""File-level parsers: JSONL, DOCX, CSV, JSON Schema."""
from __future__ import annotations
import csv
import json
import logging
from pathlib import Path
from typing import Any
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)


# ── JSONL Parser ─────────────────────────────────────────────────────────────

def parse_jsonl(path: str | Path) -> list[dict[str, Any]]:
    """Parse a JSONL file, recovering from per-line errors."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"JSONL file not found: {path}")
    records: list[dict] = []
    errors: list[str] = []
    with path.open("r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as e:
                errors.append(f"Line {line_num}: {e}")
                logger.warning("JSONL parse error on line %d: %s", line_num, e)
    if errors:
        logger.warning("JSONL parsing completed with %d errors", len(errors))
    return records


# ── DOCX Parser ──────────────────────────────────────────────────────────────

def parse_docx(path: str | Path) -> dict[str, str]:
    """Parse a DOCX file into heading-keyed sections."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"DOCX file not found: {path}")
    doc = DocxDocument(str(path))
    sections: dict[str, str] = {}
    current_heading: str | None = None
    current_content: list[str] = []

    for para in doc.paragraphs:
        if para.style and para.style.name and para.style.name.startswith("Heading"):
            if current_heading is not None:
                sections[current_heading] = "\n".join(current_content).strip()
            current_heading = para.text.strip()
            current_content = []
        elif current_heading is not None:
            if para.text.strip():
                current_content.append(para.text.strip())
        else:
            # Content before first heading
            if para.text.strip():
                sections.setdefault("_preamble", "")
                sections["_preamble"] += para.text.strip() + "\n"

    # Flush last section
    if current_heading is not None:
        sections[current_heading] = "\n".join(current_content).strip()

    return sections


def extract_bullet_items(sections: dict[str, str], key: str) -> list[str]:
    """Extract bullet list items from a named section."""
    content = sections.get(key, "")
    return [line.strip().lstrip("•-– ").strip() for line in content.split("\n") if line.strip()]


# ── CSV Parser ───────────────────────────────────────────────────────────────

def parse_csv_file(path: str | Path) -> list[dict[str, str]]:
    """Parse a CSV file into a list of row dicts."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ── JSON Schema Validator ────────────────────────────────────────────────────

def load_json_schema(path: str | Path) -> dict[str, Any]:
    """Load a JSON Schema file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Schema file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate_against_schema(data: dict, schema: dict) -> list[str]:
    """Validate a dict against a JSON schema. Returns list of error messages."""
    try:
        import jsonschema
        validator = jsonschema.Draft7Validator(schema)
        return [e.message for e in validator.iter_errors(data)]
    except ImportError:
        logger.warning("jsonschema not installed, skipping validation")
        return []
