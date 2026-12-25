# Changelog

日本語タイトル: 変更履歴

status: active
classification: SAFE_CANDIDATE
last_updated: 2026-12-25

All notable changes to Agent Personal Vault are documented here.

This changelog records released and unreleased project changes. It does not authorize a GitHub release, tag creation, package publish, announcement, repository setting change, branch deletion, Trusted Publishing run, PyPI token change/deletion, Claude Desktop GUI operation, or API-billed validation.

## Unreleased

### Fixed

- `make pii` runs the release privacy scan. It passed an argument the scanner refuses, so it stopped with a usage error and scanned nothing.
- README: the KDF state is shown by `encryption status`, Python 3.11 or later is required, the MCP example takes an absolute vault path, and the passphrase is read without being echoed or kept in shell history.

## 0.1.25 - 2026-12-25

### Fixed

- `agent-personal-vault`, `apv-gui`, and `apv-mcp` refuse an empty or whitespace-only `--store` instead of falling back to the default vault. A set but blank `AGENT_PERSONAL_VAULT_HOME` is refused in the same way. Leaving `--store` out still selects the default vault.
- `privacy prune` and `privacy dispose` print the vault path they act on (`target: ...`, on stderr) before removing anything.

## 0.1.24 - 2026-12-24

### Fixed

- An audit event written after an interrupted last line starts on its own line, so it is no longer skipped together with the broken one.
- `audit tail`, `audit summary`, `privacy prune`, and normal operations skip or keep an audit line they cannot parse or print, instead of stopping, and count it as malformed.
- The MCP server answers an oversized request with the request's own top-level `id` when that `id` can be read with certainty, so the client no longer waits for a timeout.
- Consent state holds the documented 2,000 records. The JSON structure limit is now 40,000 nodes; the byte and depth limits are unchanged.

## 0.1.23 - 2026-12-22

Version 0.1.22 was prepared but never tagged or published; its changes are first released in 0.1.23.

### Security

- The local GUI API requires a per-launch page key, handed only to the launch tab, in addition to the session cookie, and GUI responses refuse to be framed. Everyone who uses `apv-gui` should upgrade.
- Bind consent requests to the vault they were created for. Requests are listed and can be approved or denied only from that vault; requests created by earlier releases are hidden and must be created again.
- The local GUI checks the `Host` header on every request and the `Origin` (or `Sec-Fetch-Site: same-origin`) on session-authenticated POSTs and API reads, so a page served from another local port cannot drive the GUI.
- The local GUI limits concurrent requests and applies one read deadline to the request line, headers, and body.
- A vault file that carries encrypted-envelope fields with an unrecognized storage marker is rejected without being rewritten, instead of being read as an empty plaintext vault.
- Atomic private writes remove their temporary file on every exit path; opening a vault removes stale temporary files left by interrupted writes, and `privacy dispose` removes them as well.
- New encryption requires a passphrase of at least 16 characters and rejects common phrases, repeated patterns, and values made mostly of simple digit, alphabet, or keyboard runs. `--allow-weak-passphrase` remains an explicit override; existing encrypted vaults and KDF migration are unaffected.
- Store path warnings now report an ancestor directory that other users can write without the sticky bit.

## 0.1.22 - not released

### Security

- `apv-gui --open` opens a private temporary launcher file instead of passing the one-time bootstrap URL to the browser launch command. Users who run the GUI on shared multi-user systems should upgrade before using `--open`; the printed `url:` line is unchanged for manual use.
- Bind consent grants to the vault they were issued for. Grants created by earlier releases are rejected at consumption and must be approved again.
- Reject a prepared sidecar migration when the consent or audit sidecar changed after preparation, so consumed consent records and newer audit events are kept.
- `encryption status` reports `sidecar_protection_incomplete` and the recovery command when the vault is encrypted but an existing sidecar is not; `encryption encrypt` prints the same recovery command if sidecar protection fails after the vault write.
- `apv.list_masked` returns `filled` status without value lengths.

### Maintenance

- Run release approval and artifact checks from the workflow commit while treating the selected tag as source data.
- Refresh full-SHA GitHub Actions pins and hash-verified release build tools, including the PyPI publish action fix for `GHSA-5xjx-3w67-w9x9`.
- Extend release checks to Python 3.14 and 3.15, test both the cryptography floor and latest release, and validate every workflow action reference with a regression for mixed pinned and unpinned uses.
- Preserve GUI request-token log redaction on Python 3.15. Python 3.15's `http.server` rebuilds request log lines from the raw request line, which wrote the already-consumed one-time GUI bootstrap value to local stderr; request logging now goes through the existing redaction path.
- Keep the GUI handler from crashing when the standard library sends an error response (for example a malformed or unsupported request): numeric log arguments are no longer converted to text before formatting, so the error response is returned instead of failing with `TypeError`.
- Add a monthly grouped Dependabot version-update configuration for GitHub Actions and pip release-tool pins.
- Correct historical document update dates and publication-state notes, and describe the shipped Argon2id profile and MCP implementation target.

### Test Stability

- Close `TEMP-R004-001` after its GUI temporary-directory cleanup failure recurred and was traced to daemon request handlers that could finish an audit write after test-server shutdown.
- Make GUI test request handlers joinable before temporary-state teardown and add a deterministic delayed-audit-writer regression; runtime GUI server behavior and package metadata are unchanged.

### Documentation

- Bind the historical RC approval packet's `v0.1.14` distribution values to its `2026-07-06` snapshot and keep current release state in the maintained readiness documents.

### Release Governance

- Prepare the v0.1.22 package metadata, README install examples, and fresh isolated artifact evidence without authorizing a tag, release, or package publish.
- Remove maintainer-specific literals from the release-source policy scanner. Home-directory paths remain covered by the generic `macos-user-path` and `windows-user-path` patterns; the scanner no longer carries any maintainer identity in source.

## 0.1.21 - 2026-08-15

### Security And Release Assurance

- Raise the optional encrypted dependency floor to `cryptography>=50.0.0`, exercise that exact floor across Python 3.11-3.13 CI, and verify the installed wheel advertises the same requirement.
- Distinguish the wheel METADATA file digest from the README/PyPI description-body digest and bind release-manifest validation directly to identical README and embedded description bytes.
- Monitor the one-off R004 GUI temporary-directory cleanup failure as `TEMP-R004-001`; it remains non-reproducible after a successful CI rerun and 50 local repetitions and should become a defect only if it recurs.

### Release Governance

- Prepare the v0.1.21 package metadata, README install examples, and fresh isolated artifact evidence without authorizing a tag, release, or package publish.

## 0.1.20 - 2026-08-15

### Security And Privacy Changes

- Make privacy disposal acquire the KDF migration guard and fail closed without changing primary or recovery state while a KDF migration is incomplete.
- Return a sanitized resume-or-rollback instruction for rejected CLI disposal and add cross-feature regressions for preparing, ready, resumed, and rolled-back migrations.

### Release Governance

- Prepare the v0.1.20 package metadata, README install examples, and fresh isolated artifact evidence without authorizing a tag, release, or package publish.

## 0.1.19 - 2026-08-14

### Optional Encryption

- Add an allowlisted version 2 Argon2id KDF profile while retaining strict version 1 PBKDF2 read compatibility and preserving the existing profile during ordinary CLI, GUI, MCP, vault, consent, and audit writes.
- Add an explicit human-operated CLI KDF migration with complete prevalidation, independent target round trips, owner-only encrypted backup/staging files, a durable minimal journal, fail-closed normal writes, and idempotent resume or rollback after interruption.
- Reject unsupported KDF versions and parameter tuples before cryptographic work, and raise the encrypted extra to `cryptography>=44` for Argon2id support.
- Record synthetic single-process and four-worker contention benchmarks without turning machine timing into a CI threshold.

### Release Governance

- Prepare the v0.1.19 package metadata, README install examples, and fresh isolated artifact evidence without authorizing a tag, release, or package publish.

## 0.1.18 - 2026-08-14

### Data Integrity And Safety

- Preserve supported phone-number formatting or reject the input instead of inferring separators from digit count.
- Reject calendar-invalid full and month-only dates, including year zero, before CLI or GUI mutation while preserving documented completion-status text.
- Add CLI and GUI regressions proving invalid structured input leaves the vault and audit state unchanged across supported dummy phone and date forms.

### Documentation And Release Governance

- Correct the one-time consent-token recovery guidance and keep the publication gate synchronized with the published `v0.1.17` state.
- Pin required test-workflow actions to reviewed immutable full commit SHAs.
- Prepare the v0.1.18 package metadata, README install examples, and fresh isolated artifact evidence without including the separately tracked KDF migration or author-history work.

## 0.1.17 - 2026-08-14

- Bound local MCP, GUI, CLI, JSON state, vault fields, consent records, and audit storage before unbounded materialization or retention.
- Add explicit retention pruning for terminal consent metadata and valid audit events, plus a confirmation-gated command that removes the selected vault, consent state, and audit log without deleting unrelated files.

### Security And Privacy Changes

- Journal profile, consent, encryption, and raw-delivery operations through durable prepared, committed, delivered, rejected, or outcome-unknown audit phases so partial failures remain explicitly reconcilable without unsafe automatic retry.
- Persist and display only a finite purpose reason code or `[redacted]`, keep exact free-form purpose text ephemeral behind its existing approval-binding digest, and make explicit metadata pruning rewrite valid legacy purpose prose to the bounded projection.
- Separate side-effect-free store reads from explicit create/migrate operations, keep CLI/MCP metadata reads from rewriting legacy vaults, and expose GUI raw profile viewing as an explicitly audited POST action rather than a mutating GET.
- Exchange the localhost GUI's five-minute, one-time bootstrap URL for a queryless 15-minute `HttpOnly` and `SameSite=Strict` cookie session, and reject bootstrap replay, API query-token authentication, and expired sessions.
- Isolate malformed audit rows so valid events before and after localized corruption remain inspectable, while CLI and GUI expose only a bounded skipped-record count.
- Expire pending consent requests after 10 minutes, bound one-time consent token lifetimes to 1-3600 seconds, and treat the exact expiry boundary as expired.
- Serialize vault writes with a private per-vault lock and revision compare-and-swap so stale CLI or GUI state fails closed instead of silently overwriting newer data.
- Make GUI profile saves revision-bound partial updates so omitted fields remain intact and stale browser sessions receive a sanitized conflict response.
- Narrow raw-free planning hints to directly relevant intent-specific keys instead of broad identity, contact, or education bundles.
- Make every public issue form explicitly reject secret capabilities and link to the verified private vulnerability-reporting route.
- Make GUI mask mode hide complete field values, selected options, and derived names instead of retaining identifying fragments on screen.
- Apply one fail-closed privacy policy to both tracked release source and every regular wheel/sdist member, rejecting incomplete inventories, nonregular entries, invalid UTF-8, private path fragments, obvious credentials, and private-data patterns without echoing matched values.
- Enforce each MCP tool's advertised input schema at runtime, rejecting undeclared properties, missing required fields, type coercions, and invalid enum values with a stable non-echoing error.
- Validate encrypted-vault envelope version, algorithm identifiers, supported KDF iterations, strict Base64 encoding, exact salt/nonce sizes, and bounded ciphertext before optional cryptographic work begins.
- Reject short or known-predictable passphrases for new optional-encryption migrations unless the operator uses an explicit warned compatibility override; preserve access to existing encrypted vaults created under the earlier policy.
- Require a dedicated plaintext-persistence acknowledgement before in-place decrypt replaces an encrypted vault with plain JSON.
- Bind consent authorization to a SHA-256 digest of the exact NFKC-normalized purpose instead of the lossy display-redacted label, while keeping the binding out of CLI, MCP, GUI, list, and audit output.
- Reject empty consent purposes and Unicode format controls before state or audit mutation, fail closed on unsafe restored state, and render any audit-only format controls as visible code-point markers.
- Reject malformed persisted consent request IDs using the generated base64url grammar before they reach CLI, MCP, or GUI rendering and resolution paths.
- Render GUI consent decisions with inert data attributes and DOM event listeners instead of embedding persisted request IDs in inline JavaScript handlers.
- Require a GUI-session plaintext-storage acknowledgement before autosave, and bind that acknowledgement to an opaque destination/protection context so it cannot be reused after the store path or at-rest protection changes.
- Reject existing custom POSIX storage directories that are not owned by the current user or are accessible by group/other users, without silently changing their permissions; fail closed on non-POSIX storage until equivalent guarantees exist.
- Open vault, audit, consent, lock, and unique temporary files relative to a held directory descriptor; reject symbolic links, unsafe hard links, and target swaps before replacement.
- Bind the OIDC publish job to one canonical build-job artifact bundle using an exact-version, SHA-256-pinned toolchain plus a source/tag/embedded-metadata/file-size/artifact-SHA-256 manifest recomputed from the same tag checkout immediately before publish.
- Extend optional vault encryption to consent and audit sidecars with kind-bound AES-GCM envelopes, provide an explicit migration command for previously encrypted vaults, and persist one-time consent tokens only as verifier digests.
- Bind every encrypted sidecar write to successful decryption of the selected vault, and prepare both sidecar transformations before replacing the vault during encrypt/decrypt migrations.

### Tests And Release Governance

- Add regressions proving missing and legacy vault reads do not create directories, change file bytes, or silently repair unsafe permissions across CLI, MCP, and GUI boundaries.
- Add live HTTP regressions proving the GUI removes capabilities from subsequent URLs and HTML, rejects bootstrap replay and API query tokens, and expires the cookie session at its exact boundary.
- Add regressions for truncated JSON, invalid UTF-8, interleaved JSON, non-object audit rows, raw-free recovery warnings, and embedded-line rejection.
- Add regressions for stale current and legacy consent requests, rejected out-of-range token lifetimes, accepted boundary lifetimes, and exact-boundary expiry.
- Add concurrent writer, stale revision, partial GUI update, and sanitized HTTP conflict regressions for vault write consistency.
- Add a GUI rendering regression that rejects prefix/suffix disclosure, raw option rendering, and derived-name output while mask mode is active.
- Make local release checks non-destructive, require detached exact-commit dry-runs, and add regressions proving source/artifact policy parity, complete artifact-pair scanning, unsafe-entry rejection, stable diagnostics, and preservation of pre-existing build outputs.
- Add MCP regressions proving undeclared consent-token injection and out-of-contract argument types fail closed without raw values, tokens, local paths, state mutation, or process loss.
- Add regressions proving malformed or oversized encrypted envelopes fail closed before key derivation while supported v1 encrypted vaults remain readable.
- Require Python 3.11-3.13 CI to build and install the wheel with the encrypted extra, fail on skipped encryption regressions, and reject a tampered synthetic ciphertext through the installed artifact.
- Add regressions proving weak new encryption and unacknowledged persistent decrypt fail before mutation, while explicit override/acknowledgement paths retain the supported round trip.
- Add encrypted-extra regressions for sidecar migration, plaintext-decrypt round trips, persisted token minimization, and cross-kind envelope rejection.
- Add fault-injection regressions proving wrong sidecar keys, malformed consent state, and oversized audit state leave the vault and both sidecars unchanged.
- Add regressions for colliding redacted purpose labels, request-to-grant binding preservation, nonprinting control rejection, restored-state validation, and raw-free public projections.
- Add regressions proving malformed persisted request IDs fail closed without echoing the ID, GUI token, local path, or traceback, while generated request IDs remain compatible.
- Add HTTP-boundary regressions proving unacknowledged plaintext saves fail without mutating the vault, acknowledged saves remain supported, and stale acknowledgements fail after destination or protection changes.
- Add regressions for permissive parents, symbolic-link and hard-link targets, target swaps, raw-free CLI failure output, artifact tampering, extra distributions, and workflow source/digest binding.
- Track and resolve all 27 findings from Deep Security Scan `13cfe285-a83a-4341-8081-c22982c1edfb` through public Issue #250 and linked review-gated PRs.
- Prepare the v0.1.17 package metadata, README install examples, and fresh isolated artifact evidence without authorizing a tag, release, or package publish.

## 0.1.16 - 2026-07-07

### Security And Privacy Changes

- Harden raw-looking purpose redaction against split email forms, ideographic dot variants, and invisible-character local path forms before audit and consent text detection.
- Extend regression coverage so consent request/list and audit metadata redact these raw-looking purpose variants to `[redacted]`.

### Documentation And Governance

- Updated README install examples so the PyPI long description for this patch candidate points to `agent-personal-vault==0.1.16`.
- Recorded the fresh v0.1.16 isolated artifact dry-run before any separate tag, release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

## 0.1.15 - 2026-07-07

### Security And Privacy Changes

- Strengthen raw-looking purpose redaction so Unicode compatibility characters such as fullwidth at-sign are normalized before audit and consent text detection.
- Return sanitized JSON `500` responses for GUI GET API failures instead of exposing Python tracebacks, GUI tokens, or local store paths to stderr.
- Extend regression coverage for compatibility-character purpose redaction across audit, consent request/list, MCP outputs, and GUI GET error handling.

### Documentation And Governance

- Sync remaining v0.1.14 publication-gate, RC packet/plan, roadmap, and historical public-review wording so current-state pointers use the published `v0.1.14` GitHub prerelease and PyPI `0.1.14` package while older snapshots are clearly historical.
- Updated README install examples so the PyPI long description for this patch candidate points to `agent-personal-vault==0.1.15`.
- Recorded the fresh v0.1.15 isolated artifact dry-run before any separate tag, release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

## 0.1.14 - 2026-07-06

### Security And Privacy Changes

- Redact GUI localhost access logs so token query strings are not reprinted to stderr after the initial human handoff URL.
- Return sanitized JSON `400` responses for malformed GUI POST bodies instead of dropping the response or exposing Python tracebacks.
- Clarify that `human_operated` audit metadata records the local approval path and is not proof of physical human presence, and document Windows permission/locking caveats.

### Documentation And Release Hygiene

- Sync publication-gate and historical RC packet current-state pointers to the then-published `v0.1.13` GitHub prerelease and PyPI `0.1.13` package, with `docs/RELEASE_READINESS.md` as the current-state source of truth.

## 0.1.13 - 2026-07-05

### Security And Privacy Changes

- Audit localhost GUI profile views as human-operated raw access metadata without storing raw values, full local paths, or full consent tokens in audit events.
- Add consent source metadata so direct human-operated grants and request approvals/denials can be distinguished in local consent and audit evidence.
- Extend regression coverage for GUI profile-view audit events and consent source metadata while keeping raw values and full consent ids out of audit output.

### Documentation And Release Hygiene

- Updated README install examples so the PyPI long description for this patch candidate points to `agent-personal-vault==0.1.13`.
- Synced publication and release-readiness documents after the post-`v0.1.12` Fable 5 audit-boundary hardening.
- Recorded the fresh v0.1.13 isolated artifact dry-run before any separate tag, release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

## 0.1.12 - 2026-07-05

### Security And Privacy Changes

- Harden CLI and MCP negative paths for valid JSON with invalid vault or consent state shapes so they do not emit tracebacks or local private paths.
- Use the encrypted store payload's recorded PBKDF2 iteration count during decryption, preserving compatibility if the default iteration constant changes later.
- Pin GitHub Actions used by the PyPI publish workflow to full commit SHAs.

### Documentation And Release Hygiene

- Mark `docs/LOCAL_GIT_PREP.md` as a historical pre-initialization checklist instead of current repository state.
- Updated README install examples so the PyPI long description for this patch candidate points to `agent-personal-vault==0.1.12`.
- Recorded the fresh v0.1.12 isolated artifact dry-run before any separate tag, release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

## 0.1.11 - 2026-07-04

### Security And Privacy Changes

- Broaden raw-looking task and purpose redaction for common local/Japanese PII-like shapes, including Japanese name pairs, Japanese address markers, DOB-like dates, ungrouped phone numbers, local path prefixes, postal codes, and long numeric IDs.
- Extend MCP consent and audit regression coverage so raw-looking purpose text stays out of agent-facing outputs and audit events.

### Documentation And Release Hygiene

- Updated README install examples so the PyPI long description for this patch candidate points to `agent-personal-vault==0.1.11`.
- Recorded the fresh v0.1.11 isolated artifact dry-run before any separate tag, release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

## 0.1.10 - 2026-07-04

### Security And Privacy Changes

- Add advisory detection for likely synced or cloud-backed vault store paths and warn in CLI `init`, CLI `check`, CLI `set`, and the GUI banner without echoing the full local store path.
- Add regression tests for the synced-store warning helper, CLI warning output, and GUI warning visibility while keeping raw values and full store paths out of warning text.

### Documentation And Release Hygiene

- Updated README install examples so the PyPI long description for this patch candidate points to `agent-personal-vault==0.1.10`.
- Recorded the fresh v0.1.10 isolated artifact dry-run before any separate tag, release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

## 0.1.9 - 2026-07-04

### Security And Privacy Changes

- Treat invalid consent expiry metadata as a sanitized consent error without raw values, private store paths, full consent tokens, or Python tracebacks.
- Clarify and test that MCP consent-token-looking inputs are not authentication or authorization boundaries and are not echoed back to agent-facing clients.
- Clarify that the MCP stdio server trusts the local process/client boundary and does not provide built-in authentication.
- Document that plaintext JSON stores can persist through backups, cloud sync, snapshots, manual copies, and terminal history around raw commands.
- Clarify that audit logs are raw-free metadata records, not immutable, signed, append-only, tamper-evident forensic logs.
- Add cross-process one-time consent consume regression coverage so concurrent clients cannot reuse the same consent.

### Documentation And Release Hygiene

- Updated README install examples so the PyPI long description for this patch candidate points to `agent-personal-vault==0.1.9`.
- Recorded the fresh v0.1.9 isolated artifact dry-run before any separate tag, release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

## 0.1.8 - 2026-07-04

### Security And Privacy Changes

- Redact `context --task` and MCP `apv.context` task echo text in planning hints so raw-looking task input is not reflected back to agent-facing outputs.
- Harden CLI negative error paths so expected local errors return concise messages without Python tracebacks, raw values, or local store-path leakage.
- Use private-mode temporary files during local vault and consent state writes before atomic replacement.

### Documentation And Release Hygiene

- Updated README install examples so the PyPI long description for this patch candidate points to `agent-personal-vault==0.1.8`.
- Recorded the fresh v0.1.8 isolated artifact dry-run before any separate tag, release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

## 0.1.7 - 2026-07-04

### Security And Privacy Changes

- Redact raw-looking `purpose` text containing email, phone, or postal-code-like values from agent-facing consent and audit outputs.
- Added MCP regression coverage that verifies `apv.request_consent` does not return raw stored values or raw-looking purpose text.

### Documentation And Release Hygiene

- Refreshed post-`v0.1.6` release/package status text after the GitHub prerelease and PyPI package were both published.
- Recorded the post-`v0.1.6` Opus product-review checkpoint, continued P1 monitoring areas, and stop conditions.
- Updated README install examples so the PyPI long description for this patch points to `agent-personal-vault==0.1.7`.

## 0.1.6 - 2026-07-04

### Security And Privacy Changes

- Added a CLI `set` warning that values are stored locally and are not encrypted at rest by default.
- Added a GUI manual-save confirmation for alpha, non-encrypted-by-default, dummy/local-only storage boundaries.

### Documentation And Release Hygiene

- Clarified the default storage location, one-key `unset` cleanup, and safe manual lifecycle for deleting a disposable test vault file.
- Tightened prerelease graduation criteria around warning coverage, cleanup documentation, raw-free audit/MCP/error behavior, and CI/security checks.
- Refreshed Trusted Publishing, manual token fallback, and announcement approval packet status after the `v0.1.5` OIDC publish.
- Updated README install examples so the PyPI long description for this patch points to `agent-personal-vault==0.1.6`.

## 0.1.5 - 2026-07-04

### Documentation And Release Hygiene

- Refreshed post-`v0.1.4` release/package status text after the GitHub prerelease and PyPI package were both published.
- Prepared the first Trusted Publishing OIDC publish validation patch, including release-readiness and package dry-run planning updates.
- Updated README install examples so the PyPI long description for this patch points to `agent-personal-vault==0.1.5`.

## 0.1.4 - 2026-07-03

### Security And Privacy Changes

- Hardened local consent state updates with a lock file so one-time consent tokens cannot be consumed twice under concurrent access.
- Made MCP unknown-key errors return a generic raw-free message instead of echoing invalid keys or allowed-key details back to an agent-facing client.

### Documentation And Release Hygiene

- Clarified that existing custom store parent directories are not automatically chmodded.
- Updated README install examples for the v0.1.4 package candidate.
- Refreshed announcement and release-readiness docs for the current `v0.1.3` / PyPI `0.1.3` state.
- Marked CLI `env` as a human-only bulk raw export path, outside the normal public-alpha agent/MCP flow.
- Clarified that CLI `check` is local-facing and may show a store path, while agent-facing status should use `context` or MCP raw-free tools.

## 0.1.3 - 2026-07-03

### Security And Privacy Changes

- Avoid changing permissions on existing custom store parent directories.
- Redact active raw-access consent grant IDs from agent-facing audit and consent listing surfaces.
- Sanitize unexpected MCP error responses so local store paths and internal filesystem details are not returned to MCP clients.
- Require explicit human acknowledgement for `env` bulk raw export and for `consent grant/request --action env`.
- Record guarded bulk raw export attempts as `env_bulk_export` audit events.
- Align the MCP server version with the package version.

### Documentation And Release Hygiene

- Update README install examples to the current public alpha package version, `0.1.3`.
- Treat local build outputs such as `dist/`, `build/`, and `*.egg-info/` as generated release-check cleanup targets so repository-root metadata checks do not pick up stale local package metadata.
- Refresh the package long description from the current README so PyPI can pick up the latest install example and safety-boundary wording after a separately approved package publish.

### Known Limitations

- This preparation does not create a GitHub release, tag, package publish, public announcement, repository setting change, branch deletion, Trusted Publishing activation, Claude Desktop UI operation, or API-billed validation.

## 0.1.2 - 2026-07-02

### Package And Release Preparation

- Refresh the package long description from the corrected README so the PyPI project page no longer shows the old `agent-personal-vault==0.1.0` install examples.

### Known Limitations

- This patch does not change runtime behavior.
- GitHub release creation, tag creation, package publish, and public announcement for v0.1.2 have not been performed.

## 0.1.1 - 2026-07-02

### v0.1.1 Candidate Scope

This v0.1.1 candidate is intentionally small. It includes Project-URL package metadata and documentation/governance updates only.

### User-Visible Changes

- Added raw-free task planning hints so agents can choose smaller candidate key sets before requesting raw access.
- Added public-alpha quickstart guidance for raw-free context, MCP context, consent request, GUI approval, CLI one-key retrieval, and audit review.
- Added MCP client setup guidance for stdio clients, Codex, Claude Desktop-style configuration, and Claude Code tool approval names.
- Added GUI audit summary and recent event viewing.
- Improved GUI consent handoff by displaying the approved consent id for CLI `get`.
- Improved GUI panel contrast and public-alpha usability details.

### Security And Privacy Changes

- Kept MCP raw-free by exposing planning, status, masked listing, and consent-request tools only.
- Allowed derived keys such as `FULL_NAME` in MCP consent requests without returning raw values.
- Added raw-free GUI profile-save audit logging.
- Triaged CodeQL path-injection alerts and kept local path handling bounded to local-user paths.
- Aligned public-alpha raw boundary docs around one-key raw retrieval.
- Fixed the MCP consent boundary so `apv.request_consent` accepts one-key `get` requests only and rejects bulk `env` requests.
- Added tests and release checks for local developer config exclusion, raw-free audit/consent behavior, MCP raw-free behavior, and one-key consent boundaries.

### Documentation And Governance

- Added prior art, product positioning, reputation risk, launch messaging, publication gate, and release readiness documentation.
- Added release/package dry-run planning and pre-RC entry criteria.
- Recorded terminal-only and Claude Desktop-like validation boundaries without claiming full Claude Desktop in-app live UX support.
- Documented that approval commands, including direct `consent grant`, are human-operated and not agent-facing.
- Added PyPI Trusted Publishing planning without enabling publisher settings or an active publishing workflow.
- Added branch cleanup candidate verification without deleting local or remote branches.
- Finalized the pre-announcement checklist, safe/forbidden wording, correction procedure, and public-alpha support-load expectations.
- Added v0.1.1 readiness and RC preparation notes that keep release, tag, package publish, announcement, repository settings, and branch deletion as separate approval lanes.

### Package And Release Preparation

- Added package metadata and console entry points for `agent-personal-vault`, `apv-gui`, and `apv-mcp`.
- Added Project-URL package metadata for Homepage, Source, Issues, and Documentation. This will appear on PyPI only after a future separately approved package publish.
- Performed local release/package dry-run checks for sdist and wheel contents without publishing.
- Updated package license metadata to avoid setuptools deprecation warnings.

### Known Limitations

- The project is public alpha and is not encrypted by default.
- Optional encryption is passphrase-managed; OS key store integration and recovery UX are not implemented.
- GUI localhost access is an operator convenience, not a hard multi-user security boundary.
- MCP host/client behavior differs by client. Generic stdio, Codex, and Claude Code paths have been validated; full Claude Desktop app restart and in-app live tool-call UX remain unvalidated without explicit approval and a non-interfering environment.
- GitHub release creation, tag creation, package publish, and public announcement for v0.1.1 have not been performed.
- PyPI Trusted Publishing is documented as a future hardening step but is not enabled.
- External user feedback and support load remain lightly observed and should be rechecked before release-candidate preparation.
