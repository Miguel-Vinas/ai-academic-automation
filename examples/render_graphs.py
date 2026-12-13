"""Print the Mermaid diagram of every example automation graph.

Usage:
    python examples/render_graphs.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation_graphs import render_mermaid
from automation_graphs.examples import ALL_EXAMPLES


def main() -> None:
    for factory in ALL_EXAMPLES:
        graph = factory()
        print(f"## {graph.name}\n")
        print("```mermaid")
        print(render_mermaid(graph), end="")
        print("```\n")


if __name__ == "__main__":
    main()
