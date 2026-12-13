# AI Academic Automation

A personal automation system that keeps a university degree organised:
an AI agent as the central node, local workers for heavy lifting, and a
Git-synced knowledge base — with every workflow defined as a **graph**,
not buried inside scheduler scripts.

> **What this repository is.** A sanitised, public showcase of the
> architecture of a system I run privately every day. It contains the
> design, the workflow definitions, and a small executable model of the
> graph layer. It deliberately does **not** contain accounts, addresses,
> personal notes, course material, or credentials — see
> [Public vs. private](#public-vs-private).

## The problem

Studying a data-science degree generates a constant stream of small,
easy-to-miss obligations: a professor moves a deadline by email, a lab
session changes room on the course platform, a new set of slides appears
the night before an exam. Checking three inboxes, a calendar, and an LMS
by hand, several times a day, is exactly the kind of coordination work
that should be automated — but naive automation fails silently, and a
missed deadline is worse than no automation at all.

So the system is built around three ideas:

1. **One orchestrator.** A single agent owns context, decisions, and
   notifications. Everything else is a worker it delegates to.
2. **Workflows as graphs.** Each automation is a declarative graph —
   nodes aligned in a vertical column, arrows labelled with the payload
   that flows between steps, `__start__` / `__end__` sentinels in the
   style of LangGraph Studio. The graph *is* the specification: it drives
   the documentation, the health checks, and the review of changes.
3. **Fail loudly, notify once.** Workers report status back to the
   orchestrator; a watchdog turns silent failures into a single,
   actionable alert instead of a pile of logs nobody reads.

## Architecture

```mermaid
flowchart TD
    START(["__start__"])
    collect["Collect new messages & events<br/><small>agent</small>"]
    classify["Classify: deadline / change / noise<br/><small>agent</small>"]
    verify["Verify against course platform<br/><small>agent</small>"]
    update["Update calendar & notes<br/><small>agent</small>"]
    notify["Send summary notification<br/><small>agent</small>"]
    END(["__end__"])
    START -->|"scheduled tick"| collect
    collect -->|"new items"| classify
    classify -->|"yes: academic signal"| verify
    classify -->|"no: nothing relevant"| END
    verify -->|"confirmed facts"| update
    update -->|"changes applied"| notify
    notify -->|"summary delivered"| END
```

The diagram above is not hand-drawn: it is rendered from the graph
definition in [`automation_graphs/examples.py`](automation_graphs/examples.py)
by the code in this repository. The full design — components, data flow,
and the reasoning behind each decision — is in
[`docs/architecture.md`](docs/architecture.md).

### Components

| Component | Role |
| --- | --- |
| **Orchestrator agent** | Central node. Holds context, classifies incoming signals, decides what changes, reviews worker output, and is the only component that notifies the human. |
| **Academic radar** | Periodic graph (above) that watches academic email, the calendar, and the course platform, and turns deadlines/changes into calendar updates plus one summary notification. |
| **Knowledge base** | An Obsidian-style vault of atomic, linked notes, versioned and synced with Git. The agent reads and writes it; the human mostly consults it. |
| **Local workers** | Deterministic scripts on a personal machine for jobs that need local files or sessions: fetching course material, extracting text from documents, syncing the vault. Workers, not owners — they report back and hold no state of their own. |
| **Model workers** | Cheaper/faster models delegated bulk, low-reasoning work (e.g. distilling documents into draft notes), always reviewed by the orchestrator before anything is published. |
| **Health checks** | A watchdog graph that probes schedules and workers and alerts only when something is actually wrong. |

### Example graphs in this repo

- `academic-radar` — the monitoring loop shown above.
- `note-distillation` — weekly pipeline: fetch course material → extract
  text → distill into atomic notes → review → commit to the knowledge
  base, with a "needs another pass" loop back to the distiller.
- `health-check` — the watchdog that makes silent failures visible.

## Try the graph layer

Pure Python 3.10+, standard library only:

```bash
python examples/render_graphs.py        # print every graph as Mermaid
python -m unittest discover -s tests -v # run the test suite
```

Defining a workflow is just data:

```python
from automation_graphs import Graph, Node, render_mermaid

g = Graph(name="minimal")
g.add_node(Node("__start__", "__start__", owner="scheduler"))
g.add_node(Node("work", "Do the work", owner="agent"))
g.add_node(Node("__end__", "__end__", owner="scheduler"))
g.add_edge("__start__", "work", "scheduled tick")
g.add_edge("work", "__end__", "result")

print(render_mermaid(g))  # validates first, then renders
```

Validation is strict on purpose: duplicate ids, unknown endpoints,
unreachable nodes, and dead ends are all errors, because an automation
that silently never runs is worse than one that fails loudly.

## Design decisions

- **Graphs as specification, not (yet) as runtime.** The workflows run
  inside an existing agent/scheduler environment with its own connectors.
  Rebuilding that on a graph runtime would add hosting and glue code for
  no benefit today; the graph definitions still pay off as the single
  source of truth for documentation, review, and health checks. If a
  workflow ever needs real parallelism, human approval mid-run, or
  resumable state, that is the moment to adopt a graph runtime — the
  definitions here are already shaped for it.
- **One notifier.** Only the orchestrator talks to the human. Workers
  return structured results; the human gets one summary, not five logs.
- **Right model for the job.** Expensive reasoning is reserved for
  decisions and review; bulk extraction/distillation goes to cheaper
  model workers, and deterministic work goes to plain scripts. Model
  steps are the last resort, not the default.
- **Human in the loop where it matters.** Irreversible or external
  actions need explicit approval; routine, reversible updates (calendar
  entries, notes) are applied autonomously and reported afterwards.
- **Everything versioned.** Notes and workflow definitions live in Git,
  so every change the system makes to its own knowledge is auditable
  and reversible.

## Public vs. private

This repository is the *architecture*, published on purpose. The running
system is private, also on purpose:

| Public here | Private in the real deployment |
| --- | --- |
| Graph definitions and diagrams | Accounts, inboxes, calendars |
| Design docs and rationale | Personal notes and course material |
| Executable graph model + tests | Credentials, tokens, local paths |
| Sanitised example workflows | Notification channels and schedules |

Nothing here can act on anyone's data: there are no connectors, no
credentials, and no personal information — by construction, not by
redaction after the fact.

## Roadmap

- [ ] JSON/YAML serialisation for graph definitions (single source of
      truth shared by docs, diagrams, and health checks).
- [ ] A `diff` view for graph changes, so workflow edits review like code.
- [ ] Sanitised reference implementation of a local worker (document
      extraction → draft notes) with the review gate.
- [ ] Evaluate a graph runtime for the distillation pipeline if it grows
      parallel branches or mid-run approval.

## License

MIT — see [LICENSE](LICENSE).
