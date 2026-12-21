# n8n remediation gate

Production remains blocked. Candidate digest: `sha256:e58f2e66fe8f22ddc13445a3eb7bdbb9417e68fb24565fd680b1db87767ede04`.

Scanner targets (verify availability and compatibility before adoption): BusyBox 1.38.0-r12; MongoDB driver 7.8.0; tar 8.0.2; vue-i18n and related @intlify packages 11.4.19; tedious 20.4.1. Major-version upgrades require upstream integration tests, not blind replacement in installed node_modules. Rescan all dependencies; this list is not proof of complete remediation.

Registry returned HTTP 429. Do not retry aggressively or bypass registry limits. Use an authorized registry session or wait for the limit to reset. No credentials in this public repository.

Acceptance: successful build, startup, synthetic workflow execution, full HIGH/CRITICAL scan, no unresolved findings, and rollback evidence. No production deployment until all gates pass.

## Source check

The [source check](https://github.com/borgeswalteroliveira-svg/WERK---LABSS/actions/runs/50714903352) confirmed the 3.6.8 upstream tag at `97fb172491482f8cf3767695493857be36541501`, checked the CLI manifest and Dockerfile hashes, and checked the version and source label on the pinned image. The image lacks a revision label. This check does not attest to the provenance of its contents, remove scanner findings or rebuild the image.

The independent 2.x SQLite lab has an isolated synthetic webhook and recovery test. Its results do not transfer to the upstream 3.x container or the earlier Compose definition.
