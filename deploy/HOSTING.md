# Hosting decision record

Status: no persistent host selected or provisioned.

Evaluate existing authorized infrastructure before buying anything. GitHub hosted runners are ephemeral; Vercel request-based functions and Supabase Edge Functions are not general-purpose persistent Docker hosts.

Candidate options: existing authorized Linux VM, eligible free-tier cloud VM, or low-cost Linux VPS. Free-tier capacity, quotas, architecture, storage and billing exposure must be verified before selection. No paid provisioning without approval.

Acceptance criteria: persistent storage, Docker Compose support, adequate RAM, restricted inbound access, TLS gateway, backup destination, documented recovery and predictable billing.

IoT: a cloud VM alone cannot reach private LAN devices. Validate vendor cloud APIs or a separately authorized local gateway. Do not expose residential or office devices directly to the internet.

Production release remains blocked until image scans, integrated startup, restore, and access controls are verified.