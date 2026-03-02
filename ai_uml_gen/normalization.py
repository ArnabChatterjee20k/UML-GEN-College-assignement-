from __future__ import annotations

import re
from typing import Iterable, List, Set

from .models import ActionTriple, InheritanceCandidate, NormalizedDomainModel, SemanticModel


def _to_pascal_case(name: str) -> str:
    # Remove non-alphanumerics, split on space/underscore
    tokens = re.split(r"[\s_]+", name.strip())
    tokens = [re.sub(r"[^A-Za-z0-9]", "", t) for t in tokens if t]
    return "".join(t.capitalize() for t in tokens if t) or name.strip()


def _singularize(token: str) -> str:
    # Very light, deterministic heuristics
    if token.endswith("ies"):
        return token[:-3] + "y"
    if token.endswith("ses"):
        return token[:-2]
    if token.endswith("s") and len(token) > 3:
        return token[:-1]
    return token


def _normalize_name(name: str) -> str:
    singular = _singularize(name)
    return _to_pascal_case(singular)


def _dedup_preserve_order(items: Iterable[str]) -> List[str]:
    seen: Set[str] = set()
    result: List[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def normalize_domain(semantic: SemanticModel) -> NormalizedDomainModel:
    """
    Stage 3: Domain Normalization (deterministic).
    """
    actor_names = [_normalize_name(a) for a in semantic.actors]
    entity_names = [_normalize_name(e) for e in semantic.entities]

    # Also ensure action subjects/objects are normalized entities
    actions: List[ActionTriple] = []
    for a in semantic.actions:
        actions.append(
            ActionTriple(
                subject=_normalize_name(a.subject),
                verb=a.verb.lower().strip(),
                object=_normalize_name(a.object),
            )
        )

    inheritance_candidates: List[InheritanceCandidate] = []
    for cand in semantic.inheritance_candidates:
        inheritance_candidates.append(
            InheritanceCandidate(
                child=_normalize_name(cand.child),
                parent=_normalize_name(cand.parent),
            )
        )

    all_entities = _dedup_preserve_order(actor_names + entity_names)

    return NormalizedDomainModel(
        entities=all_entities,
        actors=_dedup_preserve_order(actor_names),
        actions=actions,
        inheritance_candidates=inheritance_candidates,
    )

