from __future__ import annotations

import re


def preprocess_text(raw: str) -> str:
    """
    Stage 0: strip simple headers/footers and normalize whitespace.

    This is intentionally conservative and deterministic.
    """
    # Normalize line endings
    text = raw.replace("\r\n", "\n").replace("\r", "\n")

    # Drop obvious page headers/footers like "Page X of Y"
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            lines.append("")
            continue
        if re.match(r"^page\s+\d+(\s+of\s+\d+)?$", stripped, flags=re.I):
            continue
        lines.append(line)

    text = "\n".join(lines)

    # Collapse multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Normalize internal whitespace
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()

