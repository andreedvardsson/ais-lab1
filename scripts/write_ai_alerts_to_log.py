#!/usr/bin/env python3
"""Write AI anomaly alerts as JSON lines for Wazuh agent collection."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def build_log_entry(alert: dict) -> dict:
    details = alert.get("details", {})
    severity = alert.get("severity", "unknown")
    event_count = details.get("event_count", 0)
    entry = {
        "ai_detector": True,
        "severity": severity,
        "event_count": event_count,
        "anomaly_score": details.get("anomaly_score"),
        "zscore": details.get("zscore"),
        "source_timestamp": alert.get("timestamp"),
        "message": f"AI anomaly detection: {severity} - {event_count} events",
    }
    src_ip = details.get("src_ip") or details.get("srcip") or details.get("source_ip")
    if src_ip:
        entry["srcip"] = src_ip
    return entry


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="active_alerts.json")
    parser.add_argument("--log-file", default="/var/log/ai-anomaly-detector.log")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    alerts = json.loads(Path(args.input).read_text(encoding="utf-8"))
    log_path = Path(args.log_file)

    with log_path.open("a", encoding="utf-8") as f:
        for alert in alerts:
            f.write(json.dumps(build_log_entry(alert), ensure_ascii=False) + "\n")

    print(f"Wrote {len(alerts)} AI alerts to {log_path}")


if __name__ == "__main__":
    main()
