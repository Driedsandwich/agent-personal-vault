# Security Policy

日本語タイトル: セキュリティ方針

## Supported Versions

This project is an early alpha. Treat all versions as experimental until a stable release is published.

## Data Handling

Agent Personal Vault stores sensitive personal data locally. It is designed for local agent assistance, not for remote hosting.

Rules:

- Do not commit real `vault.json` files.
- Do not paste raw values into issues, pull requests, logs, screenshots, or public examples.
- Do not send raw values to external AI services or agents without explicit user approval.
- Do not include raw personal values in `--purpose`. The exact normalized purpose is used only for an approval-binding digest; persistent consent and audit projections contain a finite reason code or `[redacted]`, not the free-form text.
- Do not commit `audit.jsonl` or `consents.json`; they are raw-free by design but still describe private usage patterns.
- Treat form submission, registration, email sending, and upload as separate final actions that require human confirmation.

## Reporting Vulnerabilities

Open a [private vulnerability report](https://github.com/Driedsandwich/agent-personal-vault/security/advisories/new) if the issue involves a real user's personal data, credentials, API keys, encryption passphrases, private keys, cookies, consent IDs, tokenized GUI URLs, or other sensitive details.

Public issues are acceptable only when they contain no personal data, credentials, screenshots with raw values, or local private paths.

If GitHub Issues are enabled, use the issue templates and keep the report raw-free. If a report would require real personal data, screenshots, vault files, tokens, or exploit output that exposes another person, do not post it publicly.

## Current Limitations

- At-rest encryption is optional and off by default. It requires `cryptography>=50.0.0` through the optional encrypted extra and a user-managed passphrase. Older installed dependency versions are outside the supported encrypted configuration.
- New encryption uses a version 2 Argon2id profile. Supported legacy version 1 PBKDF2 envelopes remain readable and ordinary writes preserve their profile; KDF upgrades occur only through the explicit human-operated CLI migration command.
- KDF migration prevalidates and round-trips the vault and existing sidecars before replacement. Each file replacement is atomic, while the multi-file operation is crash-recoverable rather than globally atomic: an owner-only journal plus encrypted backup/staging files enables explicit resume or rollback and blocks normal writes while incomplete.
- Enabling encryption protects the vault plus the active consent and audit sidecars. A vault encrypted by an earlier release must be migrated with `encryption protect-sidecars`; verify both sidecar status fields afterward. Existing backups, sync replicas, snapshots, and manual copies remain outside that migration boundary.
- New encryption rejects short or known-predictable passphrases by default. The explicit weak-passphrase override is a compatibility escape hatch, not a recommendation.
- Persistent decrypt requires a separate acknowledgement because it replaces the encrypted vault with plaintext that can propagate to backups, sync copies, and snapshots.
- Do not store the encryption passphrase in logs, public issues, shell history, or repository files.
- Plaintext vault files can be copied outside their file-permission boundary by backups, cloud sync, snapshots, archives, or manual copies. Keep real vaults out of shared/synced/public paths, and consider optional encryption when those copies cannot be controlled.
- Existing custom vault directories are accepted only when they are owned by the current user and inaccessible to group/other users on POSIX systems. Vault, audit, consent, lock, and temporary files are opened without following links relative to that verified directory. Non-POSIX storage currently fails closed until equivalent ACL, reparse-point, and locking guarantees are implemented and tested. Move data into an owner-private directory instead of weakening this check.
- Consent tokens and audit logs are workflow controls, not a hard security boundary against an agent or process that already has shell access as the same OS user.
- Audit metadata such as `human_operated` records the local approval path, for example CLI or GUI, and is not proof that a physical human rather than same-user automation performed the action.
- The MCP stdio server has no built-in authentication layer. It trusts the local process and MCP client connected to its stdin/stdout; do not expose it to untrusted agents, shared-user sessions, or unintended local processes.
- Localhost GUI returns all fields to a browser tab after a one-time bootstrap URL establishes a 15-minute HttpOnly, SameSite session cookie and hands the launch tab a separate page key. Every GUI API call needs both. The key is kept in that tab's `sessionStorage` and stops working when the session expires or the GUI stops. GUI responses refuse to be framed. This remains a same-user localhost boundary, not protection from a process that can read or drive the user's browser session.
- CLI `get` intentionally prints one raw value only after a matching one-time consent token is supplied and raw-free audit metadata is written. CLI `env` is a human-only bulk raw export escape hatch and is not part of the public-alpha agent or MCP path. Recommended agent flow is request, human approve or deny, then one-key raw retrieval with the approved token.
- Audit logs record action, key, a finite purpose code or `[redacted]`, outcome, and whether raw data was returned. Profile, consent, encryption, and raw-delivery operations also use a non-capability correlation id and durable `prepared`, `committed`, `delivered`, `rejected`, or `outcome_unknown` phases. A missing terminal phase is reported as outcome unknown; do not automatically retry one-time raw access after such a result. These records do not persist free-form purpose text or raw field values. They are not guaranteed append-only, immutable, signed, or tamper-evident forensic logs.
- Consent files record action, key, a finite purpose code or `[redacted]`, an exact-purpose binding digest, expiry, request resolution, and used status. New one-time consent tokens are returned once and persisted only as verifier digests. These files do not intentionally record raw values, but they are still local private metadata.
- Consent and audit metadata is retained until the operator explicitly runs `privacy prune`; the default explicit windows are 30 days for terminal or expired consent records and 90 days for valid audit events. Pruning also rewrites valid legacy free-form purpose metadata to the bounded projection. Malformed audit rows are preserved rather than interpreted or silently discarded.
- `privacy dispose` removes the selected vault, consent state, and audit log only after an exact confirmation phrase. Stop GUI and MCP processes first. Empty lock files may remain, and backups, sync replicas, snapshots, archives, and manual copies remain outside this command's deletion boundary.
- Application-level byte, depth, field, consent-record, and audit-file ceilings reject oversized local input or state before unbounded materialization. These are availability safeguards, not multi-user isolation or a substitute for host quotas.
- On Windows, Unix-style `0600` permissions and `fcntl` locks do not apply as-is. A Windows locking fallback exists, but live Windows concurrency and permission behavior are not yet covered by this project's test suite.
- This tool cannot protect data on an already compromised machine.
- This project does not claim GDPR, APPI, HIPAA, SOC 2, or enterprise compliance.
- Treat it as an alpha local utility, not as a complete secure personal-data platform.

## Public Communication

Use [docs/LAUNCH_MESSAGING.md](docs/LAUNCH_MESSAGING.md) before public announcements, README rewrites, social posts, or release notes. The default posture is conservative: alpha, local utility, optional at-rest encryption off by default, no compliance claim, no enterprise-security claim, and no request for users to post real personal data.
