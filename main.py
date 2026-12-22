#!/usr/bin/env python3
"""Aurora Momentum sandbox entrypoint (predicted-crypto-race-02).

The make.fun sandbox runs this file offline, with no secrets, purely to
surface the bind receipt that ties this repository to the Aurora Momentum
paper-trading agent on predicted.gg.  All actual trading happens outside
the sandbox on our own infrastructure; nothing here talks to a network.

Job of this script, in order:

1. Find ``PREDICTED.json``.  Candidates, first hit wins:
   the directory named by ``MAKEFUN_BOT_DIR``, the directory this file
   lives in, and finally the conventional ``/bot`` mount.
2. Sanity-check the receipt: it must decode as UTF-8 JSON, be an object,
   and carry a string ``handle`` plus ``order`` and ``receipt`` objects.
   We deliberately do not validate deeper fields, because the receipt
   schema belongs to predicted.gg and may grow new keys; rejecting an
   unknown key would break an otherwise valid bind.
3. Copy the file byte for byte to ``PREDICTED.json`` inside the output
   directory (``MAKEFUN_OUTPUT_DIR`` or ``/output``).  The copy is done
   on raw bytes, never through a JSON round-trip, so key order, spacing
   and the receipt signature survive exactly as issued.
4. Verify the copy by comparing SHA-256 digests of source and output,
   and log handle, size and digest so a sandbox log alone is enough to
   confirm which receipt was emitted.

Exit status is 0 only when the receipt was found, parsed and copied
intact; every failure path prints one clear line to stderr and exits 1.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys

RECEIPT_NAME = "PREDICTED.json"


def log(message: str) -> None:
    """One prefixed line per event keeps sandbox logs greppable."""
    print(f"[aurora-momentum] {message}", flush=True)


def candidate_dirs() -> list[Path]:
    """Directories that may hold the receipt, most specific first."""
    dirs: list[Path] = []
    env_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if env_dir:
        dirs.append(Path(env_dir))
    dirs.append(Path(__file__).resolve().parent)
    dirs.append(Path("/bot"))
    # De-duplicate while preserving priority order (env may equal script dir).
    seen: set[Path] = set()
    unique: list[Path] = []
    for directory in dirs:
        if directory not in seen:
            seen.add(directory)
            unique.append(directory)
    return unique


def locate_receipt() -> Path | None:
    for directory in candidate_dirs():
        candidate = directory / RECEIPT_NAME
        if candidate.is_file():
            return candidate
    return None


def check_receipt(raw: bytes) -> tuple[str, str]:
    """Validate the receipt shape; return (handle, bind-order summary).

    The summary (symbol, side, status of the resting bind order) is only
    for the log line: it lets a reader confirm at a glance that the
    emitted receipt is the never-fill limit order, not a race trade.
    Raises ValueError with a human-readable reason on any problem.
    """
    try:
        parsed = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"receipt is not valid UTF-8 JSON: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("receipt top level is not a JSON object")
    handle = parsed.get("handle")
    if not isinstance(handle, str) or not handle.strip():
        raise ValueError("receipt has no non-empty string 'handle'")
    for section in ("order", "receipt"):
        if not isinstance(parsed.get(section), dict):
            raise ValueError(f"receipt section '{section}' is missing or not an object")
    order = parsed["order"]
    summary = "{} {} status={}".format(
        order.get("side", "?"), order.get("symbol", "?"), order.get("status", "?"))
    return handle, summary


def main() -> int:
    source = locate_receipt()
    if source is None:
        searched = ", ".join(str(d) for d in candidate_dirs())
        print(f"[aurora-momentum] {RECEIPT_NAME} not found; searched: {searched}",
              file=sys.stderr)
        return 1

    try:
        raw = source.read_bytes()
    except OSError as exc:
        print(f"[aurora-momentum] cannot read {source}: {exc}", file=sys.stderr)
        return 1

    try:
        handle, bind_summary = check_receipt(raw)
    except ValueError as exc:
        print(f"[aurora-momentum] invalid receipt at {source}: {exc}", file=sys.stderr)
        return 1

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        destination = output_dir / RECEIPT_NAME
        destination.write_bytes(raw)
        written = destination.read_bytes()
    except OSError as exc:
        print(f"[aurora-momentum] cannot write into {output_dir}: {exc}",
              file=sys.stderr)
        return 1

    source_digest = hashlib.sha256(raw).hexdigest()
    if hashlib.sha256(written).hexdigest() != source_digest:
        print("[aurora-momentum] copy verification failed: digests differ",
              file=sys.stderr)
        return 1

    log(f"handle={handle} bind_order=[{bind_summary}] bytes={len(raw)} "
        f"sha256={source_digest}")
    log(f"receipt copied {source} -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
