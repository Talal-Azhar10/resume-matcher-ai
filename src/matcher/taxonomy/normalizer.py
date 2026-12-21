from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Pattern, Tuple

DEFAULT_TAXONOMY_PATH = Path(__file__).resolve().parents[3] / "data" / "taxonomy.json"
TOKEN_CHARS = r"A-Za-z0-9_+#."


@dataclass(frozen=True)
class SkillExtractionResult:
    """Typed output for extracted canonical skills and matched raw aliases."""

    canonical_skills: List[str]
    matched_aliases: List[str]

    def to_dict(self) -> Dict[str, List[str]]:
        return {
            "canonical_skills": self.canonical_skills,
            "matched_aliases": self.matched_aliases,
        }


def load_taxonomy(path: Path | str = DEFAULT_TAXONOMY_PATH) -> Dict[str, List[str]]:
    """Load canonical skill -> alias list mapping from a JSON file."""
    with Path(path).open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    return {str(k).strip().lower(): [str(a).strip() for a in v] for k, v in data.items()}


def _build_pattern(alias: str) -> Pattern[str]:
    """Build a case-insensitive regex using safe token lookarounds."""
    escaped = re.escape(alias)
    return re.compile(rf"(?<![{TOKEN_CHARS}]){escaped}(?![{TOKEN_CHARS}])", re.IGNORECASE)


def _compile_index(taxonomy: Dict[str, List[str]]) -> List[Tuple[str, str, Pattern[str]]]:
    entries: List[Tuple[str, str, Pattern[str]]] = []
    for canonical, aliases in taxonomy.items():
        for alias in aliases:
            entries.append((canonical, alias, _build_pattern(alias)))
    # Sort longer aliases first so specific tokens match cleanly
    entries.sort(key=lambda item: len(item[1]), reverse=True)
    return entries


_DEFAULT_INDEX = _compile_index(load_taxonomy())


def extract_skills(
    text: str,
    taxonomy_path: Path | str | None = None,
) -> Dict[str, List[str]]:
    """Extract unique, sorted canonical skills and matched aliases from free text."""
    if not text or not text.strip():
        return SkillExtractionResult(canonical_skills=[], matched_aliases=[]).to_dict()

    index = _DEFAULT_INDEX if taxonomy_path is None else _compile_index(load_taxonomy(taxonomy_path))

    canonical_found: set[str] = set()
    aliases_found: set[str] = set()

    for canonical, _alias, pattern in index:
        for match in pattern.finditer(text):
            canonical_found.add(canonical)
            aliases_found.add(match.group(0).strip())

    result = SkillExtractionResult(
        canonical_skills=sorted(canonical_found),
        matched_aliases=sorted(aliases_found, key=str.lower),
    )
    return result.to_dict()