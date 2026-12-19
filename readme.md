# Netauto 0.1 — Network Automation Platform

**A Python-based network monitoring, health assessment, and fault detection proof of concept.**

![Project Status](https://img.shields.io/badge/Status-Prototype-blue)
![Version](https://img.shields.io/badge/Version-0.1-green)
![Python](https://img.shields.io/badge/Python-3.x-blue)
![Networking](https://img.shields.io/badge/Networking-OSPF-orange)
![Lab](https://img.shields.io/badge/Lab-Containerlab%20%7C%20FRRouting-purple)

## 1. Project Overview

Netauto (Network Automation Platform) is a personal network automation project developed to explore how software can improve network visibility, monitoring, fault detection, and operational assurance.

Version 0.1 establishes the foundation of the platform through a Python-based monitoring engine connected to a simulated three-router network built with Containerlab and FRRouting (FRR).

The platform collects network health information, evaluates router and routing-protocol status, identifies degraded devices, and generates structured JSON reports.

The project demonstrates practical application of Python programming, network engineering fundamentals, routing protocols, Linux, container-based network simulation, and automation workflows.

**Project objective:** 
    Build a foundation for an open-source platform that can eventually move beyond monitoring into intent validation, configuration management, network assurance, and controlled automation.

## 2. Architecture and Lab Environment

The initial proof of concept uses a three-router triangular topology.
![Alt text describing the snapshot](projects/snapshot/3%20Router%20Netauto.png)

```text
                    R1
                  /    \
                 /      \
                R2 ------ R3

              OSPF Area 0
```

### Lab components

| Component | Technology |
|---|---|
| Operating system | Windows 11 Pro |
| Linux environment | Ubuntu on WSL2 |
| Container runtime | Docker Engine |
| Network lab orchestration | Containerlab |
| Network operating system | FRRouting (FRR) |
| Routing protocol | OSPF |
| Automation language | Python |
| Data format | JSON |
| Development environment | Visual Studio Code |
| Version control | Git and GitHub |

### Network addressing

| Router |   Management IP | Router ID |
|---|---|---|
| R1 |       172.20.20.2 |   1.1.1.1 |
| R2 |       172.20.20.3 |   2.2.2.2 |
| R3 |       172.20.20.4 |   3.3.3.3 |

The routers are connected in a triangle, providing redundant paths and an environment for observing OSPF adjacency formation, routing convergence, and link-failure behavior.

## 3. Features Implemented in Version 0.1

### 3.1 Network device inventory

Developed a JSON-based inventory containing:

- Router names and management IP addresses.
- Data-plane IP addresses.
- Network platform and device role.
- Router IDs.
- Device status.
- Expected OSPF neighbors.
![Alt text describing the snapshot](projects/snapshot/Inventory.png)

This inventory acts as the source of reference information for the monitoring engine.

### 3.2 Network reachability monitoring

Implemented Python-based connectivity checks using system ping commands.

The monitoring engine checks whether each router's management IP is reachable and records its status.
![Alt text describing the snapshot](projects/snapshot/Connectivity-Check.png)

### 3.3 Interface health monitoring

Integrated Python with FRRouting command-line operations through Docker.

The application executes:

```bash
docker exec <container> vtysh -c "show interface brief"
```

The output is parsed to identify interface states.

The monitoring engine identifies interfaces that are UP or DOWN and evaluates overall interface health.
![Alt text describing the snapshot](projects/snapshot/Interface-Down.png)

### 3.4 OSPF neighbor monitoring

Integrated automated OSPF neighbor discovery using:

```bash
docker exec <container> vtysh -c "show ip ospf neighbor"
```

The application extracts neighbor router IDs and adjacency states.
![Alt text describing the snapshot](projects/snapshot/Ospf-neigbor-r1.png)
![Alt text describing the snapshot](projects/snapshot/Ospf-neigbor-r2.png)
![Alt text describing the snapshot](projects/snapshot/Ospf-neigbor-r3.png)

It compares discovered neighbors against the expected OSPF neighbors defined in the inventory.

This allows the application to identify missing expected neighbors and neighbors that have not reached the Full state.
![Alt text describing the snapshot](projects/snapshot/Ospf-checker.png)

### 3.5 Network health assessment

Implemented a combined health assessment that evaluates:

- Device reachability.
- Interface health.
- OSPF adjacency health.
- Drift detection
- Overall device status.

Devices are classified as:

- HEALTHY
- DEGRADED
- UNREACHABLE
![Alt text describing the snapshot](projects/snapshot/network-monitor.png)

### 3.6 Automated JSON reporting

The application generates an `opennia_report.json` file containing:

- Monitoring timestamp.
- Device health information.
- Interface status.
- OSPF neighbor information.
- drift detected on Routers
- Overall device health.
- Network health summary.

This provides a structured output that can later be consumed by a dashboard, API, or another automation component.

## 4. Proof of Concept: Fault Detection and Recovery

A key achievement in Netauto 0.1 was validating the monitoring engine under simulated network failure conditions.

Rather than testing only a healthy network, I deliberately introduced a link failure to evaluate how the monitoring system responded.

### Test 1: Normal network operation

All three routers were reachable, interfaces were operational, and expected OSPF neighbors had Full adjacencies.
![Alt text describing the snapshot](projects/snapshot/network-monitor.png)

**Observed result:**

| Router | Reachability | Interface | OSPF | Overall |
|---|---|---|---|---|
| R1 | REACHABLE | HEALTHY | HEALTHY | HEALTHY |
| R2 | REACHABLE | HEALTHY | HEALTHY | HEALTHY |
| R3 | REACHABLE | HEALTHY | HEALTHY | HEALTHY |

Network summary: 3 healthy, 0 degraded, 0 unreachable.

### Test 2: Simulated link failure

Shut down interface `eth1` on R1, which connects R1 to R2.

The monitoring engine was then executed to assess the resulting network state.

**Observed result:**

| Router | Reachability | Interface | OSPF | Overall |
|---|---|---|---|---|
| R1 | REACHABLE | DEGRADED | DEGRADED | DEGRADED |
| R2 | REACHABLE | HEALTHY | DEGRADED | DEGRADED |
| R3 | REACHABLE | HEALTHY | HEALTHY | HEALTHY |

Network summary: 1 healthy, 2 degraded, 0 unreachable.
![Alt text describing the snapshot](projects/snapshot/monitor-eth1-down.png)

**Key observations:**

- R1 remained reachable through its management interface.
- R1's interface monitoring detected the failed interface.
- R1 and R2 detected the impact on their expected OSPF adjacency.
- R3 remained healthy because its own interfaces and expected OSPF adjacencies remained operational.

This demonstrated the distinction between management reachability, interface availability, and routing-protocol health.

### Test 3: Link restoration and recovery verification

Restored R1's `eth1` interface and allowed OSPF to reconverge.

The monitoring engine was executed again.

**Observed result:**

| Router | Reachability | Interface | OSPF | Overall |
|---|---|---|---|---|
| R1 | REACHABLE | HEALTHY | HEALTHY | HEALTHY |
| R2 | REACHABLE | HEALTHY | HEALTHY | HEALTHY |
| R3 | REACHABLE | HEALTHY | HEALTHY | HEALTHY |

Network summary: 3 healthy, 0 degraded, 0 unreachable.
![Alt text describing the snapshot](projects/snapshot/network-monitor.png)

**Result:** The monitoring engine correctly identified the degraded network state and subsequently recognized the restored healthy state.

## 5. Technical Skills and Experience Gained

Developing Netauto 0.1 provided practical experience in the following areas.

### Network engineering

- IPv4 addressing and subnetting.
- Router interfaces and management networks.
- Routing tables and connected routes.
- OSPF configuration and neighbor relationships.
- OSPF adjacency states and convergence.
- Equal-cost multipath routing.
- Network redundancy and link-failure behavior.
- Network troubleshooting and fault isolation.

### Python and network automation

- Python functions and modular programming.
- Working with dictionaries, lists, and sets.
- Reading and writing JSON files.
- Executing Linux commands through Python subprocesses.
- Parsing command-line output.
- Building automated health checks.
- Comparing actual network state against expected inventory data.
- Generating structured monitoring reports.

### Infrastructure and development tools

- Linux administration using Ubuntu on WSL2.
- Docker Engine and container management.
- Containerlab topology deployment.
- FRRouting CLI operations.
- Visual Studio Code development workflows.
- Git and GitHub version control.

### Network automation engineering concepts

- Device inventory management.
- Network state collection.
- Expected-versus-observed state validation.
- Network health assessment.
- Fault detection.
- Impact identification.
- Recovery verification.
- Structured operational reporting.

## 6. Current Limitations

Netauto 0.1 is a proof of concept, not a production-ready network management platform.

The current implementation has limitations:

- Supports a small, predefined FRR lab environment.
- Uses CLI command output parsing rather than a standardized telemetry interface.
- Does not yet provide historical event storage.
- Does not yet provide a web dashboard or REST API.
- Does not yet implement automated configuration backup or drift detection.
- Does not yet provide notification or alert integrations.
- Does not yet implement automated fault remediation.
- Requires further testing for command failures, malformed output, and monitoring exceptions.

These limitations provide direction for subsequent development.

## 7. Future Development Roadmap

| Version | Planned capability |
|---|---|
| 0.1 | Device inventory, reachability, interface and OSPF monitoring, JSON reporting, fault detection and recovery validation |
| 0.2 | Fault diagnosis, event history, and improved error handling |
| 0.3 | Automated configuration backup and configuration drift detection |
| 0.4 | REST API and network inventory service |
| 0.5 | Ansible integration and multi-device configuration automation |
| 0.6 | Network intent validation and desired-versus-actual state comparison |
| 0.7 | Monitoring dashboard and alerting |
| 1.0 | Integrated network assurance and controlled closed-loop automation |

The roadmap with future capabilities will be implemented and validated incrementally.

## 8. Repository Structure

Project structure:

```text
Netauto/
├── inventory.json
├── network_monitor.py
├── connectivity_checker.py
├── interface_checker.py
├── ospf_checker.py
├── opennia_report.json
│
├── labs/
│   └── first-frr-lab/
│       └── frr-lab.clab.yml
│
└── README.md
```

The structure may evolve as the platform grows.
## Project Progress
The project currently includes:
 - Configuration backups - Maintains baseline running configurations for comparison.
 - Configuration drift detection - Compares current router configurations against saved baselines and identifies configuration changes.
### Configuration Drift Integration
Successfully integrated configuration drift detection into the main Netauto network monitoring workflow.

The monitoring system can now:
 - Retrieve a router's current running configuration.
 - Compare it against its saved baseline configuration.
 - Identify configuration differences.
 - Report DRIFT_DETECTED, NO_DRIFT, or ERROR.
 - Mark a router as DEGRADED when configuration drift is detected.

Include configuration drift results in the JSON monitoring report and network-wide summary.

Validation and Testing

 - Tested the integrated monitoring workflow using a three-router FRRouting topology deployed with Containerlab.
 - A controlled configuration change was introduced on R1 to simulate configuration drift.
 ![Alt text describing the snapshot](projects/snapshot/Drift-detector-R1.png)
Test results:
 - R1 correctly reported DRIFT_DETECTED.
 - R1's overall health status changed to DEGRADED.
 - R2 and R3 remained HEALTHY.

The network summary correctly reported one device with configuration drift.
After removing the temporary configuration change, all three routers returned to HEALTHY.
The final monitoring report showed zero degraded devices and zero configuration drift.
![Alt text describing the snapshot](projects/snapshot/Drift-detection.png)


## 9. Running the Proof of Concept

### Prerequisites

- Linux environment or WSL2 Ubuntu.
- Docker Engine (Terminal or Desktop).
- Containerlab.
- FRRouting containers.
- Python 3.
- Git.

### Deploy the lab

Navigate to the topology directory and run:

```bash
sudo containerlab deploy -t frr-lab.clab.yml
```

### Run the monitoring application

Navigate to the directory containing the monitoring script and inventory:
/projects/network-inventory
```bash
python3 network_monitor.py
```

### View the generated report

```bash
cat opennia_report.json
```

The generated report contains the latest monitoring snapshot.

## 10. Project Purpose and Learning Journey

Netauto is being developed as a practical learning and engineering initiative toward becoming a network automation engineer.

The project applies networking knowledge through working infrastructure, Python automation, simulated fault scenarios, and measurable validation.

The objective is to progressively develop an open-source platform that demonstrates how network operations can evolve from manual CLI-based troubleshooting toward automated monitoring, intent validation, and controlled network operations.

**Netauto 0.1 marks the first working foundation of that journey.**

---

**Project:** Netauto — Network Automation Platform  
**Version:** 0.1  
**Category:** Network Automation / Network Monitoring / Network Assurance  
**Status:** Proof of Concept  
**Technologies:** Python, Docker, Containerlab, FRRouting, OSPF, Linux, JSON, Git

