from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

from ai_uml_gen.orchestrator import run_pipeline


def main(argv: Optional[list[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="AI-based UML generator: SRS → PlantUML (class diagram only)",
    )
    parser.add_argument(
        "input",
        type=str,
        help="Path to the SRS text file",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gemini-3-flash-preview",
        help="Gemini model name (default: gemini-3-flash-preview)",
    )
    parser.add_argument(
        "--debug-json",
        action="store_true",
        help="Print intermediate JSON structures to stdout",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        help="Optional path to write the PlantUML output (default: stdout)",
    )

    args = parser.parse_args(argv)
    input_path = Path(args.input)
    if not input_path.is_file():
        raise SystemExit(f"Input file not found: {input_path}")

    raw_text = input_path.read_text(encoding="utf-8")
    result = run_pipeline(raw_text, llm_model=args.model)

    if args.debug_json:
        import json

        print(json.dumps(result, indent=2))
    else:
        plantuml = result["plantuml"]
        if args.output:
            out_path = Path(args.output)
            out_path.write_text(plantuml, encoding="utf-8")
        else:
            print(plantuml)


if __name__ == "__main__":
    main()

