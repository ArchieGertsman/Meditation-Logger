# meditation-logger

Log keypress timestamps during meditation sessions. Each keypress records milliseconds since session start. Output is one timestamp per line.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

```bash
medlog -d 10       # 10-minute session
medlog -d 5 -p     # 5 minutes, print timestamps live
```

Start with a short test: `medlog -d 1 -p`

End a session early with Ctrl+C or Ctrl+D.

## Output

Files are saved to `./sessions/meditation-v{version}-{start_iso}-{duration}m.txt`, one `timestamp_ms` per line.

## macOS note

Keyboard capture requires **Accessibility** permission. Grant it to your terminal app in System Settings → Privacy & Security → Accessibility. Without it, the script runs but logs no events.


