# src/services/ai_scoring.py
from __future__ import annotations
from typing import Dict, List, Tuple
import math, re

def normalize_tokens(text: str) -> List[str]:
    return re.findall(r"[a-z0-9\+\#\.]+", text.lower())

def skills_score(resume_tokens: List[str], taxonomy: Dict) -> Tuple[float, Dict[str, float]]:
    total, hits = 0.0, {}
    for cat in taxonomy.get("categories", []):
        c_weight = float(cat.get("weight", 1.0))
        for skill in cat.get("skills", []):
            base = skill["name"].lower()
            aliases = [a.lower() for a in skill.get("aliases", [])]
            weight = float(skill.get("weight", 1.0)) * c_weight
            matched = any(s in resume_tokens for s in [base, *aliases])
            if matched:
                hits[skill["name"]] = hits.get(skill["name"], 0.0) + weight
                total += weight
    return total, hits

def education_score(edu_text: str, weights: Dict) -> float:
    text = edu_text.lower()
    deg_map = weights.get("degrees", {})
    best = 0.0
    for k, v in deg_map.items():
        if k in text:
            best = max(best, float(v))
    return best

def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))
