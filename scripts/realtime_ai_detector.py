#!/usr/bin/env python3
"""Near-real-time SSH anomaly detector for the VG extension.

The batch detector analyses exported Wazuh alerts. This script is intentionally
lighter: it can tail auth.log or replay a test file, keep a sliding window of
failed SSH logins per source IP, and emit JSON alerts that the Wazuh agent can
collect from /var/log/ai-anomaly-detector.log.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
from typing import TextIO

FAILED_SSH_RE = re.compile(
    r"^(?P<ts>\S+\s+\d+\s+\d+:\d+:\d+).*Failed password(?: for invalid user| for)? (?P<user>\S+) from (?P<srcip>(?:\d{1,3}\.){3}\d{1,3})"
)
ISO_RE = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:[+-]\d{2}:\d{2}|Z)).*Failed password(?: for invalid user| for)? (?P<user>\S+) from (?P<srcip>(?:\d{1,3}\.){3}\d{1,3})"
)


def parse_timestamp(raw: str) -> datetime:
    if "T" in raw:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    current_year = datetime.now().year
    parsed = datetime.strptime(f"{current_year} {raw}", "%Y %b %d %H:%M:%S")
    return parsed.replace(tzinfo=timezone.utc)


def parse_failed_ssh(line: str) -> dict | None:
    match = ISO_RE.search(line) or FAILED_SSH_RE.search(line)
    if not match:
        return None
    return {
        "timestamp": parse_timestamp(match.group("ts")),
        "srcip": match.group("srcip"),
        "user": match.group("user"),
        "raw": line.rstrip(),
    }


def build_alert(event: dict, failures: int, window_seconds: int, rule_threshold: int, first_seen: datetime) -> dict:
    elapsed = max((event["timestamp"] - first_seen).total_seconds(), 1)
    velocity = failures / elapsed
    risk_score = round(min(1.0, (failures / rule_threshold) + min(0.4, velocity)), 3)
    return {
        "ai_detector": True,
        "detection_mode": "near_real_time",
        "event_type": "ssh_bruteforce_early_warning",
        "severity": "critical" if failures >= 3 else "high",
        "srcip": event["srcip"],
        "user": event["user"],
        "failures": failures,
        "window_seconds": window_seconds,
        "rule_baseline": "Wazuh rule 100001 triggers at 5 failures in 120 seconds",
        "risk_score": risk_score,
        "source_timestamp": event["timestamp"].isoformat(),
        "message": f"Near-real-time AI detected SSH anomaly from {event['srcip']} after {failures} failures",
    }


class RealtimeSSHDetector:
    def __init__(self, window_seconds: int, ai_threshold: int, rule_threshold: int) -> None:
        self.window_seconds = window_seconds
        self.ai_threshold = ai_threshold
        self.rule_threshold = rule_threshold
        self.events: dict[str, deque[dict]] = defaultdict(deque)
        self.alerted: set[str] = set()

    def process_line(self, line: str) -> dict | None:
        event = parse_failed_ssh(line)
        if not event:
            return None

        queue = self.events[event["srcip"]]
        queue.append(event)
        cutoff = event["timestamp"].timestamp() - self.window_seconds
        while queue and queue[0]["timestamp"].timestamp() < cutoff:
            queue.popleft()

        if len(queue) >= self.ai_threshold and event["srcip"] not in self.alerted:
            self.alerted.add(event["srcip"])
            return build_alert(
                event,
                failures=len(queue),
                window_seconds=self.window_seconds,
                rule_threshold=self.rule_threshold,
                first_seen=queue[0]["timestamp"],
            )
        return None


def iter_lines(path: str | None, follow: bool) -> TextIO:
    if not path or path == "-":
        return sys.stdin
    handle = Path(path).open(encoding="utf-8")
    if follow:
        handle.seek(0, 2)
    return handle


def write_alert(alert: dict, output: Path | None) -> None:
    line = json.dumps(alert, ensure_ascii=False)
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    print(line)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="-", help="auth.log path or '-' for stdin")
    parser.add_argument("--output", default="", help="JSONL output, e.g. /var/log/ai-anomaly-detector.log")
    parser.add_argument("--window-seconds", type=int, default=120)
    parser.add_argument("--ai-threshold", type=int, default=3)
    parser.add_argument("--rule-threshold", type=int, default=5)
    parser.add_argument("--follow", action="store_true", help="tail the input file")
    parser.add_argument("--sleep", type=float, default=1.0)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    detector = RealtimeSSHDetector(args.window_seconds, args.ai_threshold, args.rule_threshold)
    output = Path(args.output) if args.output else None
    handle = iter_lines(args.input, args.follow)

    try:
        while True:
            line = handle.readline()
            if not line:
                if args.follow:
                    time.sleep(args.sleep)
                    continue
                break
            alert = detector.process_line(line)
            if alert:
                write_alert(alert, output)
    finally:
        if handle is not sys.stdin:
            handle.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
