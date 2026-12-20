# Deployment readiness

This public repository is an experimental sandbox. Do not store production data, credentials or private endpoints here.

## Persistent host requirements
- Linux host with Docker Compose, persistent encrypted storage and restricted administrative access.
- Initial sizing estimate: 2 vCPU and 4 GB RAM for n8n and Uptime Kuma only; measure before adding services.
- Keep service ports bound to loopback; use an authenticated TLS gateway for remote access.
- Generate a unique n8n encryption key outside Git and back it up securely.
- Do not deploy until image vulnerability checks and integrated startup tests pass.
- Verify backup and restore using synthetic data before onboarding real workloads.
- Establish authenticated access, least privilege, monitoring and rollback before production.

## Hosting constraints
Ephemeral CI runners are for tests only. Request-based serverless hosting is not a substitute for persistent Docker services. Local-network IoT protocols require a reachable local gateway or a verified vendor cloud integration.

## Release gates
- Integrated startup and image security checks pass.
- Review current supported versions and pin image digests.
- Confirm hosting costs and authorization.
- Verify persistent storage, restore, access control and rollback.
- No production CRM access until separately authorized and tested.
