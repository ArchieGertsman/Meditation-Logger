# AGENTS.md — meditation-logger

## Stack

Python 3.14 via pyenv. Single `meditation_logger/` package.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Commands

| What | Command |
|---|---|
| Run a session | `medlog -d 10 -p` |
| Run via `python -m` | `python -m meditation_logger -d 5` |
| Add deps | `pip install <pkg>` then add to `pyproject.toml` |

## macOS quirk

Keyboard capture via `pynput` requires **Accessibility** permission. Grant it to the terminal app (or Python) in System Settings → Privacy & Security → Accessibility. Without it, the script runs but logs zero events.

## Output

Files go to `./sessions/meditation-v{version}-{start_iso}-{duration}m.txt`, one `timestamp_ms` per line.

## Entrypoints

- `meditation_logger/cli.py`: `main()` — arg parsing, session loop, file write
- `meditation_logger/__main__.py`: `python -m` shim
