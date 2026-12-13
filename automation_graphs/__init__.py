"""Declarative automation graphs: define, validate, and render workflows.

A small, dependency-free model for describing personal automations as
directed graphs (nodes + labelled edges) instead of burying the control
flow inside scheduler scripts. The same definition drives documentation
(Mermaid diagrams), validation, and — in the private system this showcase
is based on — health checks and run orchestration.
"""

from .graph import Edge, Graph, Node, ValidationError
from .mermaid import render_mermaid

__all__ = ["Edge", "Graph", "Node", "ValidationError", "render_mermaid"]
