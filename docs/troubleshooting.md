# Troubleshooting and Recovery Report

Author: Tariq Hussain

## Diagnostic Results

| Incident | Root cause | Resolution | Result |
|---|---|---|---|
| Drill A | Invalid hostname and network typo | Corrected configuration and synced directory | PASS |
| Drill B | Forwarded port collision | Changed port from 8080 to 8095 | PASS |
| Drill C | Incorrect package name ngnix | Corrected nginx and reprovisioned | PASS |
| Drill D | Container command replaced sshd | Restored original command | PASS |
| Drill E | Docker and Vagrant state drift | Pruned stale state and recreated machine | PASS |
| Fleet validation | SSH carriage returns | Normalized command output | PASS |
| Official validation | Version 2.0 expectation after upgrade | Preserved original report | Documented |
| Challenge-aware validation | Incorrect shell quoting | Implemented dedicated Bash function | PASS |

## Evidence

See the task7-drill logs in the evidence directory for
actual failures, diagnostics, corrective actions and
successful recovery.

## Final Result

All five mandatory troubleshooting drills passed.

The challenge-aware validator reports 27 passed, 0 failed.
