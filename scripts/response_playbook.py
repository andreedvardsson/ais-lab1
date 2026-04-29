#!/usr/bin/env python3
"""Wazuh active response playbook for Lab 1 Del 4.

Wazuh 4.x sends active response events as JSON on stdin. This script reads that
payload, extracts the rule and source context, and writes an incident record that
documents the detect, analyse, act and report workflow.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_REPORT_LOG = "/var/ossec/logs/lab1-response-playbook.jsonl"
DEFAULT_AR_LOG = "/var/ossec/logs/active-responses.log"

SOURCE_IP_FIELDS = ("srcip", "src_ip", "source.ip", "source_ip", "ip")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_payload(stdin_text: str) -> dict[str, Any]:
    if not stdin_text.strip():
        raise ValueError("No JSON payload received on stdin")
    payload = json.loads(stdin_text)
    if not isinstance(payload, dict):
        raise ValueError("Active response payload must be a JSON object")
    return payload


def get_nested(data: dict[str, Any], dotted_key: str) -> Any:
    current: Any = data
    for key in dotted_key.split("."):
        if not isinstance(current, dict) or key not in current:
            return None
        current = current[key]
    return current


def extract_alert(payload: dict[str, Any]) -> dict[str, Any]:
    parameters = payload.get("parameters", {})
    if not isinstance(parameters, dict):
        return {}
    alert = parameters.get("alert", {})
    return alert if isinstance(alert, dict) else {}


def extract_source_ip(alert: dict[str, Any]) -> str | None:
    data = alert.get("data", {})
    if isinstance(data, dict):
        for field in SOURCE_IP_FIELDS:
            value = get_nested(data, field)
            if value:
                return str(value)

    for field in SOURCE_IP_FIELDS:
        value = get_nested(alert, field)
        if value:
            return str(value)

    full_log = str(alert.get("full_log", ""))
    match = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", full_log)
    return match.group(0) if match else None


def rule_context(alert: dict[str, Any]) -> dict[str, Any]:
    rule = alert.get("rule", {})
    if not isinstance(rule, dict):
        rule = {}

    return {
        "id": str(rule.get("id", "unknown")),
        "level": int(rule.get("level", 0) or 0),
        "description": str(rule.get("description", "unknown")),
        "groups": rule.get("groups", []),
        "mitre": rule.get("mitre", {}),
    }


def decide_response(command: str, rule: dict[str, Any], source_ip: str | None) -> dict[str, Any]:
    rule_id = rule["id"]
    level = rule["level"]

    if command == "delete":
        return {
            "phase": "release",
            "action": "close_temporary_response",
            "automated": True,
            "timeout_seconds": 0,
            "human_review_required": False,
            "reason": "Wazuh timeout expired for this active response.",
        }

    if rule_id == "100001":
        return {
            "phase": "containment",
            "action": "block_source_ip_with_firewall_drop",
            "automated": True,
            "timeout_seconds": 600,
            "human_review_required": False,
            "reason": "Custom SSH brute force rule detected five failed attempts in 120 seconds.",
        }

    if rule_id == "100002" or level >= 12:
        return {
            "phase": "escalation",
            "action": "block_source_ip_and_escalate_incident",
            "automated": True,
            "timeout_seconds": 1800,
            "human_review_required": True,
            "reason": "High severity alert or possible successful login after brute force.",
        }

    if rule_id == "100010":
        return {
            "phase": "ai_triage",
            "action": "create_critical_ai_incident",
            "automated": True,
            "timeout_seconds": 0,
            "human_review_required": True,
            "reason": "Critical AI anomaly returned to Wazuh.",
        }

    if rule_id == "100011":
        return {
            "phase": "ai_investigation",
            "action": "create_high_ai_investigation",
            "automated": True,
            "timeout_seconds": 0,
            "human_review_required": False,
            "reason": "High AI anomaly returned to Wazuh.",
        }

    if source_ip and level >= 10:
        return {
            "phase": "generic_containment",
            "action": "review_high_severity_source_ip",
            "automated": True,
            "timeout_seconds": 0,
            "human_review_required": True,
            "reason": "High severity alert with source IP.",
        }

    return {
        "phase": "report_only",
        "action": "record_incident_context",
        "automated": True,
        "timeout_seconds": 0,
        "human_review_required": False,
        "reason": "Alert recorded for audit trail.",
    }


def build_incident(payload: dict[str, Any]) -> dict[str, Any]:
    command = str(payload.get("command", "add"))
    alert = extract_alert(payload)
    rule = rule_context(alert)
    source_ip = extract_source_ip(alert)
    response = decide_response(command, rule, source_ip)

    agent = alert.get("agent", {})
    if not isinstance(agent, dict):
        agent = {}

    return {
        "timestamp": utc_now(),
        "active_response_command": command,
        "workflow": {
            "detect": {
                "rule_id": rule["id"],
                "rule_level": rule["level"],
                "description": rule["description"],
                "groups": rule["groups"],
            },
            "analyse": {
                "agent": agent.get("name", "unknown"),
                "source_ip": source_ip or "not_available",
                "mitre": rule["mitre"],
            },
            "act": response,
            "report": {
                "report_log": os.environ.get("LAB1_RESPONSE_LOG", DEFAULT_REPORT_LOG),
                "active_response_log": os.environ.get("LAB1_AR_LOG", DEFAULT_AR_LOG),
            },
        },
    }


def append_json_line(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def append_ar_line(path: Path, incident: dict[str, Any]) -> None:
    workflow = incident["workflow"]
    detect = workflow["detect"]
    analyse = workflow["analyse"]
    act = workflow["act"]
    line = (
        f"{incident['timestamp']} lab1-response-playbook: "
        f"rule={detect['rule_id']} level={detect['rule_level']} "
        f"agent={analyse['agent']} srcip={analyse['source_ip']} "
        f"phase={act['phase']} action={act['action']} "
        f"human_review={act['human_review_required']}"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-log", default=os.environ.get("LAB1_RESPONSE_LOG", DEFAULT_REPORT_LOG))
    parser.add_argument("--active-response-log", default=os.environ.get("LAB1_AR_LOG", DEFAULT_AR_LOG))
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        payload = load_payload(sys.stdin.read())
        incident = build_incident(payload)
        if not args.dry_run:
            append_json_line(Path(args.report_log), incident)
            append_ar_line(Path(args.active_response_log), incident)
        print(json.dumps(incident, ensure_ascii=False))
        return 0
    except Exception as exc:  # Wazuh should get a clean failure, not a traceback.
        error = {"timestamp": utc_now(), "error": str(exc)}
        print(json.dumps(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
