# Architecture

This document describes the design of a personal academic-automation
system: an AI agent as the central node, local and model workers around
it, and a Git-synced knowledge base. It is a sanitised description of a
system in daily private use; implementation details that would identify
accounts, machines, or people are intentionally omitted.

## Goals

1. **Never miss an academic obligation** because it arrived in the wrong
   inbox at the wrong time.
2. **One place to ask.** The human talks to one agent; the agent talks
   to everything else.
3. **Auditable automation.** Every workflow can be drawn, reviewed, and
   health-checked from a single declarative definition.
4. **Cheap by default.** Deterministic scripts first, small models for
   bulk work, strong reasoning only for decisions and review.

## System overview

```mermaid
flowchart TD
    human["Human"]
    agent["Orchestrator agent<br/><small>context · decisions · notifications</small>"]
    sources["Academic sources<br/><small>email · calendar · course platform</small>"]
    vault["Knowledge base<br/><small>atomic notes, synced via Git</small>"]
    local["Local workers<br/><small>files · documents · sync</small>"]
    models["Model workers<br/><small>bulk extraction & distillation</small>"]
    human <-->|"requests & summaries"| agent
    sources -->|"new messages & events"| agent
    agent <-->|"read / write notes"| vault
    agent -->|"delegated jobs"| local
    agent -->|"bulk tasks"| models
    local -->|"structured results"| agent
    models -->|"drafts for review"| agent
```

## Components

### Orchestrator agent

The central node and the only component with the full picture. It:

- runs the scheduled monitoring graphs (e.g. the academic radar),
- classifies incoming signals (deadline, change, noise) and verifies
  them against the authoritative source before acting,
- applies routine, reversible updates itself (calendar entries, notes)
  and reports them afterwards,
- delegates work it should not do itself — local-file jobs to local
  workers, bulk text work to model workers — and **reviews everything
  that comes back** before it is published or acted on,
- owns all notifications to the human: one summary, in one channel,
  only when there is something worth saying.

### Knowledge base ("second brain")

A vault of atomic, interlinked Markdown notes (one concept per note,
linked to subjects and to each other), versioned with Git. Properties
that matter for automation:

- **Plain text + Git** means the agent can read, write, diff, and roll
  back its own knowledge with ordinary tools.
- **Atomic notes with front-matter** (type, subject, dates) make the
  vault queryable: deadlines, subjects, and concepts are data, not prose.
- **Raw material is kept separate** from distilled notes and is never
  rewritten by automation; only derived notes are.

### Local workers

Small deterministic programs running on a personal machine, for the jobs
that genuinely need local state: downloading course material with an
existing session, extracting text from PDFs, syncing the vault. Rules:

- Workers are **stateless and replaceable**; the orchestrator owns the
  schedule, the state, and the decision of what runs.
- Workers return **structured results** (what changed, what failed),
  never free-form logs the human has to interpret.
- A worker that cannot run (machine off, session expired) is a health
  signal, not a silent skip.

### Model workers

Cheaper or specialised models used as a workforce for high-volume,
low-reasoning steps: classifying messages, extracting fields, distilling
documents into draft notes. Routing principles:

- Match the model to the step: classification and extraction do not need
  frontier reasoning; architecture and review do.
- Every model-worker output passes an orchestrator review gate before it
  touches the knowledge base or the calendar.
- Fallback chains: if a provider rate-limits or fails, the step retries
  on the next model instead of failing the whole run.

## Workflows as graphs

Each automation is defined once, as a directed graph:

- **Nodes** are steps, each labelled with its owner (`agent`,
  `local-worker`, `model-worker`, `scheduler`, `human`) so it is visible
  at a glance who does what.
- **Edges** are labelled with the payload that flows between steps
  (`new items`, `confirmed facts`, `draft notes`). Conditional branches
  read as `yes: …` / `no: …`.
- **`__start__` / `__end__`** sentinels, in the style of LangGraph
  Studio, make entry and exit explicit.
- Diagrams are **generated from the definition** (see
  `automation_graphs/` in this repository), so documentation cannot
  drift from the workflow it describes.

The three reference workflows:

1. **Academic radar** — collect → classify → verify → update → notify,
   with an early exit when nothing relevant arrived.
2. **Note distillation** — fetch → extract → distill → review →
   publish, with a review loop that sends weak drafts back for another
   pass instead of publishing them.
3. **Health check** — probe → assess → alert only on degradation, so
   silence means "healthy", not "nobody looked".

### Why not a graph runtime (yet)?

The workflows execute inside an agent/scheduler environment that already
provides connectors, scheduling, and notifications. Adopting a graph
runtime would mean self-hosting that machinery for no functional gain
today. The graph layer therefore acts as **specification**: source of
truth for diagrams, review, and health checks. The trigger to revisit
is concrete — a workflow needing parallel branches, mid-run human
approval, or resumable state — and the definitions are already shaped
to migrate.

## Reliability & safety

- **Verify before acting.** A deadline seen in an email is checked
  against the course platform before it becomes a calendar event.
- **Reversible by default.** Calendar and note changes are versioned or
  undoable; irreversible/external actions require explicit human
  approval.
- **Loud failure, single alert.** Health checks convert silent breakage
  (expired session, dead schedule, failing worker) into one actionable
  notification.
- **Least privilege.** Workers get the narrowest access their job needs;
  credentials live in the platform's secure storage, never in code,
  notes, or this repository.
- **No personal data in public artifacts.** Public diagrams and examples
  describe shapes of workflows, never their contents.

## What is intentionally not here

Connectors, account configuration, schedules, prompts, personal notes,
and course material. This repository documents *how the system is put
together* and provides the executable graph model; the deployment that
acts on real data stays private.
