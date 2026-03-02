from __future__ import annotations

from typing import Dict

from .models import ConfidenceScores, UmlModel


def compute_confidence(model: UmlModel) -> ConfidenceScores:
    """
    Stage 7: Confidence Scoring (hybrid-ready, currently rule-based).

    Simple heuristic:
    - Classes: high confidence (0.9)
    - Relationships:
        - inheritance: 0.9
        - composition/aggregation: 0.8
        - association: 0.75
    """
    scores: Dict[str, float] = {}

    for cls in model.classes:
        scores[cls.name] = 0.9

    for rel in model.relationships:
        key = f"{rel.type}:{rel.source}->{rel.target}"
        if rel.type == "inheritance":
            scores[key] = 0.9
        elif rel.type in ("composition", "aggregation"):
            scores[key] = 0.8
        else:
            scores[key] = 0.75

    return ConfidenceScores(scores=scores)

