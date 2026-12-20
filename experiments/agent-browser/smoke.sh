#!/usr/bin/env bash
set -euo pipefail
# Run only in a disposable environment without credentials.
: "${AGENT_BROWSER_VERSION:?Set an audited exact agent-browser version}"
[[ "$AGENT_BROWSER_VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 2
export PATH="$PWD/node_modules/.bin:$PATH"
npm install --no-save --ignore-scripts "agent-browser@$AGENT_BROWSER_VERSION"
agent-browser install
trap 'agent-browser close || true' EXIT
agent-browser open https://example.com
agent-browser snapshot -i
agent-browser get url | grep -F 'https://example.com'
agent-browser get title | grep -F 'Example Domain'
printf 'Smoke test passed\n'
