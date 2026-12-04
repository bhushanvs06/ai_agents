"""Knowledge Base module for CareerPath AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_CAREERS_PATH = Path(__file__).resolve().parent.parent / "data" / "careers.json"


class KnowledgeBase:
    """Structured knowledge representation of career paths and requirements."""

    def __init__(self, careers_path: Optional[str | Path] = None) -> None:
        self.careers_path = Path(careers_path or DEFAULT_CAREERS_PATH)
        self._careers: List[Dict[str, Any]] = self._load_careers()
        self._by_name: Dict[str, Dict[str, Any]] = {
            c["career_name"]: c for c in self._careers
        }

    def _load_careers(self) -> List[Dict[str, Any]]:
        if not self.careers_path.exists():
            raise FileNotFoundError(f"Career knowledge base not found at {self.careers_path}")
        with self.careers_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("careers.json must contain a list of career objects.")
        return data

    def get_all_careers(self) -> List[Dict[str, Any]]:
        """Return all career definitions."""
        return list(self._careers)

    def get_career_names(self) -> List[str]:
        """Return sorted list of career names."""
        return [c["career_name"] for c in self._careers]

    def get_career(self, career_name: str) -> Optional[Dict[str, Any]]:
        """Retrieve a single career definition by exact name."""
        return self._by_name.get(career_name)

    def get_domains(self) -> List[str]:
        """Return unique career domains."""
        return sorted({c.get("domain", "General") for c in self._careers})

    def get_all_technical_skills(self) -> List[str]:
        """Return sorted unique technical skills across all careers."""
        skills = set()
        for c in self._careers:
            skills.update(c.get("required_technical_skills", {}).keys())
        return sorted(skills)

    def get_all_soft_skills(self) -> List[str]:
        """Return sorted unique soft skills across all careers."""
        skills = set()
        for c in self._careers:
            skills.update(c.get("preferred_soft_skills", {}).keys())
        return sorted(skills)

    def get_all_interests(self) -> List[str]:
        """Return sorted unique interests across all careers."""
        interests = set()
        for c in self._careers:
            interests.update(c.get("relevant_interests", []))
        return sorted(interests)

    def filter_careers(
        self,
        domain: Optional[str] = None,
        skill_level: Optional[str] = None,
        required_skill: Optional[str] = None,
        interest: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Filter careers by domain, skill level, required skill, or interest."""
        results = []
        for c in self._careers:
            if domain and domain != "All" and c.get("domain") != domain:
                continue
            if skill_level and skill_level != "All" and skill_level not in c.get("skill_level", ""):
                continue
            if required_skill and required_skill != "All":
                if required_skill not in c.get("required_technical_skills", {}):
                    continue
            if interest and interest != "All":
                if interest not in c.get("relevant_interests", []):
                    continue
            results.append(c)
        return results
