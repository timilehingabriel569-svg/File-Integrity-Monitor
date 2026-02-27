# File Integrity Monitoring Tool (FIM)

A Python tool to monitor files for changes, with hashing, alerts, logging, and email notifications. Built for cybersecurity portfolio.

## Features
- SHA-256 hashing for integrity checks
- Baseline storage in JSON
- Continuous monitoring (every 30 seconds)
- Detects modified, added, deleted files
- Colored terminal alerts
- Timestamped logging
- Email alerts on changes

## How to Run
1. Create `test_files` folder and add test files.
2. Run `python fim.py` in the project folder.

## Example Output
No changes: Green "No changes detected"
Change: Red "!!! CHANGES DETECTED !!!" + details

Built by Olayera.