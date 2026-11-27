#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

source ../.venv/bin/activate

wait_for_version() {
    local ip="$1"
    local node="$2"
    local response

    for attempt in $(seq 1 30); do
        response=$(curl --noproxy '*' -fs \
            --connect-timeout 2 --max-time 5 \
            --retry 2 --retry-delay 1 \
            --retry-all-errors \
            "http://${ip}:5000/" 2>/dev/null) || {
                sleep 1
                continue
            }

        if jq -e --arg node "$node" \
            '.version == "3.0" and .node == $node' \
            <<< "$response" >/dev/null; then

            echo "$response"
            echo "PASS: $node healthy on version 3.0"
            return 0
        fi

        sleep 1
    done

    echo "FAIL: $node did not become healthy"
    return 1
}

echo "$(date -u +%FT%TZ) Starting rolling upgrade"

echo "========== UPGRADE APP1 =========="

vagrant provision app1 --provision-with app

wait_for_version 192.168.60.11 app1

echo "========== UPGRADE APP2 =========="

vagrant provision app2 --provision-with app

wait_for_version 192.168.60.12 app2

echo "$(date -u +%FT%TZ) Rolling upgrade complete"
