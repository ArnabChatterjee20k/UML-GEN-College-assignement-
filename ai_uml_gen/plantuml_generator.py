from __future__ import annotations

from .models import UmlModel


def generate_plantuml(model: UmlModel) -> str:
    """
    Stage 8: Deterministic PlantUML generator for class diagrams.
    """
    lines = ["@startuml", ""]

    for cls in model.classes:
        lines.append(f"class {cls.name} {{")
        for attr in cls.attributes:
            if attr.type_hint:
                lines.append(f"  {attr.visibility}{attr.name}: {attr.type_hint}")
            else:
                lines.append(f"  {attr.visibility}{attr.name}")
        for method in cls.methods:
            lines.append(f"  {method.visibility}{method.name}()")
        lines.append("}")
        lines.append("")

    for rel in model.relationships:
        if rel.type == "inheritance":
            lines.append(f"{rel.source} --|> {rel.target}")
        else:
            mult = ""
            if rel.multiplicity:
                # naive split "A..B" across source/target
                if ".." in rel.multiplicity:
                    left, right = rel.multiplicity.split("..", 1)
                    mult = f' "{left.strip()}" -- "{right.strip()}" '
                else:
                    mult = f' "{rel.multiplicity}" -- '
            else:
                mult = " -- "

            label = f" : {rel.label}" if rel.label else ""
            lines.append(f"{rel.source}{mult}{rel.target}{label}")

    lines.append("")
    lines.append("@enduml")
    return "\n".join(lines)

