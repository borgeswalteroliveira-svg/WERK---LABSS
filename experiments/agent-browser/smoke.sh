#!/usr/bin/env bash
# Use only a disposable profile against the synthetic loopback fixture.
set -euo pipefail
[[ $# == 1 && "$1" =~ ^http://127\.0\.0\.1:[0-9]+/$ ]] || exit 2
ab() { agent-browser --session werk-lab "$@"; }
trap 'ab close >/dev/null 2>&1 || :' EXIT
ab --version | grep -Fx 'agent-browser 0.45.1'
ab open "$1"
ab get url | grep -Fx "$1"
ab get title | grep -Fx 'WERK Lab'
ab snapshot -i | grep -F 'Validate'
ab click '#run'
ab get text '#result' | grep -Fx 'api,ui'
echo 'Browser OK: snapshot, click and queue output'
