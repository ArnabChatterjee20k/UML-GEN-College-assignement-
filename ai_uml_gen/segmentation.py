from __future__ import annotations

import re
from typing import List


SENTENCE_END_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9])")


def _split_paragraphs(text: str) -> List[str]:
    return [p.strip() for p in text.split("\n\n") if p.strip()]


def _is_bullet(line: str) -> bool:
    return bool(re.match(r"^(\*|-|\d+[\.\)])\s+", line.strip()))


def _split_bullets(paragraph: str) -> List[str]:
    lines = paragraph.splitlines()
    current = []
    segments: List[str] = []
    for line in lines:
        if _is_bullet(line):
            if current:
                segments.append(" ".join(current).strip())
                current = []
            current.append(re.sub(r"^(\*|-|\d+[\.\)])\s+", "", line.strip()))
        else:
            current.append(line.strip())
    if current:
        segments.append(" ".join(current).strip())
    return segments


def _split_sentences(chunk: str) -> List[str]:
    parts = SENTENCE_END_RE.split(chunk)
    return [p.strip() for p in parts if p.strip()]


def segment_requirements(cleaned_text: str) -> List[str]:
    """
    Stage 1: deterministically split into requirement-like units.
    """
    segments: List[str] = []
    for para in _split_paragraphs(cleaned_text):
        for bullet in _split_bullets(para):
            segments.extend(_split_sentences(bullet))
    return segments

