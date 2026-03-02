from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Literal


@dataclass
class RequirementDocument:
    raw_text: str
    cleaned_text: str
    segments: List[str]


@dataclass
class ActionTriple:
    subject: str
    verb: str
    object: str


@dataclass
class InheritanceCandidate:
    child: str
    parent: str


@dataclass
class SemanticModel:
    actors: List[str] = field(default_factory=list)
    entities: List[str] = field(default_factory=list)
    actions: List[ActionTriple] = field(default_factory=list)
    inheritance_candidates: List[InheritanceCandidate] = field(default_factory=list)


@dataclass
class NormalizedDomainModel:
    entities: List[str]
    actors: List[str]
    actions: List[ActionTriple]
    inheritance_candidates: List[InheritanceCandidate]


@dataclass
class UmlMethod:
    name: str
    visibility: Literal["+", "-", "#"] = "+"


@dataclass
class UmlAttribute:
    name: str
    type_hint: Optional[str] = None
    visibility: Literal["+", "-", "#"] = "+"


@dataclass
class UmlClass:
    name: str
    attributes: List[UmlAttribute] = field(default_factory=list)
    methods: List[UmlMethod] = field(default_factory=list)


RelationshipType = Literal["association", "aggregation", "composition", "inheritance"]


@dataclass
class UmlRelationship:
    type: RelationshipType
    source: str
    target: str
    multiplicity: Optional[str] = None
    label: Optional[str] = None


@dataclass
class UmlModel:
    classes: List[UmlClass]
    relationships: List[UmlRelationship]


@dataclass
class ValidationResult:
    validated_model: UmlModel
    issues: List[str] = field(default_factory=list)


@dataclass
class ConfidenceScores:
    scores: Dict[str, float]

