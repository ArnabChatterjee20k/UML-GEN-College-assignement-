AI UML Generator – SRS → PlantUML (Class Diagram)
=================================================

Built for my college assignment

This project implements a clean, mostly-deterministic, hybrid agentic workflow:

1. **Stage 0 – Preprocessing (code)**: clean raw SRS text.
2. **Stage 1 – Segmentation (code)**: split into requirement-like units.
3. **Stage 2 – Semantic Extraction (Gemini)**: extract actors, entities, actions, inheritance candidates.
4. **Stage 3 – Domain Normalization (code)**: normalize names, deduplicate, singularize.
5. **Stage 4 – UML Structure Builder (code)**: build classes and methods.
6. **Stage 5 – Relationship Reasoning (Gemini)**: decide association/aggregation/composition/inheritance.
7. **Stage 6 – Validation (code)**: graph-level sanity checks and cleanup.
8. **Stage 7 – Confidence Scoring (code)**: simple rule-based confidence per element.
9. **Stage 8 – PlantUML Generator (code)**: deterministic class-diagram PlantUML emitter.

Only **Stage 2** and **Stage 5** use an LLM (Gemini); all other stages are deterministic transformations.

Quick start
-----------

1. Install dependencies (inside a virtualenv if you like):

```bash
uv venv
souce .venv/bin/activate
uv sync
```

2. Set your Gemini API key:

```bash
export GEMINI_API_KEY="your api key"
```

3. Run the pipeline on an SRS text file:

```bash
python main.py path/to/srs.txt
```

or, via the console script:

```bash
ai-uml-gen path/to/srs.txt
```

This prints a `@startuml ... @enduml` class diagram to stdout.

