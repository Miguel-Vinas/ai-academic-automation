"""Core graph model for declarative automations.

Design notes
------------
- A graph is *data*, not code: nodes declare who runs them (``owner``) and
  edges declare what payload flows between steps (``label``). That makes
  the workflow reviewable in a pull request and renderable as a diagram.
- Every graph has exactly one ``__start__`` and one ``__end__`` node,
  mirroring the convention popularised by LangGraph Studio.
- Validation is strict and boring on purpose: unknown endpoints, orphan
  nodes, duplicate ids, and unreachable nodes are all errors, because an
  automation that silently never runs is worse than one that fails loudly.
"""

from __future__ import annotations

from dataclasses import dataclass, field

START = "__start__"
END = "__end__"


class ValidationError(ValueError):
    """Raised when an automation graph is structurally invalid."""


@dataclass(frozen=True)
class Node:
    """One step in an automation.

    Attributes:
        id: Unique, stable identifier (used in diagrams and logs).
        title: Human-readable name shown in documentation.
        owner: Who executes the step, e.g. ``"agent"``, ``"local-worker"``,
            ``"scheduler"`` or ``"human"``.
        description: Optional one-line explanation of the step.
    """

    id: str
    title: str
    owner: str = "agent"
    description: str = ""


@dataclass(frozen=True)
class Edge:
    """A transition between two nodes.

    ``label`` names the payload handed from ``source`` to ``target``
    (for example ``"new messages"`` or ``"distilled notes"``). Conditional
    branches use labels such as ``"yes: changes found"`` / ``"no"``.
    """

    source: str
    target: str
    label: str = ""


@dataclass
class Graph:
    """A named automation workflow."""

    name: str
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)

    # -- construction helpers -------------------------------------------------
    def add_node(self, node: Node) -> Node:
        self.nodes.append(node)
        return node

    def add_edge(self, source: str, target: str, label: str = "") -> Edge:
        edge = Edge(source=source, target=target, label=label)
        self.edges.append(edge)
        return edge

    # -- queries ---------------------------------------------------------------
    @property
    def node_ids(self) -> set[str]:
        return {node.id for node in self.nodes}

    def successors(self, node_id: str) -> list[str]:
        return [e.target for e in self.edges if e.source == node_id]

    def reachable_from(self, start: str) -> set[str]:
        seen: set[str] = set()
        stack = [start]
        while stack:
            current = stack.pop()
            if current in seen:
                continue
            seen.add(current)
            stack.extend(self.successors(current))
        return seen

    # -- validation -------------------------------------------------------------
    def validate(self) -> None:
        """Raise :class:`ValidationError` if the graph is malformed."""
        ids = [node.id for node in self.nodes]
        duplicates = sorted({i for i in ids if ids.count(i) > 1})
        if duplicates:
            raise ValidationError(f"duplicate node ids: {duplicates}")

        for sentinel in (START, END):
            if sentinel not in self.node_ids:
                raise ValidationError(f"missing required node {sentinel!r}")

        for edge in self.edges:
            for endpoint in (edge.source, edge.target):
                if endpoint not in self.node_ids:
                    raise ValidationError(
                        f"edge {edge.source!r} -> {edge.target!r} "
                        f"references unknown node {endpoint!r}"
                    )
            if edge.source == END:
                raise ValidationError("__end__ must not have outgoing edges")
            if edge.target == START:
                raise ValidationError("__start__ must not have incoming edges")

        reachable = self.reachable_from(START)
        unreachable = sorted(self.node_ids - reachable)
        if unreachable:
            raise ValidationError(f"nodes unreachable from __start__: {unreachable}")
        if END not in reachable:
            raise ValidationError("__end__ is not reachable from __start__")

        # Every node except __end__ should lead somewhere; a dead end means
        # a run would stall without notifying anyone.
        for node in self.nodes:
            if node.id != END and not self.successors(node.id):
                raise ValidationError(f"node {node.id!r} is a dead end")
