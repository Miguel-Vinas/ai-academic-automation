"""Render an automation graph as a Mermaid flowchart.

The output is intentionally a straight vertical column (``flowchart TD``)
with the payload of each transition written on its arrow, so the diagram
reads top-to-bottom like the run itself. Conditional ``"no"`` branches are
still plain edges; the label carries the meaning.
"""

from __future__ import annotations

import re

from .graph import END, START, Graph

_SAFE_ID = re.compile(r"[^0-9a-zA-Z_]")


def _mermaid_id(node_id: str) -> str:
    if node_id == START:
        return "START"
    if node_id == END:
        return "END"
    return _SAFE_ID.sub("_", node_id)


def _escape(text: str) -> str:
    return text.replace('"', "'").replace("|", "/")


def render_mermaid(graph: Graph) -> str:
    """Validate ``graph`` and return its Mermaid source."""
    graph.validate()

    lines = ["flowchart TD"]
    for node in graph.nodes:
        mid = _mermaid_id(node.id)
        if node.id in (START, END):
            lines.append(f'    {mid}(["{node.id}"])')
        else:
            label = _escape(f"{node.title}<br/><small>{node.owner}</small>")
            lines.append(f'    {mid}["{label}"]')

    for edge in graph.edges:
        source = _mermaid_id(edge.source)
        target = _mermaid_id(edge.target)
        if edge.label:
            lines.append(f'    {source} -->|"{_escape(edge.label)}"| {target}')
        else:
            lines.append(f"    {source} --> {target}")

    return "\n".join(lines) + "\n"
