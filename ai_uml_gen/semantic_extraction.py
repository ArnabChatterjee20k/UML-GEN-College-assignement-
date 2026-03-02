from __future__ import annotations

from typing import List

from .gemini_client import call_gemini_json
from .models import ActionTriple, InheritanceCandidate, SemanticModel


SEMANTIC_SYSTEM_PROMPT = """You are an expert software analyst.
You extract domain primitives from Software Requirements Specifications.
You MUST respond with strict JSON matching this schema:
{
  "actors": string[],
  "entities": string[],
  "actions": { "subject": string, "verb": string, "object": string }[],
  "inheritance_candidates": { "child": string, "parent": string }[]
}
Do not include any extra fields or comments."""


def build_semantic_prompt(requirements: List[str]) -> str:
    joined_reqs = "\n".join(f"- {r}" for r in requirements)
    return (
        "Extract domain primitives from the following requirement sentences.\n\n"
        f"{joined_reqs}\n"
    )


def run_semantic_extraction(requirements: List[str], model_name: str = "gemini-3-flash-preview") -> SemanticModel:
    """
    Stage 2: Semantic Extraction Agent (AI Agent #1).
    """
    user_prompt = build_semantic_prompt(requirements)
    raw = call_gemini_json(
        model=model_name,
        system_prompt=SEMANTIC_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        temperature=0.1,
    )

    actors = [a.strip() for a in raw.get("actors", []) if isinstance(a, str)]
    entities = [e.strip() for e in raw.get("entities", []) if isinstance(e, str)]

    actions = []
    for a in raw.get("actions", []):
        if not isinstance(a, dict):
            continue
        subj = str(a.get("subject", "")).strip()
        verb = str(a.get("verb", "")).strip()
        obj = str(a.get("object", "")).strip()
        if subj and verb and obj:
            actions.append(ActionTriple(subject=subj, verb=verb, object=obj))

    inheritance_candidates = []
    for cand in raw.get("inheritance_candidates", []):
        if not isinstance(cand, dict):
            continue
        child = str(cand.get("child", "")).strip()
        parent = str(cand.get("parent", "")).strip()
        if child and parent:
            inheritance_candidates.append(
                InheritanceCandidate(child=child, parent=parent)
            )

    return SemanticModel(
        actors=actors,
        entities=entities,
        actions=actions,
        inheritance_candidates=inheritance_candidates,
    )

