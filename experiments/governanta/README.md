# WERK Lab integration check

Run **WERK Lab integrated simulation** in GitHub Actions on a disposable Ubuntu runner. This job is for synthetic data only. It uses a temporary home, no external accounts, no persisted Git credentials and loopback services. It never sends a message, opens a public port or connects to a business system.

The fixture imports an inactive workflow into empty SQLite storage. n8n emits four tasks. The local Python code validates them, ignores closed items, collapses duplicate keys and orders the remaining two by priority. It indexes this result with three Superpowers procedures and Find Skills through Context Mode, then checks a fresh marker. Codeman must respond with an empty session list. The test verifies PTY and tmux separately. Agent Browser reads a local fixture, inspects its controls and clicks to reveal the two expected keys. The job also checks n8n readiness before and after the browser step.

Runtime manifests and lockfiles are separate for the tools, manager and flow. CI runs npm audit on all three before compiling node-pty and sqlite3. The pinned n8n 2.x package with dependency overrides is an experimental test candidate only. A passing test covers the manual trigger and Set nodes. It does not certify other nodes, container images, migrations of existing installations, persistent sessions, code runners or any production deployment. Consult deploy/N8N-SECURITY.md for the separate release criteria.

Use the manual workflow to rerun. Diagnose failures in the job log. Do not publish local profiles, raw workflow output or credential files. Temporary state disappears at teardown. To roll back, revert the lab commit. No application release or database rollback is part of this job.
