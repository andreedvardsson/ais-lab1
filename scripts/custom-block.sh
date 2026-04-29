#!/bin/bash
# Custom active response for Lab 1 Del 4.
# Wazuh 4.x sends alert data as JSON on stdin.

set -u

read -r INPUT_JSON

ACTION=$(printf '%s' "$INPUT_JSON" | python3 -c 'import sys,json; d=json.load(sys.stdin); print(d.get("command",""))')
IP=$(printf '%s' "$INPUT_JSON" | python3 -c 'import sys,json; d=json.load(sys.stdin); data=d.get("parameters",{}).get("alert",{}).get("data",{}); source=data.get("source",{}) if isinstance(data.get("source",{}), dict) else {}; print(data.get("srcip") or data.get("src_ip") or data.get("source_ip") or source.get("ip",""))')
RULEID=$(printf '%s' "$INPUT_JSON" | python3 -c 'import sys,json; d=json.load(sys.stdin); print(d.get("parameters",{}).get("alert",{}).get("rule",{}).get("id",""))')

LOG_FILE="${LAB1_ACTIVE_RESPONSE_LOG:-/var/ossec/logs/active-responses.log}"
BLOCKED_IPS_FILE="${LAB1_BLOCKED_IPS_LOG:-/var/ossec/logs/blocked_ips.json}"
DRY_RUN="${LAB1_DRY_RUN:-0}"

write_block_record() {
  printf '{"action":"%s","ip":"%s","rule":"%s","time":"%s","dry_run":%s}\n' \
    "$1" "$IP" "$RULEID" "$(date -Iseconds)" "$DRY_RUN" >> "$BLOCKED_IPS_FILE"
}

case "$ACTION" in
  add)
    [ -z "$IP" ] && exit 0
    echo "$(date -Iseconds) CUSTOM_BLOCK: action=block ip=$IP rule=$RULEID dry_run=$DRY_RUN" >> "$LOG_FILE"
    if [ "$DRY_RUN" != "1" ]; then
      iptables -I INPUT -s "$IP" -j DROP
      iptables -I FORWARD -s "$IP" -j DROP
    fi
    write_block_record "block"
    ;;
  delete)
    [ -z "$IP" ] && exit 0
    echo "$(date -Iseconds) CUSTOM_BLOCK: action=unblock ip=$IP rule=$RULEID dry_run=$DRY_RUN" >> "$LOG_FILE"
    if [ "$DRY_RUN" != "1" ]; then
      iptables -D INPUT -s "$IP" -j DROP 2>/dev/null || true
      iptables -D FORWARD -s "$IP" -j DROP 2>/dev/null || true
    fi
    write_block_record "unblock"
    ;;
esac

exit 0
