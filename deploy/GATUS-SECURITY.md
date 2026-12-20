# Gatus candidate security remediation

Source image evaluated: ghcr.io/twin/gatus@sha256:2381674fb70765fb4c86a01f24308e5cdc56b5268749537eddb00f42ba91b933

Audit run: https://github.com/borgeswalteroliveira-svg/WERK---LABSS/actions/runs/50658484666

Reported fixes:
- github.com/go-jose/go-jose/v4: v4.1.6 (CVE-2026-116587)
- golang.org/x/image: v0.45.0 (CVE-2026-46603)
- golang.org/x/net: v0.64.0 (CVE-2026-97044, CVE-2026-97047)

Before building a patched candidate, verify the upstream source revision corresponding to the image and verify the fixed module versions exist. Build from that pinned revision, update dependencies, run upstream tests, build the container, test HTTP readiness and actual monitoring, and scan the resulting image. Record source revision and image digest. Do not suppress findings or publish a production image until all gates pass.

Status: remediation plan only; no patched image built yet.