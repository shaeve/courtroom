"""Try models with a few real calls each before spending a whole debate on one.

    python scripts/check_model.py openrouter:z-ai/glm-5.3:free openrouter:<another model>

For each model: can it use a tool, and can it fill our hardest answer format (the judge's verdict)
in each of the two ways we can ask for it? At most 6 calls per model.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from debate.config import STRUCTURED_METHODS, get_llm  # noqa: E402
from debate.errors import explain  # noqa: E402
from debate.model_check import check_model  # noqa: E402


def main(specs: list[str]) -> int:
    if not specs:
        print(__doc__)
        return 1
    rows, problems = [], []
    for spec in specs:
        try:
            result = check_model(get_llm(spec))
        except Exception as exc:
            result = {"tools": False, "function_calling": False, "json_schema": False, "calls": 0,
                      "errors": [explain(exc)]}
        marks = ["yes" if result[k] else "NO" for k in ("tools", *STRUCTURED_METHODS)]
        rows.append(f"| {spec} | {' | '.join(marks)} | {result['calls']} |")
        problems += [f"- {spec}: {error}" for error in result["errors"]]
    print("| Model | Uses tools | function_calling | json_schema | Calls |\n|---|---|---|---|---|")
    print("\n".join(rows))
    if problems:
        print("\nProblems:\n" + "\n".join(problems))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
