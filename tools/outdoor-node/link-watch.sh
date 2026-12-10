#!/usr/bin/env bash
# link-watch: run on the laptop that carries the testbench connector.
# Logs, once every INTERVAL seconds, whether the laptop can reach the bench
# (ping and the testbench API) and which network it is on, plus every suspend
# and resume. With bench-watch's log from the same night, this tells
# "bench down" apart from "laptop link down".
#
# Run:  ./link-watch.sh &        log: ~/bench-link-YYYY-MM-DD.log
set -u

BENCH="${BENCH:-192.168.2.230}"
API_URL="${API_URL:-http://$BENCH:8080/api/devices}"
INTERVAL="${INTERVAL:-15}"
LOG_DIR="${LOG_DIR:-$HOME}"

log() { printf '%s %s\n' "$(date '+%F %T')" "$*" >>"$LOG_DIR/bench-link-$(date +%F).log"; }

# Suspend and resume show up as "PM: suspend entry/exit" in the kernel log.
journalctl -k -f -n0 -o short-iso 2>/dev/null |
    grep --line-buffered -iE 'PM: suspend|suspend exit|resume|wlp|wlan|enp|eth|link (is )?(up|down)' |
    while IFS= read -r l; do log "EVENT $l"; done &
KPID=$!
trap 'pkill -P "$KPID" 2>/dev/null; kill "$KPID" 2>/dev/null; log "STOP"; exit 0' INT TERM

log "START bench=$BENCH api=$API_URL"
prev=""
while :; do
    p=$(ping -c1 -W2 "$BENCH" 2>/dev/null | sed -n 's/.*time=\([0-9.]*\).*/\1/p')
    code=$(curl -s -o /dev/null -m 5 -w '%{http_code}' "$API_URL" 2>/dev/null)
    net=$(ip route get "$BENCH" 2>/dev/null | sed -n 's/.* dev \([^ ]*\).*/\1/p' | head -1)
    if [ -n "$p" ]; then ping_s="${p}ms"; up=up; else ping_s=FAIL; up=down; fi
    state="ping=$ping_s api=${code:-none} via=${net:-none}"
    # A line every tick while failing, otherwise only on change and once a minute.
    key="$up ${code:-none} ${net:-none}"
    if [ -z "$p" ] || [ "$code" != "200" ] || [ "$key" != "$prev" ] || [ "$((10#$(date +%S)))" -lt "$INTERVAL" ]; then
        log "LINK $state"
    fi
    prev="$key"
    sleep "$INTERVAL"
done
