# CyberAgent

<div align="center">

![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![RabbitMQ](https://img.shields.io/badge/RabbitMQ-Message%20Queue-FF6600?style=for-the-badge&logo=rabbitmq&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-Agent-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A distributed cybersecurity monitoring system for Windows environments.**  
Collect security events, hardware metrics, and file logs from monitored endpoints — stream them to a central server — and visualize everything in a real-time Streamlit dashboard.

</div>

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Data Flow](#data-flow)
- [Components](#components)
  - [Agent](#agent)
  - [Server Collector](#server-collector)
  - [Dashboard](#dashboard)
- [Monitored Windows Events](#monitored-windows-events)
- [Data Models](#data-models)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Security Notes](#security-notes)
- [Known Limitations](#known-limitations)

---

## Overview

CyberAgent is a two-tier, distributed endpoint monitoring solution designed for Windows environments. It consists of:

- **Agent** — a lightweight process (or Windows Service) deployed on each monitored endpoint. It collects Windows Security Event Logs, hardware telemetry, and file-system log files, then publishes everything to a RabbitMQ message broker.
- **Server Collector** — a central aggregation service that consumes agent data from RabbitMQ and exposes it through a Streamlit web dashboard.

The system enables security teams to gain real-time visibility into:
- Authentication events (logon success/failure, privilege escalation)
- Object and file access activity
- User account changes and policy modifications
- Process creation and PowerShell execution
- Network share access
- System hardware health (CPU, memory, disk, network, processes)

---

## Architecture

```mermaid
graph TB
    subgraph Endpoint["🖥️  Monitored Endpoint (Windows)"]
        WEL["Windows Event Log\n(Security Channel)"]
        FS["File System\n(Log Files)"]
        HW["Hardware\n(psutil / WMI)"]

        subgraph Agent["Agent Process"]
            ER["EventReader\n(RxPython Observable)"]
            LC["LogCollector\n(ThreadPoolExecutor)"]
            HI["HardwareInfo\n(psutil)"]
            RS["RabbitService\n(Publisher)"]
        end

        WEL -->|"Win32 API / WMI"| ER
        FS  -->|"File polling"| LC
        HW  -->|"psutil / WMI"| HI

        ER  --> RS
        LC  --> RS
        HI  --> RS
    end

    subgraph Broker["📨  RabbitMQ Message Broker"]
        Q1["Queue: events"]
        Q2["Queue: logs"]
        Q3["Queue: device_info"]
    end

    RS -->|"pickle / AMQP"| Q1
    RS -->|"pickle / AMQP"| Q2
    RS -->|"pickle / AMQP"| Q3

    subgraph Server["🖧  Central Server"]
        RSS["RabbitServerService\n(Consumer)"]
        FAC["Facade\n(Singleton aggregator)"]
        DASH["Streamlit Dashboard\n(Web UI)"]
    end

    Q1 --> RSS
    Q2 --> RSS
    Q3 --> RSS

    RSS --> FAC
    FAC --> DASH

    ANALYST["👤  Security Analyst"] -->|"Browser"| DASH
```

---

## Project Structure

```
CyberAgent/
│
├── agent/                          # Endpoint agent (deployed on monitored machines)
│   ├── main.py                     # Entry point — launches 3 parallel processes
│   ├── agent_service.py            # Windows Service wrapper (NSSM / win32serviceutil)
│   │
│   ├── event_reader.py             # Reads Windows Security Event Log via WMI/Win32
│   ├── event_data.py               # EventData dataclass
│   │
│   ├── log_collector.py            # Multi-threaded log-file watcher
│   ├── log_reader.py               # Single-file log reader helper
│   │
│   ├── hardware_info.py            # Hardware snapshot collector (psutil)
│   ├── hardware_model.py           # SystemInfo, CPUInfo, MemoryInfo, … dataclasses
│   │
│   ├── rabbitService.py            # RabbitMQ publisher (events / logs / device info)
│   ├── gpo_audit.py                # GPO/AuditPol configuration utilities
│   ├── readySecurityEvents.py      # WMI-based security event parser
│   └── __init__.py
│
├── server_collerctor/              # Central collection & dashboard server
│   ├── Dashboard.py                # Streamlit real-time dashboard
│   ├── starter.py                  # Server startup script
│   ├── facade.py                   # Singleton service facade (data aggregation)
│   ├── rabbit_server_service.py    # RabbitMQ consumer (deserializes pickled messages)
│   ├── models.py                   # Server-side EventData model
│   ├── hardware_model.py           # Hardware data models (mirrors agent)
│   ├── singleton.py                # Singleton metaclass
│   └── __init__.py
│
├── resources/
│   └── logfiles.txt                # Newline-separated list of log file paths to watch
│
├── nssm.exe                        # Non-Sucking Service Manager (Windows service install)
├── pyproject.toml                  # Project metadata & dependencies (uv)
├── uv.lock                         # Locked dependency versions
└── .gitignore
```

---

## Data Flow

```mermaid
sequenceDiagram
    participant WEL  as Windows Event Log
    participant ER   as EventReader
    participant LC   as LogCollector
    participant HI   as HardwareInfo
    participant MQ   as RabbitMQ
    participant RSS  as RabbitServerService
    participant FAC  as Facade
    participant DASH as Dashboard

    loop Every 5 seconds
        ER  ->> WEL  : Query new security events (Win32_NTLogEvent)
        WEL -->> ER  : Raw event records
        ER  ->> MQ   : Publish EventData (queue: events)
    end

    loop On file modification
        LC  ->> FS   : Stat log file mtimes
        FS  -->> LC  : Modified file paths
        LC  ->> MQ   : Publish log lines (queue: logs)
    end

    loop Every N seconds
        HI  ->> OS   : Collect CPU / Memory / Disk / Network
        OS  -->> HI  : Metrics
        HI  ->> MQ   : Publish SystemInfo (queue: device_info)
    end

    loop Continuous consume
        RSS ->> MQ   : basic_get from all 3 queues
        MQ  -->> RSS : pickle-serialized payloads
        RSS ->> FAC  : Store deserialized objects (keyed by hostname)
    end

    DASH ->> FAC : Request latest data per machine
    FAC  -->> DASH : Aggregated SystemInfo / EventData
    DASH ->> ANALYST : Render gauges, tables, charts
```

---

## Components

### Agent

The agent runs three parallel OS-level **processes** on the monitored endpoint:

| Process | Module | Mechanism | Description |
|---------|--------|-----------|-------------|
| Event Reader | `event_reader.py` | RxPython `Observable` + 5 s polling | Queries the Windows Security event log via `win32evtlog` / WMI, filters for security-relevant event IDs, and streams `EventData` objects to RabbitMQ. |
| Log Collector | `log_collector.py` | `ThreadPoolExecutor` + mtime watch | Monitors a configurable list of log file paths. Detects changes via file modification time, reads new lines, and publishes them to RabbitMQ. |
| Hardware Info | `hardware_info.py` | `psutil` static methods | Captures a full hardware snapshot: OS details, CPU per-core usage, memory, disk partitions, network interfaces, boot time, and running processes. |

#### Running as a Windows Service

`agent_service.py` wraps the agent using `win32serviceutil.ServiceFramework`, allowing it to be registered and managed by the Windows Service Control Manager (SCM) or NSSM.

```
nssm install CyberAgent python agent\main.py
nssm start CyberAgent
```

#### Audit Policy Bootstrap

`gpo_audit.py` provides helper methods to enable the required Windows audit policies via `AuditPol.exe` and PowerShell Group Policy:

- Logon/Logoff auditing
- Object Access auditing
- Privilege Use auditing
- Process Creation with command-line logging
- PowerShell module and script block logging
- File system audit rules (SACL)

---

### Server Collector

```mermaid
classDiagram
    class RabbitServerService {
        +host: str
        +port: int
        +connection: BlockingConnection
        +get_events() list~EventData~
        +get_logs() list~str~
        +get_device_info() list~SystemInfo~
        -_consume_queue(name) list
    }

    class Facade {
        <<Singleton>>
        -_rabbit: RabbitServerService
        +get_hardware_info() dict~str, SystemInfo~
        +get_events() list~EventData~
    }

    class Singleton {
        <<metaclass>>
        -_instances: dict
        +__call__()
    }

    Facade --> RabbitServerService : uses
    Facade ..|> Singleton : metaclass
```

**`Facade`** is a Singleton that aggregates incoming data from all queues and groups hardware snapshots by `computer_name`. The Dashboard calls the Facade on each Streamlit refresh cycle.

---

### Dashboard

The Streamlit dashboard (`Dashboard.py`) visualises live data from the Facade:

- **Per-machine CPU gauge** — `plotly` indicator chart showing real-time CPU usage percentage.
- **Per-machine Memory gauge** — available vs total RAM with percentage.
- **Disk usage bar** — per-partition usage for every monitored machine.
- **Live event table** — filterable list of incoming security events with timestamps and event IDs.

Launch the dashboard:

```bash
streamlit run server_collerctor/Dashboard.py
```

---

## Monitored Windows Events

The agent filters the Security event log for the following event IDs:

| Category | Event ID | Description |
|----------|----------|-------------|
| **Logon / Logoff** | 4624 | Successful account logon |
| | 4625 | Failed logon attempt |
| | 4634 | Account logoff |
| | 4648 | Logon using explicit credentials |
| | 4672 | Special privileges assigned to logon |
| **Object Access** | 4656 | Handle to an object requested |
| | 4660 | Object deleted |
| | 4663 | Attempt to access object |
| | 4670 | Permissions on object changed |
| **User Management** | 4720 | User account created |
| | 4722 | User account enabled |
| | 4723 | Password change attempted |
| | 4724 | Password reset attempted |
| | 4725 | User account disabled |
| | 4726 | User account deleted |
| **Privilege Use** | 4673 | Privileged service called |
| | 4674 | Operation on privileged object |
| **Policy Changes** | 4719 | System audit policy changed |
| | 4902 | Per-user audit policy table created |
| | 1102 | Audit log cleared |
| **Process Creation** | 4688 | New process created (incl. command line) |
| **PowerShell** | 4103 | PowerShell pipeline execution |
| | 4104 | PowerShell script block logging |
| **Network Access** | 5140 | Network share object accessed |
| | 5145 | Network share object checked for access |

---

## Data Models

### EventData

```python
@dataclass
class EventData:
    wks:                str        # Source workstation / hostname
    category:           str        # Human-readable event category
    sid:                str | None # Security Identifier (SID) of the subject
    event_id:           int        # Windows event ID
    time_generated:     str        # ISO timestamp
    source_name:        str        # Log source (e.g. Microsoft-Windows-Security-Auditing)
    event_type:         int        # 1=Error 2=Warning 4=Info 8=AuditSuccess 16=AuditFailure
    message:            list[str]  # Event message strings
    event_category:     int        # Numeric category code
    event_record_number:int        # Sequential log record number
    record:             int        # Internal record identifier
    user:               str        # Associated user account
    path:               str        # File or object path (if applicable)
    operation:          str        # Operation performed (read / write / delete / …)
```

### SystemInfo (Hardware Snapshot)

```python
@dataclass
class SystemInfo:
    os_info:            OSInfo              # name, version, arch, computer_name
    cpu_info:           CPUInfo             # physical_cores, freq_mhz, per_core_usage[]
    memory_info:        MemoryInfo          # total, used, available, free, percent
    disk_partitions:    list[DiskPartition] # device, mountpoint, fstype, total, used, free, percent
    network_interfaces: list[NetworkInterface] # name, addresses[]
    boot_time:          datetime            # Last system boot timestamp
    processes:          ProcessesSummary    # total count, running, sleeping, list[ProcessInfo]
```

---

## Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python | 3.13+ | Required by `pyproject.toml` |
| [uv](https://github.com/astral-sh/uv) | latest | Package manager |
| RabbitMQ | 3.x+ | Must be reachable from both agent and server |
| Windows OS | 10 / Server 2016+ | Agent only — server runs on any OS |
| pywin32 | 311+ | Agent only — Windows Event Log access |
| WMI | 1.5.1+ | Agent only |

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-org/CyberAgent.git
cd CyberAgent
```

### 2. Install dependencies

```bash
# Install uv if not already installed
pip install uv

# Sync all dependencies from lockfile
uv sync
```

### 3. Start RabbitMQ

Using Docker (recommended for the server):

```bash
docker run -d \
  --name rabbitmq \
  -p 5672:5672 \
  -p 15672:15672 \
  -e RABBITMQ_DEFAULT_USER=admin \
  -e RABBITMQ_DEFAULT_PASS=ranger14 \
  rabbitmq:3-management
```

### 4. Configure log files to watch

Edit `resources/logfiles.txt` and add the absolute path of each log file to monitor (one path per line):

```
C:\Windows\System32\LogFiles\Firewall\pfirewall.log
C:\inetpub\logs\LogFiles\W3SVC1\u_ex*.log
```

---

## Configuration

> **Note:** Credentials are currently hardcoded. Externalising them to environment variables or a config file is recommended before production use.

| Setting | Location | Default | Description |
|---------|----------|---------|-------------|
| `HOST` | `agent/rabbitService.py` | `192.168.0.30` | RabbitMQ broker hostname/IP |
| `PORT` | `agent/rabbitService.py` | `5672` | RabbitMQ AMQP port |
| `USERNAME` | `agent/rabbitService.py` | `admin` | RabbitMQ username |
| `PASSWORD` | `agent/rabbitService.py` | `ranger14` | RabbitMQ password |
| Log paths | `resources/logfiles.txt` | — | Newline-separated list of log files to tail |
| Poll interval | `agent/event_reader.py` | `5 s` | Windows event log polling interval |

---

## Usage

### Start the server (dashboard + collector)

```bash
# Terminal 1 — start the collector backend
uv run python server_collerctor/starter.py

# Terminal 2 — launch the Streamlit dashboard
uv run streamlit run server_collerctor/Dashboard.py
```

Open **http://localhost:8501** in your browser to view the live dashboard.

### Start the agent on a monitored endpoint

```bash
# Run directly
uv run python agent/main.py

# OR install as a Windows Service using NSSM
nssm install CyberAgent "C:\path\to\python.exe" "C:\path\to\agent\main.py"
nssm start CyberAgent
```

### Enable audit policies on the endpoint (one-time)

```python
from agent.gpo_audit import GPOAudit

GPOAudit.enable_full_audit_policy()
GPOAudit.enable_command_line_auditing()
GPOAudit.enable_powershell_logging()
```

---

## Security Notes

- **Hardcoded credentials** — RabbitMQ credentials are currently embedded in source files. Move them to environment variables or a secrets manager before deploying.
- **Pickle serialisation** — Messages are serialised with `pickle`, which is not safe against untrusted data. Consider replacing with JSON + schema validation for network transport.
- **No TLS** — AMQP connections are unencrypted. Enable RabbitMQ TLS for production deployments.
- **Privileged agent** — The agent requires local administrator privileges to read the Security event log. Run it under a dedicated service account with least privilege.
- **SACL configuration** — File-system auditing (SACL rules) must be set per-object and requires SeSecurityPrivilege.

---

## Known Limitations

| Item | Detail |
|------|--------|
| Windows-only agent | `win32evtlog`, `wmi`, and `pywin32` are Windows-exclusive. The server collector and dashboard run cross-platform. |
| Duplicate models | `EventData` and `hardware_model.py` are duplicated between `agent/` and `server_collerctor/`. A shared `common/` package would eliminate drift. |
| No persistent storage | Events are held in memory by the Facade. Restarting the server loses all accumulated data. |
| No authentication on dashboard | The Streamlit dashboard is unauthenticated. Restrict network access or add Streamlit authentication. |
| Folder name typo | `server_collerctor` should be `server_collector`. |

---

<div align="center">

Built with Python · RabbitMQ · Streamlit · psutil · pywin32

</div>
