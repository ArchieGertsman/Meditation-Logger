import argparse
import os
import select
import sys
import termios
import time
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from pathlib import Path

from pynput.keyboard import Key, KeyCode, Listener

from meditation_logger import __version__


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Log keypress timestamps during a meditation session."
    )
    parser.add_argument(
        "-d", "--duration",
        type=float,
        default=10.0,
        help="Session duration in minutes (default: 10)",
    )
    parser.add_argument(
        "-o", "--output-dir",
        type=Path,
        default=Path("./sessions"),
        help="Output directory (default: ./sessions)",
    )
    parser.add_argument(
        "-p", "--print",
        action="store_true",
        help="Print each timestamp to stdout after keypress",
    )
    return parser.parse_args()


def session_path(output_dir: Path, start: datetime, duration: float) -> Path:
    return output_dir / (
        f"meditation-v{__version__}-"
        f"{start.strftime('%Y-%m-%dT%H_%M_%S')}-"
        f"{duration:.0f}m.txt"
    )


@contextmanager
def raw_input_mode():
    fd = sys.stdin.fileno()
    old = None
    if sys.stdin.isatty():
        old = termios.tcgetattr(fd)
        new = termios.tcgetattr(fd)
        new[3] &= ~termios.ICANON
        termios.tcsetattr(fd, termios.TCSADRAIN, new)
    try:
        yield
    finally:
        if old is not None:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


def make_on_press(timestamps: list, start_tick: float, active: list, print_enabled: bool):
    def on_press(key: KeyCode | Key):
        if not active[0]:
            return False
        if key != Key.space:
            return
        elapsed = int((time.monotonic() - start_tick) * 1000)
        timestamps.append(elapsed)
        if print_enabled:
            print(elapsed, flush=True)
    return on_press


def poll_stdin(fd: int, timeout: float) -> bool:
    r, _, _ = select.select([sys.stdin], [], [], timeout)
    if not r:
        return False
    data = os.read(fd, 4096)
    return not data or any(b == 0x04 for b in data)


def prompt_save(timestamps: list[int], path: Path, elapsed: timedelta):
    if not timestamps:
        print("\nNo events recorded.", file=sys.stderr)
        return

    print(
        f"\nSession ended — {len(timestamps)} events over {elapsed.total_seconds():.0f}s.",
        file=sys.stderr,
    )
    print("Save session? (y/N): ", file=sys.stderr, end="", flush=True)
    answer = sys.stdin.readline().strip().lower()

    if answer == "y":
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(str(t) for t in timestamps) + "\n")
        print(f"Saved: {path}", file=sys.stderr)
    else:
        print("Discarded.", file=sys.stderr)


def main():
    args = parse_args()
    duration_s = args.duration * 60.0
    output_dir = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamps: list[int] = []
    start_wall = datetime.now(timezone.utc)
    start_tick = time.monotonic()
    active = [True]
    path = session_path(output_dir, start_wall, args.duration)

    on_press = make_on_press(timestamps, start_tick, active, args.print)
    listener = Listener(on_press=on_press)
    listener.start()

    fd = sys.stdin.fileno()

    try:
        with raw_input_mode():
            print(
                f"Session started — {args.duration:.0f} min. "
                f"Press Space to log, Ctrl+C or Ctrl+D to end early.",
                file=sys.stderr,
            )
            while active[0]:
                if time.monotonic() - start_tick >= duration_s:
                    break
                if poll_stdin(fd, 0.1):
                    break
    except KeyboardInterrupt:
        pass
    finally:
        active[0] = False
        listener.stop()
        listener.join()

        elapsed = timedelta(seconds=time.monotonic() - start_tick)
        prompt_save(timestamps, path, elapsed)
