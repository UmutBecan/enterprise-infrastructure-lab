# Topology and layers

How the lab fits together, drawn from the machine up to the screen I use. Addresses, host names, ports and credentials are left out on purpose. Status was checked on the hypervisor on the day of writing; things that are not built yet are marked **planned**.

## 1. Platform topology

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/topology-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/topology-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/topology-dark.svg">
  <img alt="The owner's devices reach the host only through a private mesh VPN. The host is one mini PC with the Proxmox VE hypervisor. Containers: an engineering workspace with the owner app, a task platform, an agent gateway, an automation pilot and a monitoring trial that is off when idle. Virtual machines: Windows Server 2025, and a security monitoring machine that is off when idle. A firewall with VLANs is planned and not built. The host makes daily backups with a restore test. The workspace pushes documents and code to a hosted git copy." src="assets/topology-light.svg" width="880">
</picture>

Legend: thick outline = in use · thin outline = built but off when idle, or outside the host · dotted = planned, not built · dashed = the host.

Why this shape: a hypervisor on one low-power machine gives me containers for quick, cheap Linux workloads and a real virtual machine where I need a separate kernel (Windows Server). Each container has one job, so a fault in one does not share files or processes with another.

## 2. Layer model

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/layers-narrow-dark.svg">
  <source media="(max-width: 600px)" srcset="assets/layers-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/layers-dark.svg">
  <img alt="Five layers from top to bottom: owner surface, work engine, products, quality and platform. Governance limits every layer. The work engine reads from and writes to the knowledge layer." src="assets/layers-light.svg" width="880">
</picture>

The figure groups the parts by purpose. The table lists the same lab by technical layer.

| Layer | What lives here | Notes |
|---|---|---|
| Owner surface | **Brain**: one installable web app (phone and desktop) for progress, decisions, approvals | Opened over the private mesh VPN; the task platform behind it is not what I work in |
| Application layer | Brain, the products (a security monitoring product, workflow automations, a desktop app), the coding agent | Built and tested in the engineering workspace |
| Service layer | Task platform, agent gateway (**Hermes Agent**), model gateway, automation engine | Roles, an evidence gate and a chain of engines; the engine that builds a task never audits it |
| Knowledge layer | **Obsidian** notes vault (decisions, learnings, project context), hybrid keyword and meaning search, decision register | Synchronized between the workstation and the containers with versions kept; no secrets stored |
| Identity and directory | Windows Server VM: directory, DNS, group policy | Practice environment for server and access administration |
| Platform layer | Proxmox VE, thin storage, backups, documentation sync | One writable copy of the documentation; containers pull read-only copies on a schedule |
| Hardware | The host machine | Chosen for cost, noise and power draw |

## 3. What happens when I give a task

```mermaid
sequenceDiagram
  participant O as Owner (Brain)
  participant T as Task platform
  participant A as Agent gateway (Hermes)
  participant E as Engine chain
  participant K as Vault and tests
  O->>T: open task, set the goal
  T->>A: assign role and brief
  A->>E: work with the first available engine
  E-->>A: result
  A->>K: run tests, store notes
  K-->>T: evidence (outputs, results)
  T-->>O: ready for approval, with the evidence attached
  O->>T: approve or send back
```

If an engine reaches its limit, the next one in the chain takes over. A task cannot be closed without evidence, and only I can approve the gates that matter (release, outward messages).

## 4. Status of the parts

| Part | Status |
|---|---|
| Hypervisor, containers, backups, documentation sync | In use |
| Brain (owner surface) | In use |
| Agent gateway and task platform | In use |
| Automation pilot | In use, on pilot data |
| Windows Server VM | In use as a practice environment |
| Observability proof of concept | Built, powered off when idle |
| Security monitoring VM | Built, powered off when idle |
| Firewall and VLAN segmentation | **Planned**, not built |

## 5. Data flows

Three flows that make the platform trustworthy. Each is one direction, narrow and checkable.

### Documentation: one writable copy

```mermaid
flowchart LR

  SRC["Source repository<br/>the only writable copy"]
  C1["Container copy A<br/>read-only"]
  C2["Container copy B<br/>read-only"]
  SRC -->|"scheduled pull<br/>restricted key"| C1
  SRC -->|"scheduled pull<br/>restricted key"| C2

```

### Product measurement: minimal events, short retention

```mermaid
flowchart LR

  ACT["Completed<br/>public action"]
  EVT["Minimal event<br/>no address · no user-agent · no cookie"]
  STORE["Server-only table<br/>no browser access"]
  REP["Human-traffic report"]
  PURGE["Daily purge<br/>rows older than 90 days"]

  ACT -->|"after the response"| EVT --> STORE
  STORE --> REP
  STORE --> PURGE

```

Backups follow the same idea: a daily off-host copy with an automated restore test. See backup-recovery.md and measurement-and-privacy.md.

## 6. Why a lab like this is useful

It is a small, honest copy of the questions a production team answers: who can reach what, how a change is approved, how a failure is detected and recovered, and what proves a task is really done. The lab shows the method; the numbers at work are bigger, the questions are the same.

See [end-to-end-architecture.md](end-to-end-architecture.md) for the walk-through in words, [access-model.md](access-model.md) for access, and [backup-recovery.md](backup-recovery.md) for recovery.
