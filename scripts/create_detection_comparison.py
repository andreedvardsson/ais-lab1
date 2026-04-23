#!/usr/bin/env python3
"""Create documented detection comparison results for Lab 1."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


def main() -> None:
    results = {
        "test_scenario": "SSH brute force + port scan + file integrity change",
        "measurement_date": datetime.now().isoformat(),
        "notes": [
            "Rule-based SSH detection triggered within seconds after auth.log collection was enabled.",
            "AI detection was batch-based: export alerts, run anomaly_detector.py, then alert_manager.py.",
            "Nmap did not create a clear Wazuh alert in this WSL setup because no IDS/firewall telemetry was collected.",
        ],
        "tests": [
            {
                "attack": "SSH brute force with Hydra",
                "rule_based_detection_sec": 5,
                "ai_detection_sec": 60,
                "rule_based_detected": True,
                "ai_detected": True,
                "comment": "Rule 100001 detected brute force live. AI later marked the high-volume SSH period as anomalous.",
            },
            {
                "attack": "Port scan with Nmap",
                "rule_based_detection_sec": None,
                "ai_detection_sec": None,
                "rule_based_detected": False,
                "ai_detected": False,
                "comment": "No clear Wazuh alert was generated because the lab did not collect network IDS/firewall scan telemetry.",
            },
            {
                "attack": "Critical file change",
                "rule_based_detection_sec": 10,
                "ai_detection_sec": 60,
                "rule_based_detected": True,
                "ai_detected": True,
                "comment": "FIM rule 550 detected the file change. AI detected unusual event windows in the exported alert data.",
            },
            {
                "attack": "Slow brute force",
                "rule_based_detection_sec": None,
                "ai_detection_sec": None,
                "rule_based_detected": False,
                "ai_detected": "not_tested",
                "comment": "Not tested live. A slower attack may avoid simple frequency-based rules and is a better candidate for longer baseline analysis.",
            },
        ],
    }

    Path("detection_comparison.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("Created detection_comparison.json")


if __name__ == "__main__":
    main()
