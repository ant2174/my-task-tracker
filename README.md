# Personal task tracker (empty template)

A small local task tracker: Python standard library plus SQLite, no installs, no accounts, nothing leaves your computer.
This repository contains **code only**. There is no data in it. Each tracker creates its own empty database the first time it starts.

## Two versions

| Folder | What it is | Default port |
|---|---|---|
| `tracker-v2/` | The newer one: Today planner, Board, Day log, Breakdown (chains of steps, routines, links between projects, attachments), Questions, People, Resources. | 8000 |
| `tracker-classic/` | The earlier, simpler version. | 8001 |

## Run it

Needs Python 3.9 or newer (on a Mac: `python3 --version`).

```bash
cd tracker-v2
TRACKER_PORT=8000 python3 tracker.py
```

Then open http://localhost:8000. For the classic version use `cd tracker-classic` and `TRACKER_PORT=8001`.
Stop with Ctrl+C. The data lives in a `tracker.db` file next to the code. It is created on first run and is git-ignored.

## Keeping it private

- Do not commit `tracker.db`, `backups/` or `attachments/`. The `.gitignore` already blocks them.
- Use the in-app **Backup** button to copy your data. Keep those backups out of this repository.
- To move your own data between computers, copy `tracker.db` yourself (USB, private cloud), never through the repo.
