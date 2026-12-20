# n8n remediation gate

Production remains blocked. Candidate digest: `sha256:e58f2e66fe8f22ddc13445a3eb7bdbb9417e68fb24565fd680b1db87767ede04`.

Scanner targets (verify availability and compatibility before adoption): BusyBox 1.38.0-r12; MongoDB driver 7.8.0; tar 8.0.2; vue-i18n and related @intlify packages 11.4.19; tedious 20.4.1. Major-version upgrades require upstream integration tests, not blind replacement in installed node_modules. Rescan all dependencies; this list is not proof of complete remediation.

Registry returned HTTP 429. Do not retry aggressively or bypass registry limits. Use an authorized registry session or wait for the limit to reset. No credentials in this public repository.

Acceptance: successful build, startup, synthetic workflow execution, full HIGH/CRITICAL scan, no unresolved findings, and rollback evidence. No production deployment until all gates pass.
