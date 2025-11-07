# src/services/ai_config.py
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict

log = logging.getLogger(__name__)

AI_DIR = Path("data/ai")

SMART_MAP = {
    "\u2018": "'",  # ‘
    "\u2019": "'",  # ’
    "\u201c": '"',  # “
    "\u201d": '"',  # ”
    "\u2013": "-",  # –
    "\u2014": "-",  # —
    "\u00a0": " ",  # nbsp
}

def _sanitize_text(s: str) -> str:
    return s.translate(str.maketrans(SMART_MAP))

class _ResumeCfg:
    def __init__(self, payload: Dict[str, Any]) -> None:
        self.skills_taxonomy = payload.get("skills_taxonomy", {})
        self.job_families    = payload.get("job_families", {})
        self.education_weights = payload.get("education_weights", {})
        self.parsing_hints   = payload.get("parsing_hints", {})
        self.synonyms        = payload.get("synonyms", {})

class _PerformanceCfg:
    def __init__(self, payload: Dict[str, Any]) -> None:
        self.competencies   = payload.get("competencies", {})
        self.writing_styles = payload.get("writing_styles", {})
        self.org_context    = payload.get("org_context", {})
        self.rating_guides  = payload.get("rating_guides", {})
        self.bias_lexicon   = payload.get("bias_lexicon", {})
        self.red_flags      = payload.get("red_flags", {})

class AIConfig:
    def __init__(self) -> None:
        self.resume: _ResumeCfg | None = None
        self.performance: _PerformanceCfg | None = None
        self._load()

    def _load_json(self, path: Path):
        if not path.exists():
            log.warning("ai_config_missing_file", file=str(path))
            return {}
        # try common encodings; fall back to sanitize
        for enc in ("utf-8", "utf-8-sig", "cp1252"):
            try:
                with path.open("r", encoding=enc) as f:
                    return json.load(f)
            except UnicodeDecodeError:
                continue
            except json.JSONDecodeError:
                break  # will try sanitize path below

        # Last resort: read text, sanitize smart chars, parse again
        try:
            raw = path.read_text(encoding="utf-8", errors="ignore")
            cleaned = _sanitize_text(raw)
            return json.loads(cleaned)
        except Exception as e:
            log.exception("ai_config_load_failed", file=str(path), error=str(e))
            return {}

    def _load(self):
        perf = AI_DIR / "performance"
        res  = AI_DIR / "resume"

        perf_payload = {
            "competencies":   self._load_json(perf / "competencies.json"),
            "writing_styles": self._load_json(perf / "writing_styles.json"),
            "org_context":    self._load_json(perf / "org_context.json"),
            "rating_guides":  self._load_json(perf / "rating_guides.json"),
            "bias_lexicon":   self._load_json(perf / "bias_lexicon.json"),
            "red_flags":      self._load_json(perf / "red_flags.json"),
        }
        self.performance = _PerformanceCfg(perf_payload)

        res_payload = {
            "skills_taxonomy":  self._load_json(res / "skills_taxonomy.json"),
            "job_families":     self._load_json(res / "job_families.json"),
            "education_weights":self._load_json(res / "education_weights.json"),
            "parsing_hints":    self._load_json(res / "parsing_hints.json"),
            "synonyms":         self._load_json(res / "synonyms.json"),
        }
        self.resume = _ResumeCfg(res_payload)

_config: AIConfig | None = None

def get_ai_config() -> AIConfig:
    global _config
    if _config is None:
        _config = AIConfig()
    return _config
