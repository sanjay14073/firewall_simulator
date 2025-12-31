#!/usr/bin/env bash
set -euo pipefail

CHAIN="PY_FIREWALL"

if [[ $EUID -ne 0 ]]; then
  echo "[ERROR] This script must be run as root"
  exit 1
fi

echo "[+] Running as root"

iptables -L "$CHAIN" -n >/dev/null 2>&1 || iptables -N "$CHAIN"
iptables -C INPUT -j "$CHAIN" 2>/dev/null || iptables -I INPUT 1 -j "$CHAIN"
iptables -C FORWARD -j "$CHAIN" 2>/dev/null || iptables -I FORWARD 1 -j "$CHAIN"

echo "[+] iptables chain ready"

pip install --no-cache-dir --root-user-action=ignore -r requirements.txt
echo "[+] Python dependencies ready"

cleanup() {
  echo "[+] Cleaning up iptables chain"
  iptables -F "$CHAIN" || true
}
trap cleanup EXIT

echo "[+] Starting firewall"
python main.py
