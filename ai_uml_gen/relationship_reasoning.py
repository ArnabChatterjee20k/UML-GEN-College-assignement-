from __future__ import annotations

from typing import List

from .gemini_client import call_gemini_json
from .models import (
    NormalizedDomainModel,
    UmlModel,
    UmlRelationship,
)


RELATIONSHIP_SYSTEM_PROMPT = """You are an expert in UML class diagrams.
Given classes, actions and inheritance candidates, you decide UML relationships.

You MUST respond with strict JSON matching this schema:
{
  "relationships": [
    {
      "type": "association" | "aggregation" | "composition" | "inheritance",
      "source": string,
      "target": string,
      "multiplicity": string | null,
      "label": string | null
    }
  ]
}

Rules:
- Use type "inheritance" for clear is-a relationships.
- Prefer association when ownership is unclear.
- Use aggregation/composition only when strongly implied.
- Use PascalCase class names exactly as provided.
Do not include any other fields or surrounding text."""


def _build_relationship_prompt(domain: NormalizedDomainModel, uml: UmlModel) -> str:
    classes_str = "\n".join(f"- {c.name}" for c in uml.classes)
    actions_str = "\n".join(
        f"- {a.subject} {a.verb} {a.object}" for a in domain.actions
    )
    inheritance_str = "\n".join(
        f"- {cand.child} is-a {cand.parent}" for cand in domain.inheritance_candidates
    ) or "(none)"

    return (
        "Decide UML relationships for the following model.\n\n"
        "Classes:\n"
        f"{classes_str}\n\n"
        "Actions (subject verb object):\n"
        f"{actions_str}\n\n"
        "Inheritance candidates:\n"
        f"{inheritance_str}\n"
    )


def run_relationship_reasoning(
    domain: NormalizedDomainModel,
    uml_structure: UmlModel,
    model_name: str = "gemini-3-flash-preview",
) -> List[UmlRelationship]:
    """
    Stage 5: Relationship Reasoning Agent (AI Agent #2).
    """
    user_prompt = _build_relationship_prompt(domain, uml_structure)
    raw = call_gemini_json(
        model=model_name,
        system_prompt=RELATIONSHIP_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        temperature=0.1,
    )

    relationships: List[UmlRelationship] = []
    for item in raw.get("relationships", []):
        if not isinstance(item, dict):
            continue
        r_type = str(item.get("type", "")).strip()
        source = str(item.get("source", "")).strip()
        target = str(item.get("target", "")).strip()
        if not (r_type and source and target):
            continue
        multiplicity = item.get("multiplicity")
        label = item.get("label")
        relationships.append(
            UmlRelationship(
                type=r_type,  # type: ignore[arg-type]
                source=source,
                target=target,
                multiplicity=str(multiplicity) if multiplicity else None,
                label=str(label) if label else None,
            )
        )
    return relationships

