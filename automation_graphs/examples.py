"""Example automation graphs, modelled on a real personal system.

These definitions are sanitised: they describe the *shape* of the
workflows (who does what, what data flows where) without any account,
address, path, or credential from the private deployment.
"""

from __future__ import annotations

from .graph import END, START, Graph, Node


def academic_radar() -> Graph:
    """Periodic check of academic inboxes, calendar, and course platform."""
    g = Graph(name="academic-radar")
    g.add_node(Node(START, START, owner="scheduler"))
    g.add_node(Node("collect", "Collect new messages & events", owner="agent"))
    g.add_node(Node("classify", "Classify: deadline / change / noise", owner="agent"))
    g.add_node(Node("verify", "Verify against course platform", owner="agent"))
    g.add_node(Node("update", "Update calendar & notes", owner="agent"))
    g.add_node(Node("notify", "Send summary notification", owner="agent"))
    g.add_node(Node(END, END, owner="scheduler"))

    g.add_edge(START, "collect", "scheduled tick")
    g.add_edge("collect", "classify", "new items")
    g.add_edge("classify", "verify", "yes: academic signal")
    g.add_edge("classify", END, "no: nothing relevant")
    g.add_edge("verify", "update", "confirmed facts")
    g.add_edge("update", "notify", "changes applied")
    g.add_edge("notify", END, "summary delivered")
    return g


def note_distillation() -> Graph:
    """Weekly pipeline that turns raw course material into linked notes."""
    g = Graph(name="note-distillation")
    g.add_node(Node(START, START, owner="scheduler"))
    g.add_node(Node("fetch", "Fetch new course material", owner="local-worker"))
    g.add_node(Node("extract", "Extract text from documents", owner="local-worker"))
    g.add_node(Node("distill", "Distill into atomic notes", owner="model-worker"))
    g.add_node(Node("review", "Review quality & links", owner="agent"))
    g.add_node(Node("publish", "Commit notes to knowledge base", owner="local-worker"))
    g.add_node(Node(END, END, owner="scheduler"))

    g.add_edge(START, "fetch", "weekly schedule / on demand")
    g.add_edge("fetch", "extract", "new documents")
    g.add_edge("extract", "distill", "plain text")
    g.add_edge("distill", "review", "draft notes")
    g.add_edge("review", "publish", "approved notes")
    g.add_edge("review", "distill", "no: needs another pass")
    g.add_edge("publish", END, "synced via Git")
    return g


def health_check() -> Graph:
    """Watchdog that makes silent automation failures visible."""
    g = Graph(name="health-check")
    g.add_node(Node(START, START, owner="scheduler"))
    g.add_node(Node("probe", "Probe workers & schedules", owner="agent"))
    g.add_node(Node("assess", "Assess: healthy / degraded / down", owner="agent"))
    g.add_node(Node("alert", "Alert the human", owner="agent"))
    g.add_node(Node(END, END, owner="scheduler"))

    g.add_edge(START, "probe", "scheduled tick")
    g.add_edge("probe", "assess", "status report")
    g.add_edge("assess", END, "yes: all healthy")
    g.add_edge("assess", "alert", "no: something is wrong")
    g.add_edge("alert", END, "alert delivered")
    return g


ALL_EXAMPLES = (academic_radar, note_distillation, health_check)
