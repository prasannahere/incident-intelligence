# Incident Intelligence

**An always-on assistant that investigates software incidents by itself.**

When something goes wrong in a running system — a page becomes slow, a service starts failing — this engine notices the alert, looks at the system's own measurements and logs, works out which part is most likely to blame, and writes a clear report explaining why. Nobody has to start each investigation by hand.

---

## The big picture

```mermaid
flowchart LR
    A["🔔 An alert goes off<br/><i>Checkout is slow!</i>"] --> B["🕵️ Incident Intelligence<br/>investigates"]
    B --> C["📄 A clear report<br/><i>Most likely cause: payment service</i>"]
```

---

## How it works

It repeats the same simple loop, day and night:

```mermaid
flowchart TD
    W["👀 Watch<br/>for new alerts"] --> Q["📥 Queue<br/>new incidents, skip duplicates"]
    Q --> I["🔍 Investigate<br/>gather evidence and test ideas"]
    I --> C["✅ Check<br/>every claim points to real evidence"]
    C --> S["💾 Save<br/>the report"]
    S --> W
```

| Step | In plain words |
|---|---|
| **Watch** | Keeps an eye out for new alerts. |
| **Queue** | Lines up each new incident and ignores repeats of the same one. |
| **Investigate** | Looks at measurements and logs, ranks the likely culprits, and uses an AI model to test its ideas. |
| **Check** | Makes sure the report only says things the evidence actually shows. |
| **Save** | Stores the report, then goes back to watching. |

If the evidence isn't strong enough, it says so honestly instead of guessing.

---

## What it looks at

```mermaid
flowchart LR
    M["📈 Measurements<br/>speed, errors, load"] --> E["🕵️ Engine"]
    L["📝 Logs<br/>messages from the system"] --> E
    T["🧵 Traces<br/>the path of each request"] --> E
    E --> R["📄 Report<br/>likely cause, evidence, doubts"]
```

---

## Promises it keeps

| ✅ It does | ❌ It does not |
|---|---|
| Look and report | Change, restart or fix anything |
| Run quietly in the background | Come with an app, website or chatbot |
| Stay within firm cost and workload limits | Spend money when there is nothing to investigate |
| Admit when it isn't sure | Make up an answer to look confident |

---

## How we test it

```mermaid
flowchart LR
    R["📚 Recorded incidents<br/>from a public research dataset"] --> E["🕵️ Engine"]
    D["🛒 Live demo shop<br/>problems introduced on purpose"] --> E
    E --> S["📊 Scored against the right answer<br/><i>which the engine never sees</i>"]
```

---

## Project status

🚧 **Early stage.** The design and plans are written; the engine itself is not built yet.

Want to see how the pieces fit together? Read the [architecture overview](docs/c4_architecture.md).
