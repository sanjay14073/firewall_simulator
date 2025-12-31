---

# Python Firewall — Architecture & README

---

##  High-Level Architecture Diagram

```
                           ┌────────────────────────┐
                           │        rules.yaml      │
                           │  (Declarative Policies)│
                           └───────────┬────────────┘
                                       │
                                       ▼
                           ┌────────────────────────┐
                           │     Config Loader      │
                           │      (PyYAML)          │
                           └───────────┬────────────┘
                                       │
                                       ▼
┌──────────────┐       ┌────────────────────────┐
│  Network NIC │ ───▶  |  Raw Socket Intercept |
│              │       │  (AF_INET, SOCK_RAW)   │
└──────────────┘       └───────────┬────────────┘
                                   │ raw bytes
                                   ▼
                           ┌────────────────────────┐
                           │     Packet Parser      │
                           │  IP → TCP / UDP        │
                           └───────────┬────────────┘
                                       │ metadata
                                       ▼
                           ┌────────────────────────┐
                           │     Rule Engine        │
                           │ Priority-based matching│
                           └───────────┬────────────┘
                                       │ decision
                  ┌────────────────────┴────────────────────┐
                  │                                         │
                  ▼                                         ▼
        ┌──────────────────┐                   ┌──────────────────┐
        │   Audit Logger   │                   │  Kernel Firewall │
        │ (Rotating Logs)  │                   │   (iptables)     │
        └──────────────────┘                   └──────────────────┘
```

---

## Design Philosophy

* **Inspect in user space**
* **Enforce in kernel space**
* **Configuration-driven policies**
* **Strict separation of concerns**
* **Fail-safe & auditable**
---

#  README.md

You can copy-paste everything below directly.

---

##  Python Firewall (Layer-4, Policy-Driven)

A **user-space, YAML-configurable firewall** built in Python that inspects raw network packets, evaluates them against deterministic policies, and enforces decisions using kernel-level firewall hooks.

---

## Features

*  Raw packet interception (IPv4)
*  TCP / UDP parsing (Layer-4)
*  YAML-driven firewall rules
*  Priority-based rule evaluation
*  Kernel-level enforcement (Linux `iptables`)
*  Cross-platform inspection (Linux / Windows)
*  Docker-ready (Linux only)

---

## Project Structure

```
.
├── main.py                # Firewall runtime
├── intercept.py           # Raw socket interception (OS-aware)
├── packet.py              # IP / TCP / UDP parsing
├── rule_engine.py         # Deterministic rule evaluation
├── config_loader.py       # YAML → strongly typed config
├── logger.py              # Rotating audit logs
├── rules.yaml             # Firewall policies
├── startup.sh             # iptables lifecycle management
├── Dockerfile             # Container image
├── docker-compose.yml     # Privileged runtime
└── README.md
```

---

## Firewall Rule Format (`rules.yaml`)

```yaml
firewall:
  name: python-firewall
  version: "1.0"
  default_action: DROP

  rules:
    - id: allow_ssh_internal
      priority: 1
      action: ALLOW
      protocol: TCP
      source:
        ip: "192.168.1.0/24"
      destination:
        port: 22
```

---

## Packet Processing Flow

1. Raw packet captured via `SOCK_RAW`
2. IPv4 header parsed (IHL-aware)
3. TCP / UDP header extracted
4. Packet metadata evaluated against rules
5. Decision logged (ALLOW / DROP)
6. DROP rules enforced via `iptables` (Linux)

---

##  Platform Support

| Platform       | Inspect | Enforce |
| -------------- | ------- | ------- |
| Linux (native) | ✅       | ✅    |
| Windows        | ✅       | ❌    |
| Docker Desktop | ❌       | ❌    |

>  Raw sockets + kernel enforcement require **native Linux**.

---

## Docker Usage (Linux Only)

```bash
docker build -t firewall .
docker run --rm -it \
  --net=host \
  --cap-add=NET_RAW \
  --cap-add=NET_ADMIN \
  firewall
```

Or with compose:

```yaml
services:
  firewall:
    image: firewall
    network_mode: host
    cap_add:
      - NET_RAW
      - NET_ADMIN
```

---

## Logging & Audit Trail

* Rotating logs (`firewall.log`)
* Structured key-value format
* Full packet metadata
* Startup / shutdown visibility
* Crash stack traces

Example:

```
INFO Decision | action=DROP rule=block_http proto=TCP src=10.0.0.5:43211 dst=93.184.216.34:80
```

---

## Known Limitations

* Stateless (no connection tracking yet)
* IPv4 only
* No deep packet inspection
* Linux kernel enforcement only

These are **intentional** design choices.

---

## Planned Enhancements

* Stateful firewall (connection tracking)
* Rate limiting (token bucket)
* Per-rule counters
* JSON logging (ELK-ready)
* Kubernetes DaemonSet support

---

