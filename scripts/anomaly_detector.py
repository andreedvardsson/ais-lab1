#!/usr/bin/env python3
"""AI-supported anomaly detection for exported Wazuh alerts."""

from __future__ import annotations

import argparse
import json
import warnings
from pathlib import Path

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")


def most_common_value(series: pd.Series) -> str:
    values = series.dropna()
    values = values[values.astype(str) != "unknown"]
    if values.empty:
        return "unknown"
    return str(values.mode().iloc[0])


def load_alerts(filepath: Path) -> pd.DataFrame:
    """Load Wazuh OpenSearch export and normalize alert fields."""
    with filepath.open(encoding="utf-8") as f:
        data = json.load(f)

    hits = data.get("hits", {}).get("hits", [])
    records = []
    for hit in hits:
        src = hit.get("_source", {})
        rule = src.get("rule", {}) or {}
        alert_data = src.get("data", {}) or {}
        agent = src.get("agent", {}) or {}

        records.append(
            {
                "timestamp": src.get("timestamp", ""),
                "rule_id": int(rule.get("id", 0) or 0),
                "rule_level": int(rule.get("level", 0) or 0),
                "description": rule.get("description", ""),
                "src_ip": alert_data.get("srcip", "unknown"),
                "dst_port": int(alert_data.get("dstport", 0) or 0),
                "agent": agent.get("name", "unknown"),
            }
        )

    df = pd.DataFrame(records)
    if df.empty:
        return pd.DataFrame(
            columns=[
                "timestamp",
                "rule_id",
                "rule_level",
                "description",
                "src_ip",
                "dst_port",
                "agent",
            ]
        )

    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df.dropna(subset=["timestamp"])


def extract_features(df: pd.DataFrame, window: str = "1h") -> pd.DataFrame:
    """Build time-window features used by the anomaly model."""
    if df.empty:
        return pd.DataFrame()

    df = df.set_index("timestamp").sort_index()
    features = (
        df.resample(window)
        .agg(
            event_count=("rule_id", "count"),
            unique_rules=("rule_id", "nunique"),
            avg_severity=("rule_level", "mean"),
            max_severity=("rule_level", "max"),
            unique_ips=("src_ip", "nunique"),
            top_src_ip=("src_ip", most_common_value),
            unique_ports=("dst_port", "nunique"),
        )
    )

    numeric_cols = [
        "event_count",
        "unique_rules",
        "avg_severity",
        "max_severity",
        "unique_ips",
        "unique_ports",
    ]
    features[numeric_cols] = features[numeric_cols].fillna(0)
    features["top_src_ip"] = features["top_src_ip"].fillna("unknown")

    features["hour"] = features.index.hour
    features["is_night"] = features["hour"].apply(lambda h: 1 if h < 6 or h > 22 else 0)
    features["event_count_rolling_mean"] = (
        features["event_count"].rolling(6, min_periods=1).mean()
    )
    features["event_count_rolling_std"] = (
        features["event_count"].rolling(6, min_periods=1).std().fillna(0)
    )

    mean = features["event_count"].mean()
    std = features["event_count"].std()
    features["event_count_zscore"] = (features["event_count"] - mean) / (
        std if std > 0 else 1
    )
    return features


def detect_anomalies(
    features: pd.DataFrame, contamination: float = 0.1
) -> pd.DataFrame:
    """Run Isolation Forest and mark anomalous time windows."""
    if features.empty:
        return features

    feature_cols = [
        "event_count",
        "unique_rules",
        "avg_severity",
        "max_severity",
        "unique_ips",
        "unique_ports",
        "is_night",
        "event_count_zscore",
    ]

    X = features[feature_cols].values
    X_scaled = StandardScaler().fit_transform(X)
    model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=42,
    )

    features["anomaly"] = model.fit_predict(X_scaled)
    features["anomaly_score"] = model.decision_function(X_scaled)
    features["is_anomaly"] = features["anomaly"] == -1
    return features


def statistical_baseline(
    features: pd.DataFrame, threshold_sigma: float = 2.0
) -> pd.DataFrame:
    """Flag windows where event volume differs from the statistical baseline."""
    if features.empty:
        return features

    features["stat_anomaly"] = abs(features["event_count_zscore"]) > threshold_sigma
    return features


def generate_report(features: pd.DataFrame) -> str:
    """Create a short human-readable report."""
    report = []
    report.append("=" * 60)
    report.append("  ANOMALY DETECTION REPORT")
    report.append("=" * 60)

    if features.empty:
        report.append("\nNo data was available for analysis.")
        report.append("\n" + "=" * 60)
        return "\n".join(report)

    anomalies = features[features["is_anomaly"]]
    stat_anomalies = features[features["stat_anomaly"]]

    report.append(f"\nAnalysed period: {features.index.min()} - {features.index.max()}")
    report.append(f"Time windows analysed: {len(features)}")
    report.append("\n--- Isolation Forest ---")
    report.append(f"Anomalies detected: {len(anomalies)}")
    report.append("\n--- Statistical baseline (z-score) ---")
    report.append(f"Anomalies detected: {len(stat_anomalies)}")

    if not anomalies.empty:
        report.append("\n--- Detailed anomaly data ---")
        for idx, row in anomalies.iterrows():
            report.append(
                f"  {idx}: {int(row['event_count'])} events, "
                f"average severity {row['avg_severity']:.1f}, "
                f"{int(row['unique_ips'])} unique IPs, "
                f"score {row['anomaly_score']:.3f}"
            )

    report.append("\n" + "=" * 60)
    return "\n".join(report)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="baseline_alerts.json")
    parser.add_argument("--window", default="1h")
    parser.add_argument("--contamination", type=float, default=0.1)
    parser.add_argument("--output-csv", default="anomaly_results.csv")
    parser.add_argument("--output-report", default="anomaly_report.txt")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)

    print(f"Loading data from {input_path}...")
    df = load_alerts(input_path)
    print(f"Loaded {len(df)} events")

    features = extract_features(df, window=args.window)
    print(f"Extracted features for {len(features)} time windows")

    features = detect_anomalies(features, contamination=args.contamination)
    features = statistical_baseline(features)

    report = generate_report(features)
    print(report)

    features.to_csv(args.output_csv)
    Path(args.output_report).write_text(report, encoding="utf-8")
    print(f"\nSaved results to {args.output_csv} and {args.output_report}")


if __name__ == "__main__":
    main()
