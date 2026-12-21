#!/usr/bin/env bash
# Ephemeral, credential-free CI only. Never run against an existing user profile.
set -euo pipefail
umask 077
base=$(cd "$(dirname "$0")" && pwd)
root=$(mktemp -d)
pid=
cleanup() {
  if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || :; wait "$pid" || :; fi
  rm -rf -- "$root"
}
trap cleanup EXIT
mkdir -p "$root/home/.codex" "$root/check"
export HOME="$root/home" CODEX_HOME="$root/home/.codex" TMUX_TMPDIR="$root"
export CI=1 DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 TERM=xterm-256color
export N8N_USER_FOLDER="$HOME" N8N_HOST=127.0.0.1 N8N_LISTEN_ADDRESS=127.0.0.1 N8N_PORT=15783 N8N_RUNNERS_BROKER_PORT=15784
# No Code nodes or code runners are needed by this fixture.
export N8N_RUNNERS_MODE=external
N8N_RUNNERS_AUTH_TOKEN=$(openssl rand -hex 32)
export N8N_RUNNERS_AUTH_TOKEN
export N8N_PYTHON_ENABLED=false N8N_UNVERIFIED_PACKAGES_ENABLED=false N8N_DISABLED_MODULES=mcp-registry
export N8N_DIAGNOSTICS_ENABLED=false N8N_VERSION_NOTIFICATIONS_ENABLED=false N8N_COMMUNITY_PACKAGES_ENABLED=false
export N8N_TEMPLATES_ENABLED=false N8N_PERSONALIZATION_ENABLED=false N8N_RUNNERS_TASK_TIMEOUT=60
export N8N_COMPRESSION_NODE_MAX_DECOMPRESSED_SIZE_BYTES=268435456 N8N_COMPRESSION_NODE_MAX_ZIP_ENTRIES=1000
export PATH="$base/tools/node_modules/.bin:$base/manager/node_modules/.bin:$base/flow/node_modules/.bin:$PATH"
cd "$root/check"
source_archive() {
  local repo="$1" tag="$2" digest="$3" dir="$4"
  curl -fLsS --retry 2 --max-time 60 "https://codeload.github.com/$repo/tar.gz/refs/tags/$tag" -o "$dir.tgz"
  printf '%s  %s\n' "$digest" "$dir.tgz" | sha256sum -c -
  mkdir "$dir"; tar xzf "$dir.tgz" --strip-components=1 -C "$dir"
}
source_archive obra/superpowers v7.1.0 0848dc58f865ae6e399201ea623d42aed18e8dff5f6a654db9b9ef01e5e8a75c superpowers
source_archive vercel-labs/skills v1.11.0 51bd1a68833805b5fe81e03f878a8e9cacfc3e0c741e7ee406c5ab93470148df discovery
(cd "$base/tools/node_modules/context-mode"; sha256sum -c --quiet SHA256SUMS)
skills add ./superpowers -a codex -y --copy --skill systematic-debugging test-driven-development verification-before-completion >skills.log
skills add ./discovery/skills/find-skills -a codex -y --copy >>skills.log
context-mode setup --agents codex --yes
context-mode doctor --agents codex
tmux -L werk-check new-session -d -s ephemeral 'sleep 45'
tmux -L werk-check has-session -t ephemeral
tmux -L werk-check kill-session -t ephemeral
node -e 'const p=require(process.argv[1]).spawn("/bin/echo",["pty-ok"]);let result="";p.onData(chunk=>result+=chunk);p.onExit(({exitCode})=>{if(exitCode || !result.includes("pty-ok"))process.exitCode=1})' "$base/manager/node_modules/node-pty"
# Only the temporary child profile ever activates the synthetic webhook.
timeout 360 python3 -Bu "$base/delivery.py"
n8n import:workflow --input="$base/fixture.json" > import.log 2>&1
n8n execute --id=WerkLabSmoke0001 --rawOutput > output.log 2>&1
n8n start >server.log 2>&1 &
pid=$!
for i in {1..60}; do
  kill -0 "$pid"
  if curl -fs --max-time 2 http://127.0.0.1:15783/healthz/readiness | grep -q '"ok"'; then break; fi
  sleep 1
done
curl -fsS --max-time 4 http://127.0.0.1:15783/healthz/readiness | grep -q '"ok"'
export AGENT_BROWSER_EXECUTABLE_PATH
AGENT_BROWSER_EXECUTABLE_PATH=$(command -v google-chrome || command -v chromium)
timeout 150 python3 -u "$base/integration.py"
kill -0 "$pid"
curl -fsS --max-time 4 http://127.0.0.1:15783/healthz/readiness | grep -q '"ok"'
