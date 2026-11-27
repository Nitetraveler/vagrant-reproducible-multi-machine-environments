# Vagrant: Reproducible Multi-Machine Environments

**Author: Tariq Hussain**

## Overview

Complete DevOps infrastructure lab using Vagrant, Docker,
Ubuntu 24.04, Ansible and nginx.

The project demonstrates custom versioned boxes, automated
provisioning, multi-machine environments, load balancing,
failover, YAML-driven fleets, troubleshooting and
zero-downtime rolling upgrades.

## Verified Results

| Metric | Result |
|---|---|
| Main lab tasks | 7/7 PASS |
| Troubleshooting drills | 5/5 PASS |
| Challenge validation sections | 10/10 PASS |
| Final challenge-aware validation | 27/27 PASS |
| Successful HTTP requests | 210/210 |
| Failed HTTP requests | 0 |
| Observed availability during upgrade | 100% |
| Rolling upgrade duration | 26 seconds |
| Final running containers | 8 |

## Infrastructure Architecture

![Architecture](docs/graphics/architecture.svg)

## Zero-Downtime Rolling Upgrade

![Availability](docs/graphics/availability.svg)

## Load Balancing and Failover

![Failover](docs/graphics/failover.svg)

## Technology Stack

- Ubuntu 24.04 LTS
- Vagrant 2.4.3
- Docker Engine 29.9.0
- Docker Compose 5.6.0
- Ansible Core 2.17.7
- Python 3.12.3
- nginx, Bash, Ruby and YAML

## Completed Tasks

| Task | Description | Result |
|---|---|---|
| 1 | Base image and machine lifecycle | PASS |
| 2 | Versioned custom boxes and catalog | PASS |
| 3 | Web server provisioning | PASS |
| 4 | Multi-machine cluster and failover | PASS |
| 5 | Ansible provisioning and idempotence | PASS |
| 6 | YAML-driven fleet and triggers | PASS |
| 7 | Troubleshooting and recovery | PASS |
| Challenge | HTTP catalog and rolling upgrade | PASS |

## Custom Box Releases

| Version | Catalog | Additional packages |
|---|---|---|
| 1.0.0 | Local file | Base packages |
| 1.1.0 | Local file | jq |
| 1.2.0 | HTTP | jq and nginx |

## Project Structure

| Directory | Purpose |
|---|---|
| image/ | Base Docker image |
| boxes/ | Box publishing and metadata catalogs |
| first/ | Initial machine lifecycle |
| web/ | Web server and synced content |
| cluster/ | Application cluster and Ansible |
| fleet/ | YAML inventory and triggers |
| troubleshoot/ | Broken and repaired configurations |
| evidence/ | Actual execution and validation evidence |
| docs/ | Technical documentation and graphics |
| scripts/ | Reporting automation |

## Validation Transparency

The original official validator performs 27 checks despite
the documented expected count of 26.

After the challenge upgraded the applications to version 3.0,
the original validator reported 26 passed and 1 failed because
it still expects version 2.0.

Historical evidence confirms successful version 2.0 deployment
and Ansible idempotence before the upgrade.

The corrected challenge-aware validator reports 27 passed,
0 failed.

Original and corrected validation reports are preserved.

## Documentation

- [Complete reproduction guide](docs/reproduction.md)
- [Troubleshooting report](docs/troubleshooting.md)
- [Tool versions](docs/tool-versions.txt)
- [Execution evidence](evidence/)
- [Original validator](check-lab.sh)
- [Challenge-aware validator](check-lab-challenge-aware.sh)

## Security and Reproducibility

Private SSH keys, credential-bearing box archives, local
virtual environments and Vagrant runtime state are excluded.

Generate fresh lab-specific credentials when reproducing
the environment.

The default lab credentials are intended only for isolated
training environments, not production deployments.

## Integrity Verification

Run from a fresh checkout:

    sha256sum -c evidence/SHA256SUMS

## Author

**Tariq Hussain**

DevOps and Cloud Infrastructure Lab Portfolio
