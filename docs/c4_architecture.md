# Agentic Incident Intelligence — C4 Architecture

**Scope:** The continuous investigation engine (AII) described in the [Developer Guide](../etcs/Agentic_Incident_Intelligence_Developer_Guide.md) and governed by the [Coding Rules](../etcs/Agentic_Incident_Intelligence_Coding_Rules.md).
**Notation:** [C4 model](https://c4model.com/) — System Context, Container, Component and Code levels, plus supplementary deployment, dynamic and package-dependency views.
**Format:** Mermaid diagrams kept under version control beside the code.

This document is a companion view. It does not replace the Developer Guide or its three diagrams (folder/file calls, module responsibilities and the complete control-flow flowchart in Developer Guide §3). When this document and the Developer Guide disagree, the Developer Guide and Coding Rules are authoritative; record the discrepancy in [Section 9](#9-discrepancies-and-open-decisions) and fix both together.

## Contents

1. [Implementation status and reading guide](#1-implementation-status-and-reading-guide)
2. [Shared legend and terminology](#2-shared-legend-and-terminology)
3. [C4 Level 1 — System Context](#3-c4-level-1--system-context)
4. [C4 Level 2 — Containers](#4-c4-level-2--containers)
5. [C4 Level 3 — Components of the investigation daemon](#5-c4-level-3--components-of-the-investigation-daemon)
6. [C4 Level 4 — Code](#6-c4-level-4--code)
7. [Supplementary views](#7-supplementary-views)
8. [Architectural consistency checks](#8-architectural-consistency-checks)
9. [Discrepancies and open decisions](#9-discrepancies-and-open-decisions)
10. [Maintaining this document](#10-maintaining-this-document)

---

## 1. Implementation status and reading guide

### 1.1 Current state of the repository

At the time of writing, the repository contains documentation only. There is no `src/aii/` package, `pyproject.toml`, `tests/`, `evaluation/`, `deployment/` or CI workflow yet. Every element in this document is therefore **planned** unless explicitly marked otherwise, and every class or method name at Level 4 is a **proposed design**, not a description of existing code.

| Status | Meaning | How it appears in diagrams |
|---|---|---|
| **Implemented** | Exists in the repository and is exercised by tests | Solid border, no status tag. *No element currently has this status.* |
| **Planned** | Defined in the Developer Guide project structure and iteration tasks; not yet written | Default for all elements in this document; Level 4 classes carry the note "proposed" |
| **Conditional** | Built only if measured value justifies it (Developer Guide §2.1, §5) | Dashed border and the tag `conditional` |
| **Deferred** | Named in the guide as a possible later need with no current destination | Described in text only; not drawn as a container or component |

Update a status the moment the corresponding code merges with tests. Do not mark an element **Implemented** on the strength of a stub or fixture alone (Coding Rules §26, §28).

### 1.2 How the levels relate

| Level | Question it answers | Audience |
|---|---|---|
| 1 — System Context | Who and what does AII interact with? | Everyone, including non-developers |
| 2 — Containers | Which separately running processes and data stores make up AII, and where are the boundaries? | Developers, operators |
| 3 — Components | Which responsibilities live inside the investigation daemon, and how do they depend on each other? | Developers |
| 4 — Code | Which classes and protocols implement a component, and how are they wired? | Developers implementing or reviewing a component |
| Supplementary | How is it deployed, how does one incident flow, which imports are allowed? | Developers, operators, reviewers |

Each level zooms into exactly one element of the level above. Level 2 zooms into the AII system; Level 3 zooms into the investigation daemon container; each Level 4 diagram zooms into one or two Level 3 components.

---

## 2. Shared legend and terminology

### 2.1 Element types

| C4 type | Meaning in this project | Mermaid shape |
|---|---|---|
| Person | A human role (operator, responder) | Rounded stadium `([ ])` |
| Software System | AII as a whole, or an external system | Rectangle |
| External System | Something AII uses or is used by but does not own | Rectangle, grey |
| Container | A separately running process or a separately persisted data store | Rectangle (process) or cylinder (data store) |
| Component | A cohesive responsibility inside the daemon process, backed by one or more Python modules | Rectangle, light blue |
| Protocol / interface | A shared contract in `src/aii/interfaces.py` | Rectangle with `interface` tag; `<<Protocol>>` at Level 4 |
| Boundary | System, process, host or persistence boundary | Mermaid `subgraph` |

### 2.2 Relationship notation

| Arrow | Meaning |
|---|---|
| `A --> B` labelled | Runtime interaction: A calls, sends to or reads from B. The label states purpose and, where useful, the contract or protocol. |
| `A -.-> B` labelled | Optional or conditional interaction (for example, retrieval) |
| `A ==> B` labelled | Construction and injection by the composition root (`bootstrap.py`) |
| `A -.->` labelled "depends on" | Static import dependency on an abstraction (Level 3 static view and package view only) |
| Label prefixed with ✗ | Forbidden dependency (package view only) |

### 2.3 Consistent terminology

The same names are used at every level. Shared records and contracts follow Developer Guide §4.1 and Coding Rules §0.4.

| Term | Meaning | Defined in (planned) |
|---|---|---|
| Investigation daemon | The single long-running Python process started with `python -m aii` | `src/aii/__main__.py` |
| Incident source | Tells the engine that something needs investigating (alert feed, development file feed) | `IncidentSource` protocol; `src/aii/adapters/incident_source.py` |
| Evidence adapter | Supplies observations (metrics, logs, traces) for an accepted incident | `EvidenceAdapter` protocol; `src/aii/adapters/rcaeval.py`, `otel.py` |
| Model client | Talks to the configured LLM provider | `ModelClient` protocol; `src/aii/investigation/model_client.py` |
| Repository | Durable acceptance, cursors, claims, attempts and results | `Repository` protocol; `src/aii/storage/` |
| `SourceEvent`, `Incident`, `RunAttempt`, `EvidenceQuery`, `Evidence`, `ToolResult`, `ServiceCandidate`, `Hypothesis`, `Diagnosis`, `ServiceHealth` | Shared records | `src/aii/models.py` |
| Composition root | The one place that constructs concrete implementations and injects them | `src/aii/bootstrap.py` |

---

## 3. C4 Level 1 — System Context

**Title:** AII system context
**Scope:** The AII software system and every person or external system it interacts with.
**Description:** AII is a continuously running, read-only incident investigation engine. It polls incident sources, reads authorized telemetry, asks an LLM for bounded decisions and persists evidence-linked diagnoses. There is no user interface, public HTTP API or chatbot (Developer Guide §1.1).

```mermaid
flowchart TB
    OP(["Operator<br/>[Person]<br/>Deploys, configures and monitors the engine"])
    RC(["Incident responder or downstream consumer<br/>[Person or system]<br/>Reads committed diagnoses"])

    AII["Agentic Incident Intelligence (AII)<br/>[Software System]<br/>Continuously watches incident sources, runs bounded read-only investigations and saves structured, evidence-linked diagnoses"]

    SRC["Incident source<br/>[External System]<br/>Authorized alert/event feed; file-backed feed in development"]
    TEL["Telemetry evidence sources<br/>[External System]<br/>Recorded RCAEval cases; live OpenTelemetry Demo metrics, logs and traces"]
    LLM["LLM provider<br/>[External System]<br/>One configured tool-capable model API"]
    SUP["Process supervisor and external monitor<br/>[External System]<br/>Restarts the process; detects stale heartbeat and crash loops"]
    EVAL["Evaluation harness<br/>[Separate Software System]<br/>Holds private labels; scores diagnoses against reference baselines"]
    FC["OTel test controller<br/>[External System]<br/>Injects faults, resets the testbed and holds hidden ground truth"]

    OP -->|"Writes configuration, starts the service, reviews health and results"| AII
    SUP -->|"Starts, restarts after a crash and checks heartbeat of"| AII
    AII -->|"Polls new events from a committed cursor"| SRC
    AII -->|"Reads bounded, incident-scoped observations from"| TEL
    AII -->|"Sends bounded evidence context and receives typed decisions from"| LLM
    RC -->|"Reads committed diagnoses and evidence references from"| AII
    EVAL -->|"Invokes programmatically on recorded cases and reads committed results from"| AII
    FC -->|"Injects faults into the live application that produces"| TEL
    FC -->|"Causes alerts to appear in"| SRC

    classDef person fill:#08427b,color:#ffffff,stroke:#052e56
    classDef system fill:#1168bd,color:#ffffff,stroke:#0b4884
    classDef external fill:#999999,color:#ffffff,stroke:#6b6b6b
    class OP,RC person
    class AII system
    class SRC,TEL,LLM,SUP,EVAL,FC external
```

**Legend:** dark blue rounded = person; blue = the AII system; grey = external systems. Every arrow reads "source → verb phrase → target".

**How to read it:** AII initiates three outbound interactions — polling incident sources, reading telemetry and calling the LLM. People and supporting systems interact with AII through configuration, the supervisor and committed results, not through a user interface. There is deliberately **no arrow from AII to the evaluation harness or the test controller**: AII never reads private labels, fault manifests or fault controls (Developer Guide §1.4, §8.1). The test controller affects AII only indirectly, by changing the application whose telemetry and alerts AII observes.

| Element | Responsibility | Status |
|---|---|---|
| AII | The engine itself | Planned |
| Incident source | Announces work; supports replay or documents retention limits | Planned (development file feed first, live alert source in Iteration 06) |
| Telemetry evidence sources | Recorded RCAEval data and live OTel Demo telemetry | Planned |
| LLM provider | Configured model; provider not yet selected | Planned |
| Process supervisor and external monitor | Process restart and external stall detection | Planned; technology not selected |
| Evaluation harness | Private scoring; separate from runtime | Planned |
| OTel test controller | Faults and resets in the isolated testbed | Planned |

---

## 4. C4 Level 2 — Containers

**Title:** AII containers on a single host
**Scope:** Zooms into the AII software system. Shows the independently running process, the separately persisted data stores and the external systems they touch.
**Description:** AII is a **modular monolith**: one supervised Python process on one host, with SQLite and files on a persistent volume (Developer Guide §1.2, §4.6). Python packages such as `runtime/` or `investigation/` are **not** containers — they run inside the one daemon process and appear at Level 3.

```mermaid
flowchart TB
    OP(["Operator<br/>[Person]"])
    SUP["Process supervisor<br/>[External System]<br/>Restart policy and heartbeat checks"]

    subgraph AIIB["AII software system — single host, modular monolith"]
        direction TB
        subgraph PROCB["Process boundary"]
            DAEMON["Investigation daemon<br/>[Container: Python process, python -m aii]<br/>Intake, scheduling, investigation, verification, persistence coordination, health and maintenance"]
        end
        subgraph PERSB["Persistence boundary — persistent volume under var/"]
            DB[("Engine database<br/>[Container: SQLite file var/engine.sqlite]<br/>Source events, cursors, incidents, queued jobs, attempts, tool events, evidence references, diagnoses, usage")]
            SNAP[("Evidence snapshots<br/>[Container: files var/evidence_snapshots/]<br/>Bounded evidence actually used by reports")]
            HLTH[("Health and status records<br/>[Container: files var/health/]<br/>Heartbeat and structured service status")]
        end
        subgraph INPB["Read-only inputs"]
            CFG[("Configuration<br/>[Container: YAML in configs/ plus environment secrets]<br/>Non-secret settings and secret references")]
            REC[("Sanitized recorded evidence<br/>[Container: files data/evidence/]<br/>RCAEval cases readable by the engine")]
        end
    end

    subgraph EVALB["Evaluation boundary — never imported by the runtime"]
        EVALP["Evaluation runner<br/>[Container: separate Python process, evaluation/]<br/>Repetitions, scoring, audits, statistics"]
        PRIV[("Private evaluation data<br/>[Container: files data/private/]<br/>Labels, original-name mapping, fault manifests")]
    end

    SRC["Incident source<br/>[External System]"]
    OTEL["OTel telemetry backend<br/>[External System]<br/>Live metrics, logs and traces"]
    LLM["LLM provider<br/>[External System]"]

    OP -->|"Edits"| CFG
    OP -->|"Inspects results in"| DB
    SUP -->|"Starts and restarts"| DAEMON
    SUP -->|"Reads heartbeat from"| HLTH
    DAEMON -->|"Reads and validates at startup"| CFG
    DAEMON -->|"Short transactions: accept, claim, commit, reconcile (SQL)"| DB
    DAEMON -->|"Writes bounded snapshots to"| SNAP
    DAEMON -->|"Writes heartbeat and status to"| HLTH
    DAEMON -->|"Reads recorded evidence from (file I/O)"| REC
    DAEMON -->|"Polls events (source API or file)"| SRC
    DAEMON -->|"Queries bounded observations (backend query API)"| OTEL
    DAEMON -->|"Requests typed decisions (provider API over HTTPS)"| LLM
    EVALP -->|"Invokes engine programmatically; reads committed results from"| DB
    EVALP -->|"Reads labels from"| PRIV

    classDef person fill:#08427b,color:#ffffff,stroke:#052e56
    classDef container fill:#438dd5,color:#ffffff,stroke:#2e6295
    classDef external fill:#999999,color:#ffffff,stroke:#6b6b6b
    class OP person
    class DAEMON,DB,SNAP,HLTH,CFG,REC,EVALP,PRIV container
    class SUP,SRC,OTEL,LLM external
```

**Legend:** blue rectangle = running process container; blue cylinder = data store container; grey = external system; nested boxes = system, process, persistence and evaluation boundaries.

**How to read it:** There is exactly one running AII process. SQLite is an embedded library inside that process, but its file is a separate **persistence boundary** because it outlives the process and is what startup reconciles after a crash. The evaluation runner is a separate process in the same repository; it may read committed results, but no arrow points from the daemon into the evaluation boundary. Model and network calls never run inside a database transaction (Developer Guide §4.6).

| Container | Technology | Responsibility | Status |
|---|---|---|---|
| Investigation daemon | Python, `python -m aii`, container image from `deployment/Dockerfile` | All runtime behavior | Planned |
| Engine database | SQLite on persistent disk, migrations in `src/aii/storage/migrations/` | Durable work and results | Planned |
| Evidence snapshots | Files under `var/evidence_snapshots/` | Reproducibly addressable evidence | Planned |
| Health and status records | Files under `var/health/` | Machine-readable heartbeat/status for external monitoring | Planned |
| Configuration | YAML in `configs/`; secrets from the environment, never committed | Validated once at startup | Planned |
| Sanitized recorded evidence | Files under `data/evidence/` | RCAEval input without answer-bearing names | Planned |
| Evaluation runner | Python, `evaluation/` | Private-label scoring | Planned |
| Private evaluation data | Files under `data/private/` | Hidden truth; inaccessible to the daemon | Planned |

---

## 5. C4 Level 3 — Components of the investigation daemon

Level 3 zooms into the **investigation daemon** container. Components are grouped by responsibility, which does not always match one folder: for example, the scheduler and intake share `runtime/`, while verification is a separate responsibility inside `investigation/`.

Two views are provided so that runtime calls and static imports are not mixed:

- **5.1 Runtime interactions** — who calls whom while the service runs.
- **5.2 Static dependencies and injection** — who imports which abstraction, and how `bootstrap.py` wires concrete implementations.

### 5.1 Component diagram — runtime interactions

**Title:** Investigation daemon components — runtime interactions
**Scope:** Components inside the daemon process and the containers/external systems they touch.
**Description:** Matches the call structure of Developer Guide Diagram 1 at component granularity. Calls between application components and infrastructure go through the protocol named on the arrow.

```mermaid
flowchart TB
    subgraph DAEMONB["Investigation daemon — Python process"]
        direction TB

        subgraph RUNTIMEB["Service orchestration and runtime"]
            SVC["Engine service<br/>[Component: src/aii/service.py]<br/>Coordinates intake, scheduling, engine invocation, persistence and shutdown"]
            LIFE["Lifecycle<br/>[Component: src/aii/runtime/lifecycle.py]<br/>Startup reconciliation, shutdown drain"]
            INT["Intake<br/>[Component: src/aii/runtime/intake.py]<br/>Validate, normalize, deduplicate, quarantine, accept"]
            SCH["Scheduler<br/>[Component: src/aii/runtime/scheduler.py]<br/>Readiness, capacity, spend limits, atomic claims"]
            HLT["Health<br/>[Component: src/aii/runtime/health.py]<br/>Heartbeat, progress and pause/degraded signals"]
            MNT["Maintenance<br/>[Component: src/aii/runtime/maintenance.py]<br/>Bounded retention and disk checks"]
        end

        subgraph INVB["Investigation"]
            ENG["Investigation engine<br/>[Component: src/aii/investigation/engine.py, state.py]<br/>Hypotheses, evidence ledger, budgets, stopping"]
            VER["Verification<br/>[Component: src/aii/investigation/verification.py]<br/>Schema and citation-scope checks"]
            MOD["Model client<br/>[Component: src/aii/investigation/model_client.py, prompts/]<br/>Provider-specific requests and typed responses"]
        end

        subgraph DIAGB["Diagnostics"]
            DIA["Diagnostic tools and policy<br/>[Component: src/aii/diagnostics/tools.py, policy.py]<br/>Registered tool dispatch; scope and budget enforcement"]
            CALC["Diagnostic calculations<br/>[Component: src/aii/diagnostics/statistics.py, ranking.py, summaries.py]<br/>Deterministic, source-independent observations"]
        end

        RET["Retrieval — conditional<br/>[Component: src/aii/retrieval/]<br/>Eligible-text search and verified relationships"]

        subgraph INFRAB["Infrastructure implementations"]
            ISA["Incident-source adapter<br/>[Component: src/aii/adapters/incident_source.py]<br/>File feed and alert-source clients"]
            EVA["Evidence adapters<br/>[Component: src/aii/adapters/rcaeval.py, otel.py]<br/>Bounded reads; normalize service, time, provenance"]
            REPO["Storage<br/>[Component: src/aii/storage/repository.py, sqlite.py, migrations/]<br/>SQL, connections, transactions, row mapping"]
        end
    end

    DB[("Engine database<br/>[SQLite]")]
    FILES[("Evidence snapshots and health records<br/>[Files under var/]")]
    SRC["Incident source<br/>[External System]"]
    TEL["Telemetry evidence sources<br/>[External System]"]
    LLM["LLM provider<br/>[External System]"]

    SVC -->|"Startup reconcile and shutdown drain"| LIFE
    SVC -->|"Runs poll cycle"| INT
    INT -->|"poll(cursor, batch limit) via IncidentSource"| ISA
    INT -->|"Accept, quarantine or record duplicate via Repository"| REPO
    SVC -->|"Requests next eligible claim; receives RunAttempt"| SCH
    SCH -->|"Claim eligible job via Repository"| REPO
    SVC -->|"Investigate scoped context and budgets"| ENG
    ENG -->|"Request registered diagnostic operation"| DIA
    DIA -->|"Compute observations"| CALC
    DIA -->|"Bounded evidence read via EvidenceAdapter"| EVA
    DIA -.->|"Authorized optional search"| RET
    ENG -->|"Typed decision request via ModelClient"| MOD
    ENG -->|"Validate report and citations"| VER
    ENG -->|"Tool-event progress via injected recorder"| SVC
    SVC -->|"Progress records and final commit via Repository"| REPO
    SVC -->|"Release capacity after commit"| SCH
    LIFE -->|"Reconcile interrupted attempts via Repository"| REPO
    HLT -->|"Read progress, backlog, spend via Repository"| REPO
    MNT -->|"Bounded retention via Repository"| REPO

    ISA -->|"Polls"| SRC
    EVA -->|"Queries"| TEL
    MOD -->|"HTTPS"| LLM
    REPO -->|"SQL"| DB
    REPO -.->|"Snapshot files — owner open, see Section 9"| FILES
    HLT -.->|"Heartbeat and status files — owner open, see Section 9"| FILES

    classDef component fill:#85bbf0,color:#000000,stroke:#5d82a8
    classDef conditional fill:#ffffff,color:#000000,stroke:#5d82a8,stroke-dasharray:5 5
    classDef container fill:#438dd5,color:#ffffff,stroke:#2e6295
    classDef external fill:#999999,color:#ffffff,stroke:#6b6b6b
    class SVC,LIFE,INT,SCH,HLT,MNT,ENG,VER,MOD,DIA,CALC,ISA,EVA,REPO component
    class RET conditional
    class DB,FILES container
    class SRC,TEL,LLM external
```

**Legend:** light blue = component; dashed white = conditional component; blue cylinder = container; grey = external system; solid arrow = runtime call; dashed arrow = optional call, or a file write whose owning component is not yet decided.

**How to read it:** Follow one incident from top to bottom: intake polls the incident-source adapter and accepts work into storage; the service asks the scheduler for the next eligible claim, and the scheduler obtains it atomically from storage and returns it; the service invokes the investigation engine, which alternates diagnostic tools and model decisions, then verifies its report; the service commits the outcome and releases capacity. Only storage, the adapters and the model client reach the database and external systems. Files under `var/` (evidence snapshots and heartbeat/status records) are also written from inside the process; the guides do not yet assign an owner for those writes, so they are drawn dashed and tracked in [Section 9](#9-discrepancies-and-open-decisions). The investigation engine never touches SQLite directly — tool events reach storage through a recorder injected by the service (Developer Guide §3.1).

**Claim handoff direction:** Developer Guide Diagram 1 draws edge 1.06 as "scheduler → service: dispatch claimed attempt". That arrow is a runtime handoff, not an import: the claimed attempt is the **returned value** of the service's request to the scheduler, in the same way Developer Guide §3.2 describes the storage-to-scheduler arrow. The runtime package never imports `service.py`, so no cycle exists (see the package view in [Section 7.1](#71-package-dependency-diagram)).

| Component | Responsibility (Developer Guide §2.2) | Kept elsewhere | Status |
|---|---|---|---|
| Engine service | Coordinate one execution, persistence and capacity release | Numerical algorithms, provider-specific code | Planned |
| Lifecycle | Startup validation/reconciliation, shutdown drain | Diagnosis decisions | Planned |
| Intake | Receive new work durably | Evidence access, model reasoning | Planned |
| Scheduler | Decide when work runs | Which hypothesis is strongest | Planned |
| Health, Maintenance | Service-wide signals and bounded cleanup | Per-incident inference | Planned |
| Investigation engine | Choose checks, maintain ledger, stop or abstain | Process supervision, SQL | Planned |
| Verification | Structural report and citation checks | Semantic causal judgement (evaluation) | Planned |
| Model client | Provider-specific request/response | Tool authorization, budgets | Planned |
| Diagnostic tools and policy | Authorize and dispatch registered tools | Source-specific I/O, causal interpretation | Planned |
| Diagnostic calculations | Deterministic statistics, ranking, summaries | Source-specific I/O | Planned |
| Incident-source adapter | Poll events with cursor semantics | Root-cause decisions | Planned |
| Evidence adapters | Read and normalize telemetry | Scoring, diagnosis | Planned |
| Storage | Persist state and enforce invariants | Model decisions, fault injection | Planned |
| Retrieval | Policy-controlled search, only via diagnostics | Bypassing authorization | Conditional |

### 5.2 Component diagram — static dependencies and injection

**Title:** Investigation daemon components — static dependencies and composition
**Scope:** Import dependencies on shared contracts and the construction/injection performed by the composition root.
**Description:** Application components depend on protocols in `interfaces.py` and records in `models.py`. Infrastructure components implement those protocols. Only `bootstrap.py` imports concrete infrastructure classes and connects them (Coding Rules §4, §30.4).

```mermaid
flowchart TB
    MAIN["Entrypoint<br/>[Component: src/aii/__main__.py]<br/>Starts the daemon; no command parser"]
    BOOT["Composition root<br/>[Component: src/aii/bootstrap.py]<br/>Constructs concrete implementations and injects them"]
    CONF["Settings<br/>[Component: src/aii/config.py]<br/>Parse and validate configuration once"]

    subgraph SHARED["Shared contracts — no dependency on any component"]
        IFACE["Protocols<br/>[interfaces.py]<br/>IncidentSource, EvidenceAdapter, ModelClient, Repository"]
        MODELS["Shared records<br/>[models.py]<br/>SourceEvent, Incident, RunAttempt, Evidence, ToolResult, Diagnosis, ..."]
    end

    subgraph APP["Application components — depend on abstractions"]
        SVC["Engine service"]
        RT["Runtime: intake, scheduler, lifecycle, health, maintenance"]
        ENG["Investigation engine and verification"]
        DIA["Diagnostic tools, policy and calculations"]
    end

    subgraph INFRA["Infrastructure implementations — implement protocols"]
        ISA["Incident-source adapter"]
        EVA["Evidence adapters: RCAEval, OTel"]
        MOD["Model client"]
        REPO["Storage: SQLite repository"]
    end

    RET["Retrieval — conditional"]

    MAIN -->|"Starts"| BOOT
    BOOT -->|"Reads validated settings from"| CONF
    BOOT ==>|"Constructs from configuration"| INFRA
    BOOT ==>|"Constructs and injects protocol instances into"| APP
    BOOT -.->|"Constructs only when enabled"| RET

    IFACE -.->|"depends on"| MODELS
    APP -.->|"depends on"| IFACE
    APP -.->|"depends on"| MODELS
    INFRA -->|"implements"| IFACE
    INFRA -.->|"depends on"| MODELS
    RET -.->|"depends on"| MODELS
    SVC -.->|"depends on"| ENG
    SVC -.->|"depends on"| RT
    ENG -.->|"depends on concrete collaborator, injected"| DIA

    classDef component fill:#85bbf0,color:#000000,stroke:#5d82a8
    classDef shared fill:#f5f0c8,color:#000000,stroke:#a89b3c
    classDef conditional fill:#ffffff,color:#000000,stroke:#5d82a8,stroke-dasharray:5 5
    class MAIN,BOOT,CONF,SVC,RT,ENG,DIA,ISA,EVA,MOD,REPO component
    class IFACE,MODELS shared
    class RET conditional
```

**Legend:** thick arrow = construction and injection by the composition root; solid "implements" arrow = protocol conformance; dashed "depends on" arrow = static import; yellow = shared contracts.

**How to read it:** Read the thick arrows as "who creates what" and the dashed arrows as "who imports what". Application components import only shared contracts (and, for the service and engine, their direct collaborators). Infrastructure components implement protocols and are never imported by application code. Swapping SQLite for another store, or RCAEval for OTel, changes the composition root and the infrastructure component only. Retrieval stays optional: when disabled it is not constructed, and diagnostics has no registered retrieval tool.

**Static dependency vs runtime interaction:** At runtime the scheduler calls storage (Diagram 5.1). Statically, the scheduler depends only on the `Repository` protocol; it has no import of `storage/`. The investigation engine depends on the diagnostics dispatcher as an injected concrete collaborator because the Developer Guide defines no tool protocol; add one only if a second implementation or isolated testing requires it (Coding Rules §30.4).

---

## 6. C4 Level 4 — Code

Level 4 is split per component group to avoid one oversized class diagram. **Every class, protocol, method and field below is a proposed design** derived from the Developer Guide contracts (§4.1, §4.2) and suggested class names (§2.2: `IncidentIntake`, `InvestigationScheduler`, `RunLifecycle`, `InvestigationEngine`, `EngineService`). Names not given in the guide are marked "(name proposed)" in the explanation tables. Rename freely during implementation, then update this section.

**Shared Level 4 legend (Mermaid class-diagram arrows):**

| Arrow | UML meaning | Use in this project |
|---|---|---|
| `<\|..` | Realization | A concrete class satisfies a `Protocol` structurally (no inheritance required) |
| `<\|--` | Inheritance | Not planned; Python protocols are structural |
| `*--` | Composition | Owner creates and controls the part's lifecycle |
| `o--` | Aggregation via injection | Collaborator injected through the constructor; owned by the composition root |
| `-->` | Association | Holds a reference or passes the type across a method boundary |
| `..>` | Dependency | Uses the type within a method call only |

### 6.1 Shared contracts (`models.py`, `interfaces.py`)

**Scope:** The four cross-component protocols and the records they exchange. Record fields follow Developer Guide §4.1 and are abbreviated.

```mermaid
classDiagram
    direction LR

    class IncidentSource {
        <<Protocol>>
        +source_id: str
        +poll(cursor, batch_limit) SourceBatch
    }
    class EvidenceAdapter {
        <<Protocol>>
        +capabilities(incident) SourceCapabilities
        +read(query: EvidenceQuery) EvidenceRead
    }
    class ModelClient {
        <<Protocol>>
        +request_decision(context, tool_schemas, deadline) ModelDecision
    }
    class Repository {
        <<Protocol>>
        +accept_events(events, progress) AcceptanceResult
        +claim_next_job(limits) RunAttempt
        +record_tool_event(attempt, event) None
        +commit_outcome(attempt, outcome) None
        +reconcile_abandoned_attempts() int
    }

    class SourceEvent {
        +source_id
        +event_id
        +observed_at
        +cursor
        +payload
    }
    class Incident {
        +incident_id
        +trigger
        +service_ids
        +evidence_window
        +modalities
    }
    class RunAttempt {
        +attempt_id
        +claim_token
        +config_hash
        +state
        +limits
    }
    class EvidenceQuery {
        +incident_id
        +services
        +time_window
        +limits
    }
    class Evidence {
        +evidence_id
        +incident_id
        +service
        +modality
        +time
        +source_pointer
        +snapshot_version
    }
    class ToolResult {
        +status
        +observations
        +evidence_ids
        +coverage
        +truncated
    }
    class Diagnosis {
        +candidates
        +cause
        +claims
        +limitations
        +next_checks
    }

    IncidentSource ..> SourceEvent : returns
    EvidenceAdapter ..> EvidenceQuery : accepts
    EvidenceAdapter ..> Evidence : returns observations as
    ToolResult --> Evidence : references by ID
    Repository ..> Incident : persists
    Repository ..> RunAttempt : claims
    Repository ..> Diagnosis : persists
    RunAttempt --> Incident : for
```

**How to read it:** Protocols (top) are what application components import. Records (bottom) are plain validated data with no behavior beyond validation. `Repository` method names summarize the guide's contract — event acceptance, cursor storage, claims, attempt/result persistence and recovery queries — and are proposals. Evidence adapters return observations and provenance (`Evidence` plus an explicit `ok`, `empty`, `unavailable` or error status); diagnostics then builds the `ToolResult` the investigation engine sees, matching Developer Guide Diagram 1 edges 1.10 and 1.13. `SourceBatch`, `SourceCapabilities`, `EvidenceRead`, `ModelDecision` and `AcceptanceResult` are proposed helper records; add them to `models.py` only when a boundary needs them. Neither file imports any component package.

### 6.2 Storage (`storage/`)

**Scope:** How the SQLite implementation satisfies `Repository` while keeping SQL and connections private.

```mermaid
classDiagram
    direction LR

    class Repository {
        <<Protocol>>
        +accept_events(events, progress) AcceptanceResult
        +claim_next_job(limits) RunAttempt
        +record_tool_event(attempt, event) None
        +commit_outcome(attempt, outcome) None
        +reconcile_abandoned_attempts() int
    }
    class SqliteRepository {
        -_database: SqliteDatabase
        +accept_events(events, progress) AcceptanceResult
        +claim_next_job(limits) RunAttempt
        +record_tool_event(attempt, event) None
        +commit_outcome(attempt, outcome) None
        +reconcile_abandoned_attempts() int
    }
    class SqliteDatabase {
        -_path: Path
        +transaction() ContextManager
        +apply_migrations(migrations_dir) None
        +close() None
    }
    class Migrations {
        <<SQL files>>
        +file 001_initial.sql
    }

    Repository <|.. SqliteRepository : implements
    SqliteRepository o-- SqliteDatabase : injected
    SqliteDatabase ..> Migrations : applies at startup
```

| Class | File | Notes |
|---|---|---|
| `SqliteRepository` (name proposed) | `storage/repository.py` | Row-to-model translation, bound-parameter SQL, conditional writes that reject stale attempt tokens |
| `SqliteDatabase` (name proposed) | `storage/sqlite.py` | Connection ownership, bounded lock waits, explicit transactions, migration application |
| Migrations | `storage/migrations/` | Versioned; create `var/engine.sqlite`; never edited in place once deployed |

**How to read it:** Callers see only `Repository`. The split between `repository.py` and `sqlite.py` is a proposal — see [Section 9](#9-discrepancies-and-open-decisions).

### 6.3 Runtime and service orchestration (`service.py`, `runtime/`)

**Scope:** The long-running coordination classes and the abstractions they depend on.

```mermaid
classDiagram
    direction TB

    class EngineService {
        -_intake: IncidentIntake
        -_scheduler: InvestigationScheduler
        -_lifecycle: RunLifecycle
        -_engine: InvestigationEngine
        -_repository: Repository
        +run_forever() None
        +request_shutdown() None
        -_execute(attempt: RunAttempt) None
    }
    class IncidentIntake {
        -_source: IncidentSource
        -_repository: Repository
        +poll_once() IntakeResult
    }
    class InvestigationScheduler {
        -_repository: Repository
        +next_claim() RunAttempt
        +release(attempt: RunAttempt) None
    }
    class RunLifecycle {
        -_repository: Repository
        +start() None
        +drain(deadline) None
    }
    class ServiceHealthReporter {
        -_repository: Repository
        +publish() ServiceHealth
    }
    class RetentionMaintenance {
        -_repository: Repository
        +run_bounded_batch() None
    }
    class IncidentSource {
        <<Protocol>>
    }
    class Repository {
        <<Protocol>>
    }
    class InvestigationEngine {
        +investigate(context, recorder) Diagnosis
    }

    EngineService o-- IncidentIntake : injected
    EngineService o-- InvestigationScheduler : injected
    EngineService o-- RunLifecycle : injected
    EngineService o-- InvestigationEngine : injected
    EngineService o-- Repository : injected
    IncidentIntake o-- IncidentSource : injected
    IncidentIntake o-- Repository : injected
    InvestigationScheduler o-- Repository : injected
    RunLifecycle o-- Repository : injected
    ServiceHealthReporter o-- Repository : injected
    RetentionMaintenance o-- Repository : injected
```

| Class | File | Guide name or proposed |
|---|---|---|
| `EngineService` | `service.py` | Guide §2.2 |
| `IncidentIntake` | `runtime/intake.py` | Guide §2.2 |
| `InvestigationScheduler` | `runtime/scheduler.py` | Guide §2.2 |
| `RunLifecycle` | `runtime/lifecycle.py` | Guide §2.2 |
| `ServiceHealthReporter` | `runtime/health.py` | Name proposed |
| `RetentionMaintenance` | `runtime/maintenance.py` | Name proposed |

**How to read it:** Every runtime class receives `Repository` (and intake receives `IncidentSource`) through its constructor. None imports `storage/` or `adapters/`. `EngineService` coordinates; it does not rank, reason or run SQL. Per-incident state is never stored on these service-wide objects (Coding Rules §5).

### 6.4 Investigation (`investigation/`)

**Scope:** The bounded investigation loop, its per-run state and its two outbound abstractions.

```mermaid
classDiagram
    direction LR

    class InvestigationEngine {
        -_model_client: ModelClient
        -_tools: DiagnosticTools
        -_verifier: ReportVerifier
        +investigate(context, recorder) Diagnosis
    }
    class InvestigationState {
        +hypotheses
        +evidence_ledger
        +tool_history
        +remaining_budgets
        +record(result: ToolResult) None
    }
    class ReportVerifier {
        +verify(report, state) VerificationResult
    }
    class ModelClient {
        <<Protocol>>
        +request_decision(context, tool_schemas, deadline) ModelDecision
    }
    class ProviderModelClient {
        -_settings
        +request_decision(context, tool_schemas, deadline) ModelDecision
    }
    class ProgressRecorder {
        <<Protocol>>
        +record_tool_event(event) None
    }
    class DiagnosticTools {
        +execute(request, state) ToolResult
    }

    InvestigationEngine o-- ModelClient : injected
    InvestigationEngine o-- DiagnosticTools : injected
    InvestigationEngine o-- ReportVerifier : injected
    InvestigationEngine *-- InvestigationState : creates one per run
    InvestigationEngine ..> ProgressRecorder : receives per run
    ModelClient <|.. ProviderModelClient : implements
    ReportVerifier ..> InvestigationState : checks citations against
```

| Class | File | Guide name or proposed |
|---|---|---|
| `InvestigationEngine` | `investigation/engine.py` | Guide §2.2 |
| `InvestigationState` | `investigation/state.py` | Name proposed |
| `ReportVerifier` | `investigation/verification.py` | Name proposed |
| `ProviderModelClient` | `investigation/model_client.py` | Name proposed; the only place provider SDK types appear |
| `ProgressRecorder` | `interfaces.py` (proposed addition) | Guide §3.1 describes the role but names no type |

**How to read it:** The engine creates a fresh `InvestigationState` for each run, so concurrent investigations never share mutable state. It talks to the LLM only through `ModelClient`, and persists progress only through the `ProgressRecorder` passed in by the service — it has no import of `storage/`. Verification checks that every cited evidence ID was actually observed in the run's ledger.

### 6.5 Diagnostics and evidence adapters (`diagnostics/`, `adapters/`, `retrieval/`)

**Scope:** Tool dispatch, policy, calculations and the adapter implementations behind the source protocols.

```mermaid
classDiagram
    direction LR

    class DiagnosticTools {
        -_policy: ToolPolicy
        -_evidence: EvidenceAdapter
        +execute(request, state) ToolResult
        +rank_service_candidates(query) ToolResult
        +summarize_service_metrics(query) ToolResult
        +get_change_points(query) ToolResult
        +get_evidence_artifact(evidence_id) ToolResult
    }
    class ToolPolicy {
        +authorize(request, scope, budgets) None
    }
    class ServiceRanker {
        +rank(observations) list~ServiceCandidate~
    }
    class MetricStatistics {
        +change_points(series) list
    }
    class EvidenceSummarizer {
        +summarize(observations, limits) ToolResult
    }
    class EvidenceAdapter {
        <<Protocol>>
        +capabilities(incident) SourceCapabilities
        +read(query: EvidenceQuery) EvidenceRead
    }
    class RcaEvalEvidenceAdapter {
        +capabilities(incident) SourceCapabilities
        +read(query: EvidenceQuery) EvidenceRead
    }
    class OtelEvidenceAdapter {
        +capabilities(incident) SourceCapabilities
        +read(query: EvidenceQuery) EvidenceRead
    }
    class IncidentSource {
        <<Protocol>>
        +poll(cursor, batch_limit) SourceBatch
    }
    class FileIncidentSource {
        +poll(cursor, batch_limit) SourceBatch
    }
    class AlertIncidentSource {
        +poll(cursor, batch_limit) SourceBatch
    }
    class DocumentSearch {
        <<conditional>>
        +search(query) ToolResult
    }

    DiagnosticTools o-- ToolPolicy : injected
    DiagnosticTools o-- EvidenceAdapter : injected
    DiagnosticTools ..> ServiceRanker : uses
    DiagnosticTools ..> MetricStatistics : uses
    DiagnosticTools ..> EvidenceSummarizer : uses
    DiagnosticTools ..> DocumentSearch : optional registered tool
    EvidenceAdapter <|.. RcaEvalEvidenceAdapter : implements
    EvidenceAdapter <|.. OtelEvidenceAdapter : implements
    IncidentSource <|.. FileIncidentSource : implements
    IncidentSource <|.. AlertIncidentSource : implements
```

| Class | File | Guide name or proposed |
|---|---|---|
| `DiagnosticTools` | `diagnostics/tools.py` | Name proposed; tool names from Guide §4.2 |
| `ToolPolicy` | `diagnostics/policy.py` | Name proposed |
| `ServiceRanker`, `MetricStatistics`, `EvidenceSummarizer` | `ranking.py`, `statistics.py`, `summaries.py` | Names proposed |
| `RcaEvalEvidenceAdapter`, `OtelEvidenceAdapter` | `adapters/rcaeval.py`, `adapters/otel.py` | Names proposed |
| `FileIncidentSource`, `AlertIncidentSource` | `adapters/incident_source.py` | Names proposed |
| `DocumentSearch` | `retrieval/search.py` | Conditional; name proposed |

**How to read it:** All tool calls enter through `DiagnosticTools`, which authorizes them with `ToolPolicy` before any read. The dispatcher holds **one** configured `EvidenceAdapter`; RCAEval and OTel are configured alternatives chosen by the composition root, never automatic fallbacks for each other (Coding Rules §12). Calculations never perform source I/O. Retrieval is reachable only as a registered, policy-controlled tool.

### 6.6 Composition root (`bootstrap.py`)

**Scope:** How concrete implementations are constructed once and injected.

```mermaid
classDiagram
    direction LR

    class EngineComposition {
        +build(settings: Settings) EngineService
    }
    class Settings {
        +load_and_validate() Settings
    }
    class SqliteRepository
    class RcaEvalEvidenceAdapter
    class OtelEvidenceAdapter
    class FileIncidentSource
    class ProviderModelClient
    class DiagnosticTools
    class InvestigationEngine
    class EngineService

    EngineComposition ..> Settings : reads
    EngineComposition ..> SqliteRepository : constructs
    EngineComposition ..> RcaEvalEvidenceAdapter : constructs when configured
    EngineComposition ..> OtelEvidenceAdapter : constructs when configured
    EngineComposition ..> FileIncidentSource : constructs when configured
    EngineComposition ..> ProviderModelClient : constructs
    EngineComposition ..> DiagnosticTools : constructs with adapter
    EngineComposition ..> InvestigationEngine : constructs with model client and tools
    EngineComposition ..> EngineService : constructs with runtime and repository
```

**How to read it:** `EngineComposition` (name proposed; Coding Rules §4 calls it "a composition class") is the only class that names concrete infrastructure types. It chooses implementations from validated settings — never from model output — and returns a fully wired `EngineService` to `__main__.py`. Imports perform no I/O; connections open during explicit startup.

---

## 7. Supplementary views

These views sit outside the four core C4 levels. The detailed decision logic — startup, admission, readiness waits, abstention, failure, FATAL and restart — is **not** duplicated here; it is owned by **Developer Guide §3.3, Diagram 3 (complete control flow, checks and outcomes)**.

### 7.1 Package dependency diagram

**Title:** Allowed and forbidden Python package dependencies
**Scope:** Packages under `src/aii/`, plus `evaluation/` and `testbed/`.
**Description:** Encodes Coding Rules §4 and §30. The allowed graph is what an Import Linter (or equivalent) configuration should permit once two or more component packages exist. That configuration does not exist yet.

#### Allowed dependencies

```mermaid
flowchart TB
    MAIN["aii.__main__"]
    BOOT["aii.bootstrap"]
    CONF["aii.config"]
    SVC["aii.service"]
    RT["aii.runtime"]
    INV["aii.investigation"]
    DIA["aii.diagnostics"]
    RET["aii.retrieval — conditional"]
    ADP["aii.adapters"]
    STO["aii.storage"]
    IFC["aii.interfaces"]
    MOD["aii.models"]
    EVAL["evaluation — outside runtime"]

    MAIN -->|"allowed"| BOOT
    MAIN -->|"allowed"| CONF
    BOOT -->|"allowed: wires everything"| SVC
    BOOT -->|"allowed"| RT
    BOOT -->|"allowed"| INV
    BOOT -->|"allowed"| DIA
    BOOT -->|"allowed"| ADP
    BOOT -->|"allowed"| STO
    BOOT -.->|"allowed when enabled"| RET
    BOOT -->|"allowed"| CONF
    SVC -->|"allowed"| RT
    SVC -->|"allowed"| INV
    SVC -->|"allowed"| IFC
    RT -->|"allowed"| IFC
    INV -->|"allowed: injected tool dispatcher"| DIA
    INV -->|"allowed"| IFC
    DIA -->|"allowed"| IFC
    DIA -.->|"allowed: registered tool"| RET
    ADP -->|"allowed: implements"| IFC
    STO -->|"allowed: implements"| IFC
    RET -->|"allowed"| MOD
    IFC -->|"allowed"| MOD
    EVAL -->|"allowed: public engine API and models"| MOD

    classDef pkg fill:#85bbf0,color:#000000,stroke:#5d82a8
    classDef shared fill:#f5f0c8,color:#000000,stroke:#a89b3c
    classDef outside fill:#999999,color:#ffffff,stroke:#6b6b6b
    classDef conditional fill:#ffffff,color:#000000,stroke:#5d82a8,stroke-dasharray:5 5
    class MAIN,BOOT,CONF,SVC,RT,INV,DIA,ADP,STO pkg
    class IFC,MOD shared
    class EVAL outside
    class RET conditional
```

Every package except `aii.models` may also import `aii.models`; those arrows are omitted for readability.

#### Forbidden dependencies

```mermaid
flowchart LR
    MOD["aii.models"]
    IFC["aii.interfaces"]
    INV["aii.investigation"]
    RT["aii.runtime and aii.service"]
    ADP["aii.adapters"]
    DIA["aii.diagnostics"]
    STO["aii.storage"]
    ANY["any aii package"]
    CONCRETE["aii.adapters, aii.storage, aii.runtime, aii.investigation"]
    EVAL["evaluation, testbed, data/private"]

    MOD -.->|"✗ forbidden: models import nothing in aii"| ANY
    IFC -.->|"✗ forbidden: contracts never import implementations"| CONCRETE
    INV -.->|"✗ forbidden: no SQLite, polling or scheduling"| STO
    INV -.->|"✗ forbidden"| ADP
    INV -.->|"✗ forbidden"| RT
    RT -.->|"✗ forbidden: use Repository and IncidentSource protocols"| STO
    RT -.->|"✗ forbidden"| ADP
    ADP -.->|"✗ forbidden: adapters never decide root cause"| INV
    ADP -.->|"✗ forbidden"| DIA
    DIA -.->|"✗ forbidden"| STO
    DIA -.->|"✗ forbidden: use EvidenceAdapter protocol"| ADP
    STO -.->|"✗ forbidden: storage makes no diagnosis decisions"| INV
    ANY -.->|"✗ forbidden: runtime isolation from labels and fault controls"| EVAL

    classDef bad fill:#fde2e1,color:#000000,stroke:#c0392b
    class MOD,IFC,INV,RT,ADP,DIA,STO,ANY,CONCRETE,EVAL bad
```

**How to read it:** If an import is not in the allowed diagram, treat it as forbidden. The second diagram lists the violations most likely to appear during implementation. `aii.bootstrap` is the single exception that may import concrete infrastructure.

**Proposed enforcement (not yet configured):** add Import Linter contracts in `pyproject.toml` — an independence/forbidden contract for `aii.models` and `aii.interfaces`, forbidden contracts for the arrows above, and a forbidden contract from every `aii` package to `evaluation` — and run them in CI as a required check (Coding Rules §20, §30.6).

### 7.2 Deployment diagram

**Title:** Initial single-host deployment
**Scope:** Deployment nodes, the running daemon, persistent storage and external dependencies.
**Description:** One supervised engine process on one host with a persistent volume (Developer Guide §1.2, §4.6). No multi-host broker, shared database or HTTP health server.

```mermaid
flowchart TB
    subgraph HOST["Deployment node: engine host — Linux host or container runtime"]
        subgraph SUPN["Deployment node: process supervisor — technology to be selected"]
            subgraph IMG["Deployment node: container image from deployment/Dockerfile"]
                DAEMON["Investigation daemon<br/>[Container: Python process, python -m aii]"]
            end
        end
        subgraph VOL["Persistent volume mounted at var/"]
            DB[("var/engine.sqlite")]
            SNAP[("var/evidence_snapshots/")]
            HLTH[("var/health/")]
        end
        CFG[("configs/ plus environment secrets<br/>read-only")]
        REC[("data/evidence/<br/>read-only")]
    end

    MON["External monitor<br/>[External System]<br/>Stale heartbeat and crash-loop detection"]
    LLM["LLM provider<br/>[External System, internet]"]

    subgraph TESTBED["Deployment node: isolated OTel Demo testbed — pinned version"]
        APP["OTel Demo application"]
        TELB["Telemetry backend<br/>metrics, logs, traces"]
        ALERT["Alert source"]
        FCTL["Fault controller<br/>faults/ and reset/"]
    end

    subgraph EVALN["Deployment node: evaluation environment — separate process"]
        EVALP["Evaluation runner"]
        PRIV[("data/private/")]
    end

    SUPN -->|"Restarts on crash with delayed, rate-limited policy"| DAEMON
    DAEMON -->|"SQL, short transactions"| DB
    DAEMON -->|"Writes"| SNAP
    DAEMON -->|"Writes heartbeat"| HLTH
    DAEMON -->|"Reads at startup"| CFG
    DAEMON -->|"Reads"| REC
    MON -->|"Reads"| HLTH
    DAEMON -->|"HTTPS model requests"| LLM
    DAEMON -->|"Polls"| ALERT
    DAEMON -->|"Bounded queries"| TELB
    APP -->|"Emits telemetry to"| TELB
    TELB -->|"Triggers alerts in"| ALERT
    FCTL -->|"Injects faults and resets"| APP
    EVALP -->|"Reads committed results"| DB
    EVALP -->|"Reads labels"| PRIV

    classDef container fill:#438dd5,color:#ffffff,stroke:#2e6295
    classDef external fill:#999999,color:#ffffff,stroke:#6b6b6b
    class DAEMON,DB,SNAP,HLTH,CFG,REC,EVALP,PRIV container
    class MON,LLM,APP,TELB,ALERT,FCTL external
```

**Legend:** nested boxes = deployment nodes; blue = AII containers and data stores; grey = external software.

**How to read it:** The volume under `var/` must be real persistent storage; an ephemeral container filesystem cannot provide restart durability (Developer Guide §2.3). The fault controller sits inside the isolated testbed and has no connection to the daemon. The evaluation environment may run on the same machine, but it is a separate process and the daemon has no access to `data/private/`. This is not a zero-downtime or multi-region design: while the supervisor restarts the process, intake and investigation pause, and startup reconciliation resumes from durable state.

### 7.3 Dynamic interaction diagram — one representative incident

**Title:** Golden-path investigation of one alert
**Scope:** Ordered interactions between Level 3 components for one accepted incident, from poll to committed diagnosis.
**Description:** Mirrors the "golden path" table in Developer Guide §3.3. Node IDs in the notes (`A2`, `Q5`, `R1`, …) refer to Developer Guide Diagram 3, which owns all branches (duplicates, quarantine, readiness waits, abstention, failure, FATAL and shutdown).

```mermaid
sequenceDiagram
    autonumber
    participant INT as Intake
    participant ISA as Incident-source adapter
    participant REPO as Storage (Repository)
    participant SCH as Scheduler
    participant SVC as Engine service
    participant ENG as Investigation engine
    participant DIA as Diagnostic tools
    participant EVA as Evidence adapter
    participant MOD as Model client
    participant VER as Verification

    Note over INT,REPO: Watch and accept — Diagram 3 nodes A2 to A7, no LLM use
    INT->>ISA: poll(committed cursor, batch limit)
    ISA-->>INT: SourceEvent batch and progress
    INT->>REPO: accept incident, queued job and cursor in one transaction
    REPO-->>INT: accepted

    Note over SCH,SVC: Schedule — Q1, Q2, Q5
    SVC->>SCH: request next eligible claim
    SCH->>REPO: claim eligible job with attempt token
    REPO-->>SCH: Incident and RunAttempt
    SCH-->>SVC: claimed attempt
    Note over INT,SCH: Intake keeps polling concurrently (Q5 to WAIT)

    Note over SVC,VER: Investigate — R1 to R5, M1 to M2, T1 to T6
    SVC->>ENG: investigate(scoped context, budgets, progress recorder)
    ENG->>DIA: rank_service_candidates (deterministic baseline, R1)
    DIA->>EVA: bounded read (EvidenceQuery)
    EVA-->>DIA: observations and provenance
    DIA-->>ENG: ToolResult and Evidence IDs
    loop Until finalize, abstain, failure or deadline
        ENG->>MOD: request typed decision with bounded context
        MOD-->>ENG: tool request or conclusion
        ENG->>DIA: authorized tool request (policy checked outside the model)
        DIA->>EVA: bounded read
        EVA-->>DIA: observations
        DIA-->>ENG: ToolResult
        ENG->>SVC: tool event via progress recorder
        SVC->>REPO: record tool event
    end

    Note over ENG,VER: Verify — V1 to V3
    ENG->>VER: validate report schema and citation scope
    VER-->>ENG: verification result
    ENG-->>SVC: Diagnosis or explicit failure with run records

    Note over SVC,REPO: Record and continue — C1 to C2
    SVC->>REPO: commit outcome, evidence references and usage against the attempt token
    REPO-->>SVC: committed
    SVC->>SCH: release capacity
```

**How to read it:** Solid arrows are calls; dashed arrows are returns. The loop runs as many times as budgets allow; any operational error inside it ends the attempt as `failed` or `timed_out` and still reaches the commit step (Diagram 3, `FAIL → C1`). Capacity is released only after the commit succeeds.

---

## 8. Architectural consistency checks

| Principle | Where the diagrams show it | Source rule |
|---|---|---|
| Separation of concerns | Level 3 groups orchestration, investigation, diagnostics and infrastructure separately | Developer Guide §2.2 |
| High cohesion, low coupling | Each component owns one responsibility; cross-component calls go through protocols | Coding Rules §30.7 |
| Dependency inversion | Level 3.2 and Level 4: application code depends on `interfaces.py`; infrastructure implements it | Coding Rules §4 |
| Infrastructure isolation | Only storage, adapters and model client reach the database and external systems; file writes under `var/` await an assigned owner (Section 9) | Coding Rules §30.2 |
| Composition root | `bootstrap.py` alone constructs concrete implementations | Coding Rules §4, §30.4 |
| Independent testability | Every component's collaborators are injected protocols or classes, so tests can inject fakes at those boundaries | Coding Rules §26 |
| Evaluation and ground-truth isolation | No runtime arrow into the evaluation boundary or the fault controller; forbidden package edge to `evaluation` | Developer Guide §8.1 |
| Explicit failures, no fallbacks | Evidence adapters are configured alternatives, not recovery paths; failures end attempts visibly | Coding Rules §12 |
| No added scope | No UI, HTTP server, broker, shared database or output integration appears | Developer Guide §1.1, §4.6 |

The diagrams introduce no service, container, dependency or component that is absent from the Developer Guide. The two proposed protocol additions (`ProgressRecorder`, and the helper records in §6.1) describe roles the guide already requires but does not name; they are listed as open decisions below.

---

## 9. Discrepancies and open decisions

| # | Topic | Current state | Proposed architecture | Resolution needed |
|---|---|---|---|---|
| 1 | Implementation | No application code, tests, packaging or CI exist | Everything in this document | Update statuses as code merges |
| 2 | Developer Guide location | Guide and Coding Rules live in `etcs/`, which `.gitignore` excludes | Guide tree lists `docs/developer_guide.md` | Decide whether the guides move to `docs/` or `etcs/` becomes tracked; links in this document point to `etcs/` today |
| 3 | Progress-recording contract | Guide §3.1 requires a recorder interface so the engine never imports SQLite; §4.1 lists no such type | `ProgressRecorder` protocol in `interfaces.py` | Confirm name and placement during Iteration 04 Task B |
| 4 | Tool-dispatch contract | Guide names no tool protocol; engine "consumes registered tools" | Engine depends on the concrete `DiagnosticTools`, injected | Add a protocol only if a second implementation or isolation test requires it |
| 5 | Storage module split | Guide lists `repository.py` and `sqlite.py` without dividing responsibilities | Repository class in `repository.py`; connection/transaction/migration handling in `sqlite.py` | Confirm in Iteration 04 Task B |
| 6 | Import enforcement | Coding Rules §30.6 requires Import Linter or equivalent | Contracts listed in §7.1 | Configure in `pyproject.toml` and CI when the second component package lands |
| 7 | Supervisor and monitor | Guide requires both; technology unspecified | Shown as generic deployment nodes | Select during Iteration 04 Task D and Iteration 05 Task C |
| 8 | LLM provider and OTel backends | Unspecified | Shown as generic external systems | Pin during Iterations 02 and 06 |
| 9 | Health records location | Guide mentions both `var/health/` and repository-backed health data | Heartbeat files for external monitoring; progress figures read from the repository | Confirm during Iteration 05 Task C |
| 10 | Output publishing | Guide allows a transactional outbox only after a real destination exists | Not drawn | Add a container only when a destination is defined |
| 11 | Ownership of file writes under `var/` | Guides require evidence snapshots and heartbeat/status records but assign no owning component; Coding Rules §24 covers filesystem write correctness only | Snapshots written by storage beside the database; heartbeat/status written by health | Assign owners during Iteration 05 Tasks B and C, then make the dashed arrows in Section 5.1 solid |
| 12 | Claim handoff direction | Developer Guide Diagram 1 edge 1.06 reads "scheduler → service" | Service requests the claim; scheduler returns it, so `runtime/` never imports `service.py` | Treat edge 1.06 as a returned value when implementing Iteration 04 Task C |
| 13 | Evidence adapter return type | Developer Guide §4.1 does not name the adapter's return type | Adapters return `Evidence` with status (`EvidenceRead`); diagnostics builds `ToolResult` | Confirm in Iteration 01 Task A |

---

## 10. Maintaining this document

- Update this document in the same change that adds, renames or removes a component, protocol, container or dependency rule. Keep Developer Guide §2 and §3 and Coding Rules §4 and §30 consistent with it.
- Change an element's status to **Implemented** only when the code is merged and tested against real behavior.
- Replace proposed Level 4 names with actual names once they exist; delete proposed members that were not built rather than leaving them as fiction.
- Keep each diagram at one abstraction level. Detailed control flow belongs in Developer Guide Diagram 3; do not copy its branches here.
- Verify Mermaid renders (for example, in the repository host's Markdown preview) after every edit.
