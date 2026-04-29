#!/usr/bin/env python3
"""Generate severity-ranked alerts from anomaly detector output."""

from __future__ import annotations

import argparse
import json
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler("alerts.log"), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

ALERT_THRESHOLDS = {
    "critical": {"zscore": 3.0, "isolation_score": -0.3},
    "high": {"zscore": 2.5, "isolation_score": -0.2},
    "medium": {"zscore": 2.0, "isolation_score": -0.1},
}


def classify_alert(zscore: float, isolation_score: float) -> str | None:
    """Classify anomaly severity from z-score and Isolation Forest score."""
    for level, thresholds in ALERT_THRESHOLDS.items():
        if abs(zscore) >= thresholds["zscore"] or isolation_score <= thresholds[
            "isolation_score"
        ]:
            return level
    return None


def create_alert(timestamp, severity: str, details: dict) -> dict:
    """Create a structured alert record."""
    return {
        "timestamp": str(timestamp),
        "severity": severity,
        "detected_at": datetime.now().isoformat(),
        "details": details,
    }


def optional_source_ip(row: pd.Series) -> str | None:
    if "top_src_ip" not in row:
        return None
    value = row["top_src_ip"]
    if pd.isna(value) or str(value) == "unknown":
        return None
    return str(value)


def write_alerts_to_file(alerts: list[dict], filepath: Path) -> None:
    """Write generated alerts to JSON."""
    filepath.write_text(json.dumps(alerts, indent=2, default=str), encoding="utf-8")
    logger.info("Wrote %s alerts to %s", len(alerts), filepath)


def process_anomaly_results(csv_path: Path) -> list[dict]:
    """Read anomaly results and produce prioritized alerts."""
    df = pd.read_csv(csv_path, index_col=0, parse_dates=True)
    alerts = []

    for idx, row in df.iterrows():
        severity = classify_alert(row["event_count_zscore"], row["anomaly_score"])
        if not severity:
            continue

        details = {
            "event_count": int(row["event_count"]),
            "avg_severity": round(row["avg_severity"], 2),
            "unique_ips": int(row["unique_ips"]),
            "anomaly_score": round(row["anomaly_score"], 4),
            "zscore": round(row["event_count_zscore"], 2),
        }
        src_ip = optional_source_ip(row)
        if src_ip:
            details["src_ip"] = src_ip

        alert = create_alert(
            idx,
            severity,
            details,
        )
        alerts.append(alert)
        logger.warning(
            "[%s] Anomaly at %s: %s events, z=%.2f",
            severity.upper(),
            idx,
            int(row["event_count"]),
            row["event_count_zscore"],
        )

    return alerts


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="anomaly_results.csv")
    parser.add_argument("--output", default="active_alerts.json")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    alerts = process_anomaly_results(Path(args.input))
    write_alerts_to_file(alerts, Path(args.output))

    print(f"\nGenerated {len(alerts)} alerts")
    for alert in alerts:
        print(
            f"  [{alert['severity'].upper()}] {alert['timestamp']} - "
            f"{alert['details']['event_count']} events"
        )


if __name__ == "__main__":
    main()
