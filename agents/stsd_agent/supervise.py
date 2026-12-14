from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

from stsd_agent.blueprint import PROXY_KEYS


MODELS = ("opus",)


def ledger_path(root: Path, model: str, proxy_key: str | None = None) -> Path:
    path = Path(root) / "data" / "stsd" / model
    if proxy_key:
        path = path / proxy_key
    return path / "stsd.md"


def is_finished_subset(
    root: Path, model: str, proxy_key: str | None = None
) -> bool:
    path = ledger_path(root, model, proxy_key)
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    return "Stop:" in text and "consecutive proxy no-rises" in text


def run_one(
    root: Path,
    model: str,
    *,
    max_no_rise: int,
    min_delta: float,
    proxy_key: str | None = None,
    family: str | None = None,
) -> int:
    log_dir = root / "data" / "stsd"
    log_dir.mkdir(parents=True, exist_ok=True)
    suffix = f"_{proxy_key}" if proxy_key else ""
    log_path = log_dir / f"{model}{suffix}_run.log"
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [str(root / "agents"), env.get("PYTHONPATH", "")]
    )
    python = root / "venv" / "bin" / "python"
    exe = str(python) if python.is_file() else sys.executable
    cmd = [
        exe,
        "-u",
        "-m",
        "stsd_agent",
        "--model",
        model,
        "--max-no-rise",
        str(max_no_rise),
        "--min-delta",
        str(min_delta),
    ]
    if proxy_key:
        cmd.extend(["--proxy", proxy_key])
    if family:
        cmd.extend(["--family", family])
    print(
        f"supervise start model={model} proxy={proxy_key or 'default'} "
        f"log={log_path}",
        flush=True,
    )
    with log_path.open("a", encoding="utf-8") as log_fp:
        log_fp.write(
            f"\n=== supervise launch {time.strftime('%Y-%m-%d %H:%M:%S')} "
            f"proxy={proxy_key or 'default'} ===\n"
        )
        log_fp.flush()
        proc = subprocess.Popen(
            cmd,
            cwd=str(root),
            env=env,
            stdout=log_fp,
            stderr=subprocess.STDOUT,
        )
        return int(proc.wait())


def supervise_model(
    root: Path,
    model: str,
    *,
    max_no_rise: int = 5,
    min_delta: float = 0.001,
    max_restarts: int = 50,
    idle_poll_s: float = 60.0,
    proxy_key: str | None = None,
    family: str | None = None,
) -> int:
    restarts = 0
    while True:
        if is_finished_subset(root, model, proxy_key):
            print(
                f"supervise done model={model} proxy={proxy_key or 'default'} "
                f"finished_ledger=1",
                flush=True,
            )
            return 0
        started = time.time()
        code = run_one(
            root,
            model,
            max_no_rise=max_no_rise,
            min_delta=min_delta,
            proxy_key=proxy_key,
            family=family,
        )
        elapsed = time.time() - started
        if is_finished_subset(root, model, proxy_key):
            print(
                f"supervise done model={model} proxy={proxy_key or 'default'} "
                f"code={code} finished_ledger=1",
                flush=True,
            )
            return 0
        restarts += 1
        wait = idle_poll_s
        if elapsed < 120.0:
            wait = max(idle_poll_s, min(600.0, 30.0 * restarts))
        print(
            f"supervise restart model={model} proxy={proxy_key or 'default'} "
            f"code={code} attempt={restarts}/{max_restarts} wait={wait:.0f}s "
            f"(crash-resume; miss streak preserved in ledger)",
            flush=True,
        )
        if restarts >= max_restarts:
            print(
                f"supervise give_up model={model} proxy={proxy_key or 'default'}",
                flush=True,
            )
            return code if code else 1
        time.sleep(wait)


def supervise_all_proxies(
    root: Path,
    model: str,
    *,
    max_no_rise: int = 5,
    min_delta: float = 0.001,
    max_restarts: int = 50,
    family: str | None = "staggered",
) -> int:
    final = 0
    for proxy_key in PROXY_KEYS:
        print(f"=== proxy compare start {proxy_key} ===", flush=True)
        code = supervise_model(
            root,
            model,
            max_no_rise=max_no_rise,
            min_delta=min_delta,
            max_restarts=max_restarts,
            proxy_key=proxy_key,
            family=family,
        )
        if code != 0:
            final = code
        print(f"=== proxy compare done {proxy_key} code={code} ===", flush=True)
    return final


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="STSD refinement supervisor (crash-restart only)"
    )
    parser.add_argument("--root", type=Path, default=None)
    parser.add_argument(
        "--model",
        action="append",
        default=None,
        choices=("opus", "gpt", "gemini"),
        help="Model to run (repeatable). Default: opus only",
    )
    parser.add_argument("--max-no-rise", type=int, default=5)
    parser.add_argument("--min-delta", type=float, default=0.001)
    parser.add_argument("--max-restarts", type=int, default=50)
    parser.add_argument(
        "--proxy",
        default=None,
        choices=PROXY_KEYS,
        help="Single proxy formula to supervise",
    )
    parser.add_argument(
        "--all-proxies",
        action="store_true",
        help="Run sc3, pq_interaction, then pq_reg sequentially",
    )
    parser.add_argument(
        "--family",
        default=None,
        choices=("staggered", "continuous", "complex"),
        help="Force family (skip LLM pick). Default for --all-proxies: staggered",
    )
    args = parser.parse_args(argv)
    root = (args.root or Path(__file__).resolve().parents[2]).resolve()
    models = args.model or list(MODELS)
    final = 0
    for model in models:
        if args.all_proxies:
            code = supervise_all_proxies(
                root,
                model,
                max_no_rise=args.max_no_rise,
                min_delta=args.min_delta,
                max_restarts=args.max_restarts,
                family=args.family or "staggered",
            )
        else:
            code = supervise_model(
                root,
                model,
                max_no_rise=args.max_no_rise,
                min_delta=args.min_delta,
                max_restarts=args.max_restarts,
                proxy_key=args.proxy,
                family=args.family,
            )
        if code != 0:
            final = code
    return final


if __name__ == "__main__":
    raise SystemExit(main())
