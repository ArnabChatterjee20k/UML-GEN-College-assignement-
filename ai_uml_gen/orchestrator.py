from __future__ import annotations

from dataclasses import asdict
from typing import Any, Dict, Optional

from .confidence import compute_confidence
from .models import (
    ConfidenceScores,
    RequirementDocument,
    UmlModel,
    ValidationResult,
)
from .normalization import normalize_domain
from .plantuml_generator import generate_plantuml
from .preprocessing import preprocess_text
from .relationship_reasoning import run_relationship_reasoning
from .segmentation import segment_requirements
from .semantic_extraction import run_semantic_extraction
from .uml_builder import build_uml_structure
from .validation import validate_uml_model


def run_pipeline(
    raw_text: str,
    llm_model: str = "gemini-3-flash-preview",
) -> Dict[str, Any]:
    """
    Run the full SRS → PlantUML pipeline.

    Returns a dict with:
    - "plantuml": str
    - "requirement_document": RequirementDocument (as dict)
    - "semantic_model": dict
    - "normalized_domain": dict
    - "uml_model": dict
    - "validation": dict
    - "confidence": dict
    """
    # Stage 0
    cleaned = preprocess_text(raw_text)

    # Stage 1
    segments = segment_requirements(cleaned)
    req_doc = RequirementDocument(
        raw_text=raw_text,
        cleaned_text=cleaned,
        segments=segments,
    )

    # Stage 2
    semantic = run_semantic_extraction(segments, model_name=llm_model)

    # Stage 3
    normalized = normalize_domain(semantic)

    # Stage 4
    uml_structure: UmlModel = build_uml_structure(normalized)

    # Stage 5
    relationships = run_relationship_reasoning(
        normalized, uml_structure, model_name=llm_model
    )
    uml_with_rels = UmlModel(
        classes=uml_structure.classes,
        relationships=relationships,
    )

    # Stage 6
    validation: ValidationResult = validate_uml_model(uml_with_rels)
    validated_model = validation.validated_model

    # Stage 7
    confidence: ConfidenceScores = compute_confidence(validated_model)

    # Stage 8
    plantuml = generate_plantuml(validated_model)

    return {
        "plantuml": plantuml,
        "requirement_document": asdict(req_doc),
        "semantic_model": {
            "actors": semantic.actors,
            "entities": semantic.entities,
            "actions": [asdict(a) for a in semantic.actions],
            "inheritance_candidates": [
                asdict(c) for c in semantic.inheritance_candidates
            ],
        },
        "normalized_domain": {
            "entities": normalized.entities,
            "actors": normalized.actors,
            "actions": [asdict(a) for a in normalized.actions],
            "inheritance_candidates": [
                asdict(c) for c in normalized.inheritance_candidates
            ],
        },
        "uml_model": {
            "classes": [
                {
                    "name": c.name,
                    "attributes": [asdict(a) for a in c.attributes],
                    "methods": [asdict(m) for m in c.methods],
                }
                for c in validated_model.classes
            ],
            "relationships": [asdict(r) for r in validated_model.relationships],
        },
        "validation": {
            "issues": validation.issues,
        },
        "confidence": confidence.scores,
    }

