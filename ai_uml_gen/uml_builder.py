from __future__ import annotations

from typing import List

from .models import (
    ActionTriple,
    NormalizedDomainModel,
    UmlAttribute,
    UmlClass,
    UmlMethod,
    UmlModel,
    UmlRelationship,
)


def _method_name_from_action(action: ActionTriple) -> str:
    # e.g. "create" + "Account" -> "createAccount"
    obj = action.object
    if not obj:
        return action.verb
    return f"{action.verb}{obj}"


def build_uml_structure(domain: NormalizedDomainModel) -> UmlModel:
    """
    Stage 4: UML Structure Builder (deterministic).

    - Each entity -> class
    - Each action -> method on subject class
    """
    classes: List[UmlClass] = []
    class_index = {}

    for name in domain.entities:
        c = UmlClass(name=name, attributes=[], methods=[])
        classes.append(c)
        class_index[name] = c

    for action in domain.actions:
        subject_class = class_index.get(action.subject)
        if not subject_class:
            # If subject wasn't recognized as entity, materialize it as a class
            subject_class = UmlClass(name=action.subject, attributes=[], methods=[])
            classes.append(subject_class)
            class_index[action.subject] = subject_class

        method_name = _method_name_from_action(action)
        if all(m.name != method_name for m in subject_class.methods):
            subject_class.methods.append(UmlMethod(name=method_name))

    # Attributes could be inferred here (e.g. nouns used as objects), but we keep
    # it simple and leave attributes empty for now.

    relationships: List[UmlRelationship] = []

    # Inheritance candidates will be turned into relationships in the
    # relationship reasoning stage, not here.

    return UmlModel(classes=classes, relationships=relationships)

