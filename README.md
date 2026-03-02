# 🛡️ MikroTik Backup Automator

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![MikroTik](https://img.shields.io/badge/RouterOS-API-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

> **Never lose a router configuration again.** An automated, scalable backup tool for MikroTik routers designed specifically for ISPs, WISPs, and network administrators managing multiple edge devices.

## 🚀 The Problem it Solves
Manual backups are time-consuming and prone to human error. This script automates the retrieval of `.rsc` configuration files across your entire network, organizes them with timestamps, and automatically rotates old files to save disk space—ensuring you always have a working config ready for disaster recovery.

## ✨ Key Features
* **Parallel Execution:** Connects to multiple routers simultaneously via the RouterOS API.
* **Smart Rotation:** Keeps only the last `N` backups per router (prevents storage bloat).
* **Ready to Import:** Exports clean `.rsc` formats for immediate restoration.
* **Audit Ready:** Generates a detailed post-run report (success/failure, RouterOS version, uptime).

## 🛠️ Requirements & Installation
* Python 3.8+
* MikroTik routers with the API service enabled (`/ip service enable api`)

```bash
git clone https://github.com/DanieljVargas/mikrotik-backup-automator.git
cd mikrotik-backup-automator
pip install librouteros
```

## Configuration

Edit the `ROUTERS` list in `backup.py`:

```python
ROUTERS = [
    {'host': '192.168.1.1', 'username': 'admin', 'password': 'yourpassword', 'name': 'Router-Main'},
    {'host': '192.168.1.2', 'username': 'admin', 'password': 'yourpassword', 'name': 'Router-Branch'},
]

MAX_BACKUPS = 5  # Number of backups to keep per router
```

Enable the API on each router:

```
/ip service enable api
```

## Usage

```bash
python backup.py
```

## Sample Output

```
Running backup for 2 router(s)...

==================================================
  Backup Report — 2026-02-26 00:01:03
==================================================
[✓ SUCCESS] Router-Main (192.168.1.1)
  Board   : RB4011iGS+
  Version : 7.20.8 (long-term)
  Uptime  : 42d6h33m
  File    : backups/Router-Main/Router-Main_20260226_000103.rsc

[✓ SUCCESS] Router-Branch (192.168.1.2)
  Board   : hAP ac³
  Version : 7.18.2 (long-term)
  Uptime  : 15d2h10m
  File    : backups/Router-Branch/Router-Branch_20260226_000103.rsc
==================================================
  Total: 2/2 successful
==================================================
```

## Automating with Task Scheduler (Windows) or Cron (Linux)

**Linux — run daily at 2am:**

```bash
0 2 * * * /usr/bin/python3 /path/to/backup.py
```

**Windows Task Scheduler:**
Create a basic task → trigger daily → action: `python C:\path\to\backup.py`

## Author

Daniel Vargas — MikroTik Certified Network Engineer (MTCINE)  
[Upwork Profile](https://www.upwork.com/freelancers/~01c1996b74e4505213?mp_source=share)
[LinkedIn](www.linkedin.com/in/daniel-vargas-avila)
