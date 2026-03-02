from __future__ import annotations

from typing import Dict, List, Set, Tuple

from .models import UmlModel, UmlRelationship, ValidationResult


def _index_classes(model: UmlModel) -> Set[str]:
    return {c.name for c in model.classes}


def _dedup_relationships(rels: List[UmlRelationship]) -> List[UmlRelationship]:
    seen: Set[Tuple[str, str, str, str]] = set()
    result: List[UmlRelationship] = []
    for r in rels:
        key = (r.type, r.source, r.target, r.multiplicity or "")
        if key in seen:
            continue
        seen.add(key)
        result.append(r)
    return result


def _detect_circular_inheritance(rels: List[UmlRelationship]) -> List[Tuple[str, str]]:
    # Returns problematic (child, parent) pairs participating in cycles
    graph: Dict[str, List[str]] = {}
    for r in rels:
        if r.type != "inheritance":
            continue
        graph.setdefault(r.source, []).append(r.target)

    visited: Set[str] = set()
    stack: Set[str] = set()
    cycles: List[Tuple[str, str]] = []

    def dfs(node: str) -> None:
        if node in stack:
            return
        stack.add(node)
        for parent in graph.get(node, []):
            if parent in stack:
                cycles.append((node, parent))
            elif parent not in visited:
                dfs(parent)
        stack.remove(node)
        visited.add(node)

    for node in list(graph.keys()):
        if node not in visited:
            dfs(node)
    return cycles


def validate_uml_model(model: UmlModel) -> ValidationResult:
    """
    Stage 6: UML Meta-Model Validation (deterministic).
    """
    issues: List[str] = []
    classes = _index_classes(model)

    # Filter out relationships that reference missing classes
    filtered_rels: List[UmlRelationship] = []
    for r in model.relationships:
        if r.source not in classes or r.target not in classes:
            issues.append(
                f"Dropped relationship {r.type} {r.source}->{r.target} "
                "because one of the classes does not exist."
            )
            continue
        filtered_rels.append(r)

    # Deduplicate
    filtered_rels = _dedup_relationships(filtered_rels)

    # Detect circular inheritance and drop those edges
    cycles = _detect_circular_inheritance(filtered_rels)
    if cycles:
        for child, parent in cycles:
            issues.append(f"Removed circular inheritance edge {child} -> {parent}")
        filtered_rels = [
            r
            for r in filtered_rels
            if not (r.type == "inheritance" and (r.source, r.target) in cycles)
        ]

    validated = UmlModel(classes=list(model.classes), relationships=filtered_rels)
    return ValidationResult(validated_model=validated, issues=issues)

