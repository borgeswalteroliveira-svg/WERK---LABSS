# Gatus candidate security remediation

Source image evaluated: ghcr.io/twin/gatus@sha256:2381674fb70765fb4c86a01f24308e5cdc56b5268749537eddb00f42ba91b933

Audit run: https://github.com/borgeswalteroliveira-svg/WERK---LABSS/actions/runs/50658484666

Reported fixes:
- github.com/go-jose/go-jose/v4: v4.1.6 (CVE-2026-116587)
- golang.org/x/image: v0.45.0 (CVE-2026-46603)
- golang.org/x/net: v0.64.0 (CVE-2026-97044, CVE-2026-97047)


## Isolated patched build

The first build passed an endpoint check but the scanner found five high-severity Go standard library issues. The revised workflow pins Go 1.26.12 and checks the embedded version.

The [main run](https://github.com/borgeswalteroliveira-svg/WERK---LABSS/actions/runs/50714903265) verified revision `e60c431f1a7012222aa290c31a297e8c12b8e665`, the upstream test suite, module integrity, and a successful synthetic probe as an unprivileged user. Trivy reported zero HIGH or CRITICAL findings in the resulting binary in the scratch image.

- Binary SHA-256 `16e695e26e7e3ce13d274946a97fea77382ccba715596b97fc773ecdc7ffc4bf`
- Local image ID `sha256:11d909d1b6a9fee62cd1064590b1014f7d54362df413e117e61c4282e107a349`

The runner was disposable. No image was pushed to a registry. The local image ID is specific to the build. Repeat the tests and scan the actual image before any rollout. The upstream image and the Compose stack remain separate release gates.
