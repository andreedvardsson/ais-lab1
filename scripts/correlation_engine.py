#!/usr/bin/env python3
"""Correlate Wazuh alerts from multiple data sources for the VG extension."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SSH_RULES = {"5760", "100001"}
FIM_RULES = {"550", "554", "100550"}
AI_RULES = {"100010", "100011", "100012"}


def parse_time(value: str) -> datetime | None:
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    if normalized.endswith("+0000"):
        normalized = normalized[:-5] + "+00:00"
    try:
        return datetime.fromisoformat(normalized)
    except ValueError:
        return None


def iter_alerts(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    hits = data.get("hits", {}).get("hits", []) if isinstance(data, dict) else data
    alerts = []
    for hit in hits:
        src = hit.get("_source", hit)
        rule = src.get("rule", {}) or {}
        data_fields = src.get("data", {}) or {}
        alerts.append(
            {
                "timestamp": parse_time(str(src.get("timestamp", ""))),
                "rule_id": str(rule.get("id", "")),
                "description": rule.get("description", ""),
                "srcip": data_fields.get("srcip") or data_fields.get("src_ip") or "unknown",
                "location": src.get("location", ""),
                "raw": src,
            }
        )
    return [alert for alert in alerts if alert["timestamp"]]


def find_correlations(alerts: list[dict[str, Any]], window_seconds: int) -> list[dict[str, Any]]:
    correlated = []
    ssh = [a for a in alerts if a["rule_id"] in SSH_RULES]
    fim = [a for a in alerts if a["rule_id"] in FIM_RULES]
    ai = [a for a in alerts if a["rule_id"] in AI_RULES]

    for ssh_alert in ssh:
        related_fim = [
            f for f in fim if abs((f["timestamp"] - ssh_alert["timestamp"]).total_seconds()) <= window_seconds
        ]
        related_ai = [
            a for a in ai if abs((a["timestamp"] - ssh_alert["timestamp"]).total_seconds()) <= window_seconds
        ]
        if not related_fim:
            continue

        sources = ["auth.log", "fim/syscheck"]
        if related_ai:
            sources.append("ai-anomaly-detector.log")

        correlated.append(
            {
                "ai_detector": True,
                "correlation_type": "multi_source_incident",
                "severity": "critical" if related_ai else "high",
                "srcip": ssh_alert["srcip"],
                "window_seconds": window_seconds,
                "source_rules": sorted({ssh_alert["rule_id"], *(f["rule_id"] for f in related_fim), *(a["rule_id"] for a in related_ai)}),
                "sources": sources,
                "first_seen": min([ssh_alert["timestamp"], *(f["timestamp"] for f in related_fim), *(a["timestamp"] for a in related_ai)]).isoformat(),
                "last_seen": max([ssh_alert["timestamp"], *(f["timestamp"] for f in related_fim), *(a["timestamp"] for a in related_ai)]).isoformat(),
                "message": "Multi-source correlation: SSH anomaly and FIM activity in same incident window",
            }
        )
    return correlated


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Wazuh OpenSearch export or JSON alert list")
    parser.add_argument("--window-seconds", type=int, default=600)
    parser.add_argument("--output", default="correlated_incidents.json")
    parser.add_argument("--wazuh-log", default="", help="Optional JSONL file for Wazuh agent collection")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    alerts = iter_alerts(Path(args.input))
    incidents = find_correlations(alerts, args.window_seconds)

    Path(args.output).write_text(json.dumps(incidents, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.wazuh_log:
        with Path(args.wazuh_log).open("a", encoding="utf-8") as f:
            for incident in incidents:
                f.write(json.dumps(incident, ensure_ascii=False) + "\n")

    print(f"Analysed {len(alerts)} alerts, created {len(incidents)} correlated incidents")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
