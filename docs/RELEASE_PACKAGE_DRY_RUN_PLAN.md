# Release/Package Dry-Run Plan

日本語タイトル: 配布前dry-run計画

status: draft-plan
classification: SAFE_CANDIDATE
last_updated: 2026-08-15

## Purpose

This document defines the dry-run checklist for a future GitHub release or package distribution of Agent Personal Vault.

It is a planning document only. It does not authorize a GitHub release, package publish, tag creation, public announcement, repository setting change, branch deletion, Claude Desktop app UI operation, or API-billed review path. Each of those actions requires separate explicit approval, or 明示承認.

Current package state:

- Latest GitHub prerelease: `v0.1.21`.
- Latest PyPI package: `0.1.21`.
- Latest Trusted Publisher documentation checkpoint before this status refresh: `ca43e894f9f3c274b9ff1c5fefbc7a91b95b4614`.
- Trusted Publishing setup was first validated by the `v0.1.5` PyPI publish and used again for each PyPI publish through `v0.1.21`. Package publishes through `v0.1.4` used the manual token fallback lane.
- `v0.1.21` is tagged, published as a GitHub prerelease, and published to PyPI.
- The manual `publish-package` workflow exists and is the approved OIDC publish lane after GitHub environment approval.
- GitHub environment `pypi` exists with required reviewer `Driedsandwich`, `prevent_self_review: false`, protected-branches-only deployment policy, no environment secrets, no stored PyPI token, and `can_admins_bypass: true`.
- PyPI Trusted Publisher is configured according to the PyPI project management UI confirmed by the project owner: GitHub, repository `Driedsandwich/agent-personal-vault`, workflow `pypi-publish.yml`, environment `pypi`.
- The Trusted Publisher was used successfully for PyPI publishes from `v0.1.5` through `v0.1.21`.
- Manual token publishing is now an emergency fallback only.
- The `v0.1.10` patch release was published after `v0.1.9` for synced or cloud-backed store path warning coverage.
- The `v0.1.11` patch release was published after `v0.1.10` for broader raw-like task and purpose redaction.
- The `v0.1.12` patch release was published after `v0.1.11` for invalid-state negative-path hardening, encrypted payload iteration compatibility, publish workflow SHA pinning, and historical local-Git documentation.
- The `v0.1.13` patch release was published after `v0.1.12` for GUI profile-view audit boundary metadata, consent source metadata, and README install example refresh.
- The `v0.1.14` patch release was published after `v0.1.13` for GUI token access-log redaction, sanitized malformed GUI POST responses, `human_operated` metadata clarification, and Windows permission/locking caveats.
- The `v0.1.15` patch release was published after `v0.1.14` for post-v0.1.14 docs synchronization, Unicode compatibility-character raw-looking purpose redaction, and sanitized GUI GET API error responses.
- The `v0.1.16` patch release was published after `v0.1.15` for purpose redaction hardening across split email forms, ideographic dot variants, and invisible-character local path forms.
- The `v0.1.17` patch release was published after `v0.1.16` to deliver the 27 individually tracked Deep Security Scan remediations and their regression coverage.
- The `v0.1.18` patch release was published after `v0.1.17` to deliver the GPTPro R2 data-integrity and release-governance follow-up.
- The `v0.1.19` patch release was published after `v0.1.18` to deliver versioned KDF profiles and the explicit human-operated v1-to-v2 migration path.
- The `v0.1.20` patch release was published after `v0.1.19` to deliver fail-closed privacy disposal while a KDF migration is incomplete.
- The `v0.1.21` patch release was published after `v0.1.20` to correct release-evidence digest labelling and require `cryptography>=50.0.0` for the encrypted extra.
- Older sections in this document are historical planning records unless a section explicitly says it is current.

## Trusted Publishing OIDC Publish Plan

Status date: 2026-07-04.

Current-state update (2026-10-25): PyPI latest is `0.1.21`; the most recently published GitHub release is `v0.1.21` (prerelease).

This section records the preflight plan that was used for the first Trusted Publishing OIDC publish and remains the baseline for future OIDC publishes. It does not authorize a version bump, GitHub tag creation, GitHub release creation or publish, PyPI package upload, SNS/blog announcement, repository setting change, branch deletion, Claude Desktop app UI operation, or API-billed validation.

### Current Verified State

- `v0.1.21` is published as a GitHub prerelease and points to `ca43e894f9f3c274b9ff1c5fefbc7a91b95b4614`.
- PyPI latest is `0.1.21`.
- The `publish-package` workflow is active and manually triggered through `workflow_dispatch`.
- GitHub environment `pypi` exists with required reviewer `Driedsandwich`, `prevent_self_review: false`, protected-branches-only deployment policy, no environment secrets, no stored PyPI token, and `can_admins_bypass: true`.
- PyPI Trusted Publisher is configured in the PyPI project management UI for GitHub repository `Driedsandwich/agent-personal-vault`, workflow `pypi-publish.yml`, and environment `pypi`.
- The `v0.1.21` OIDC publish workflow completed successfully as run `31872976542`.
- The `v0.1.21` publish produced PyPI provenance attestations for the wheel and sdist whose subjects match the public artifact digests and expected Trusted Publisher identity.
- Open CodeQL, Dependabot, and secret-scanning alerts were 0 during the post-publish check.

### Target Version And Version Bump

Do not use Trusted Publishing to republish an existing PyPI version. PyPI versions are immutable, and the workflow should stop if the target version already exists on PyPI.

For a future OIDC publish, use a new version only after a dedicated Issue/PR updates:

- `pyproject.toml` version;
- `CHANGELOG.md`;
- release/package dry-run evidence;
- any release-note text that must mention the publishing-lane change.

An OIDC publish may be an infrastructure-validation patch release if no runtime change is needed, but it still needs the same version, changelog, artifact, CI, and security checks as any package publish.

### Fresh Artifact Preflight

Before asking to run the OIDC workflow, rebuild artifacts from the approved tag or target commit and record:

- wheel and sdist filenames;
- file sizes;
- archive entry counts;
- SHA-256 hashes;
- `twine check` result;
- Project-URL metadata;
- strict forbidden-file scan result;
- PyPI absence for the exact target version.

Do not reuse previous local artifact hashes as authorization for an OIDC publish.

### Approval Lanes

Keep each OIDC publish split into separate approvals:

1. Version-bump PR, including `CHANGELOG.md` and fresh artifact dry-run evidence.
2. GitHub tag creation for the approved commit.
3. GitHub prerelease draft and publish for the approved tag, if still desired before package upload.
4. OIDC publish workflow dispatch using the approved tag and exact confirmation phrase.
5. Post-publish verification of PyPI page, install, console scripts, Project-URL metadata, Actions logs, security alerts, and open Issue/PR state.
6. Any SNS/blog/community announcement as a separate optional lane.

### Stop Conditions

Stop before an OIDC publish if any of these are true:

- The target version already exists on PyPI.
- The workflow filename, repository, owner, or environment no longer matches the PyPI Trusted Publisher settings.
- The `publish` job lacks `id-token: write` or does not use the protected `pypi` environment.
- The workflow can publish from a branch or unapproved ref instead of the approved tag.
- GitHub environment approval is missing, bypassed unexpectedly, or changed without a separate repository-settings approval.
- CI, CodeQL, Dependabot, secret scanning, local release-check, `twine check`, or strict artifact scan fails.
- Artifacts, docs, workflow logs, Issues, PRs, or release text contain raw personal data, secrets, private local paths, vault files, consent files, audit files, generated databases, or private support details.
- The requested action also includes repository setting changes, branch deletion, SNS/blog announcement, Claude Desktop app UI operation, API-billed validation, or manual token fallback without separate explicit emergency approval.

### Rollback

Trusted Publishing upload rollback cannot rely on deleting an already published package version.

Prepared rollback actions:

- stop announcements and external promotion;
- open a corrective Issue and PR;
- publish a patch release through the approved lane if the package is wrong but not unsafe;
- yank the PyPI release only if the package is unsafe and yanking is separately approved;
- correct GitHub release notes if the release text is wrong;
- disable or revert the publish workflow through PR if workflow behavior is wrong;
- remove or correct the PyPI Trusted Publisher entry only through a separate PyPI account-settings approval;
- keep a short post-incident note without raw personal data, secrets, private paths, or private support details.

## v0.1.23 Security Patch Candidate Dry-Run

Status date: 2026-12-22.

Tracking PR: the `v0.1.23` candidate pull request. `v0.1.22` was prepared on 2026-11-27 but never tagged, released, or published, so this candidate carries its changes as well.

This section records the package dry-run for the `v0.1.23` security patch candidate based on main commit `32dff5c174064288dabc4304ef8074c8dc73475e` plus the GUI change and this dry-run evidence update. It does not merge the candidate or authorize a tag, GitHub release, package publish, announcement, repository setting change, or PyPI setting change. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.21` to `0.1.23`;
- ship the GUI log redaction fix for Python 3.15 and the GUI error-response `TypeError` fix merged in #341;
- ship the refreshed full-SHA GitHub Actions pins, including `pypa/gh-action-pypi-publish` v1.14.3 for `GHSA-5xjx-3w67-w9x9`, and the refreshed hash-pinned release build tools;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.23`;
- ship the local GUI launch, consent binding, sidecar migration, encryption status, and MCP `list_masked` hardening merged in #344, and the same-origin GUI bootstrap continuation merged in #346;
- ship the consent request binding, GUI request checks and limits, vault marker, temporary-file, passphrase, and store-path hardening merged in #347;
- ship the per-launch GUI page key and frame refusal;
- run the publish workflow's artifact scan and manifest checks from the dispatch commit (#345).

Local dry-run results:

- Fresh isolated build source: a clean clone fetched candidate commit `b4f1dffc8254f6958790f96eaaf32abc3403b8bb` on a separate Linux build host, in randomized temporary storage outside any maintainer working tree. This commit differs from the final candidate head only in this dry-run section of `docs/RELEASE_PACKAGE_DRY_RUN_PLAN.md`, which is not included in the wheel or sdist.
- Hash-pinned release requirements installed successfully with Python 3.14.4, pip 26.2.2, setuptools 84.2.1, build 1.6.1, packaging 26.3, and pyproject-hooks 1.3.3; Twine and `cryptography==50.0.0` were installed only in temporary validation environments.
- Final `python scripts/check_release.py`: passed with 250 tests (39 encryption tests skipped because `cryptography` is not installed in the release-build environment; PR CI runs them in the encrypted-artifact jobs); 27 Python source files compiled and the source privacy policy passed for the complete source inventory.
- `python -m build --no-isolation`: completed for exactly one wheel and one sdist; `twine check` passed for both artifacts.
- Strict artifact privacy policy passed for every regular entry in the complete wheel/sdist pair. The sdist contains only the package, `PKG-INFO`, egg-info metadata, tests, `README.md`, `LICENSE`, `pyproject.toml`, and `setup.cfg`.
- Wheel metadata reports `agent-personal-vault` version `0.1.23`, contains the `0.1.23` README install examples, and requires exactly `cryptography>=50.0.0` for the encrypted extra.
- README bytes and the wheel's embedded metadata description body match exactly at SHA-256 `4d74098e7fafcf6f5d1455fbe2016d997cdc2a43978fc9e7fe56964790766b2a`. The distinct complete wheel METADATA digest is `098f6414006c225d99b4c29362124fed97a6d6cde8c35812e805a414f76679c3`.
- PyPI `0.1.23` absence check returned HTTP 404 during candidate preparation.
- A fresh virtual environment installed the wheel with `cryptography==50.0.0`, reported version `0.1.23`, exposed `agent-personal-vault`, `apv-gui`, and `apv-mcp`, and passed `scripts/check_encrypted_artifact.py` (installed encrypted round trip, tamper rejection, and v1-to-v2 migration).
- The candidate checkout had no tracked-file changes after the dry-run.
- Project-URL metadata in the wheel:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.23-py3-none-any.whl` | 70,599 bytes | 21 | `9c0bc0805887a5ac3a6646d5f86db125dcb45ac7c5fb9229082e3ffc014f619b` |
| `agent_personal_vault-0.1.23.tar.gz` | 117,729 bytes | 35 | `27895b5cad48472a87722834dd63a06a2509cf9b4b2aa3cdeeb9e54a0db06efb` |

These hashes identify this dry-run's files only. They do not authorize upload and are not a cross-environment reproducible-build claim. A later publish approval must bind freshly rebuilt artifacts to the approved tag and commit through the canonical release manifest workflow.

Stop conditions before any later merge or publish lane:

- PyPI `0.1.23` exists before the separately approved package publish;
- any artifact includes local vault data, consent state, audit state, credentials, private paths, incomplete inventory, nonregular entries, or undecodable text;
- package or installed metadata does not report version `0.1.23`, does not require exactly `cryptography>=50.0.0` for the encrypted extra, or the installed exact-floor check does not use `cryptography==50.0.0`;
- README bytes and the wheel/sdist embedded description bodies differ, or a METADATA-file digest is labelled as a README/description-body digest;
- source privacy scan, artifact privacy scan, installed-artifact encryption test, local release-check, PR CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes merge, tag creation, release creation, package publish, announcement, repository setting change, or PyPI setting change without separate explicit approval.

## v0.1.21 R004 Corrective Patch Candidate Dry-Run

Status date: 2026-08-15.

Tracking Issue: #331.

This section records the package dry-run for the `v0.1.21` APV-R004-F008/F009 corrective patch candidate based on main commit `74e3045c0e75b5b00d95596ca2b573509d58d9ff` plus the reviewed version, changelog, README, and dry-run evidence changes. It does not merge the candidate or authorize a tag, GitHub release, package publish, announcement, repository setting change, or PyPI setting change. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.20` to `0.1.21`;
- distinguish the README/PyPI description-body digest from the complete wheel METADATA digest and require the embedded description bytes to match the release README bytes exactly;
- raise the encrypted extra to `cryptography>=50.0.0`, test that exact floor across Python 3.11-3.13 CI, and prevent the public install example from retaining a 44-49 series dependency;
- retain `TEMP-R004-001` as a recurrence monitor rather than claiming the one-off GUI cleanup failure is resolved or reproducible;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.21`.

Local dry-run results:

- Fresh isolated build source: 66 tracked files copied physically from the reviewed working tree into randomized repository-external temporary storage; every copied file matched its source hash and had a distinct device/inode identity from its source.
- Hash-pinned release requirements installed successfully with Python 3.12.13, pip 26.2.1, setuptools 84.0.0, build 1.5.0, packaging 26.3, and pyproject-hooks 1.2.0; Twine 6.2.0 and `cryptography==50.0.0` were installed only in the temporary validation environment.
- The four focused release-assurance regressions passed for current publication-state compatibility, exact README/description-byte binding, mismatch rejection, and the supported encrypted dependency floor.
- Final `python scripts/check_release.py`: passed in the isolated source copy with 235 tests and no skips; 26 Python source files compiled and the source privacy policy passed for the complete source inventory.
- `python -m build --no-isolation`: completed for exactly one wheel and one sdist; `twine check` passed for both artifacts.
- Strict artifact privacy policy passed for every regular entry in the complete wheel/sdist pair.
- Wheel and sdist metadata both report `agent-personal-vault` version `0.1.21`, contain the `0.1.21` README install examples, and require exactly `cryptography>=50.0.0` for the encrypted extra.
- README bytes and both embedded metadata description bodies match exactly at SHA-256 `ad5d84dfa7b80eb1939b3cbe169a6d269ce27031dd3bdda1addfa2f2958b59c3`. The distinct complete METADATA/PKG-INFO digest is `114822263990791a0e5aec49d161479c2c64428133e75dd37e58cada52b21353`.
- PyPI `0.1.21` absence check returned HTTP 404 during candidate preparation.
- A fresh virtual environment installed the wheel with `cryptography==50.0.0`, exposed `agent-personal-vault`, `apv-gui`, and `apv-mcp`, and passed the installed encrypted round-trip, tamper-rejection, and v1-to-v2 migration smoke test.
- Project-URL metadata in both artifacts:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.21-py3-none-any.whl` | 69,231 bytes | 21 | `9639e74d8a01861ece97e643f3515b0f4b837008381d2f55974dcc1088ef5e52` |
| `agent_personal_vault-0.1.21.tar.gz` | 111,570 bytes | 34 | `2f23a77177e6c08144a01191d24da5190ee0ab3b714cfaed4af4f67aea9f709f` |

These hashes identify this dry-run's files only. They do not authorize upload and are not a cross-environment reproducible-build claim. A later publish approval must bind freshly rebuilt artifacts to the approved tag and commit through the canonical release manifest workflow.

Post-publish state recorded during the `v0.1.21` sync:

- PyPI latest is `0.1.21`, and GitHub release `v0.1.21` is published as a prerelease pointing to `ca43e894f9f3c274b9ff1c5fefbc7a91b95b4614`.
- Trusted Publishing OIDC run `31872976542` completed successfully after the `pypi` environment approval.
- The approved GitHub artifact archive digest is `sha256:e4a29845c21a8bd8e74acd25ff2f85062ddc36c928650a3b9069edc352cc66ba`; canonical manifest SHA-256 is `bad633293a3b8b88514e9daa0df7c8598ad16fd606e9ed9de18c3b16f4fb4f6d`.
- Public wheel and sdist SHA-256 are `b0ca4e7a58a6962c07f54aca59f3d631beae88039385dba0fbc3ed4bc6dcd63d` and `eaae9cd4d786287b6f7d772d4b71f967036351fb2ff44b090864a44972acddd2`; both match the canonical manifest.
- Strict artifact privacy scanning passed for the public wheel/sdist pair.
- A fresh encrypted-extra install confirmed version `0.1.21`, `cryptography==50.0.0`, all three console scripts, Project-URL metadata, encrypted round trip, tamper rejection, and v1-to-v2 KDF migration.
- The release-commit README bytes and both embedded metadata description bodies match exactly at SHA-256 `ad5d84dfa7b80eb1939b3cbe169a6d269ce27031dd3bdda1addfa2f2958b59c3`.
- The separate complete METADATA/PKG-INFO digest is `114822263990791a0e5aec49d161479c2c64428133e75dd37e58cada52b21353`; it is not labelled as the README or description-body digest.
- PyPI integrity provenance endpoints returned the expected GitHub Trusted Publisher identity and attestation subjects matching both public artifact digests.

Public artifact records:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.21-py3-none-any.whl` | 69,231 bytes | `b0ca4e7a58a6962c07f54aca59f3d631beae88039385dba0fbc3ed4bc6dcd63d` |
| `agent_personal_vault-0.1.21.tar.gz` | 111,233 bytes | `eaae9cd4d786287b6f7d772d4b71f967036351fb2ff44b090864a44972acddd2` |

Stop conditions before any later merge or publish lane:

- PyPI `0.1.21` exists before the separately approved package publish;
- any artifact includes local vault data, consent state, audit state, credentials, private paths, incomplete inventory, nonregular entries, or undecodable text;
- package or installed metadata does not report version `0.1.21`, does not require exactly `cryptography>=50.0.0` for the encrypted extra, or the installed exact-floor check does not use `cryptography==50.0.0`;
- README bytes and the wheel/sdist embedded description bodies differ, or a METADATA-file digest is labelled as a README/description-body digest;
- source privacy scan, artifact privacy scan, installed-artifact encryption test, local release-check, PR CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes merge, tag creation, release creation, package publish, announcement, repository setting change, or PyPI setting change without separate explicit approval.

## v0.1.20 Privacy Disposal Corrective Patch Candidate Dry-Run

Status date: 2026-08-15.

Tracking Issue: #324.

This section records the package dry-run for the `v0.1.20` privacy-disposal corrective patch candidate based on main commit `992fdfb9de707119728211fa3fa81246d4d90e4e` plus the reviewed version, changelog, README, and dry-run evidence changes. It does not merge the candidate or authorize a tag, GitHub release, package publish, announcement, repository setting change, or PyPI setting change. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.19` to `0.1.20`;
- deliver the APV-R003-F007 fix that acquires the KDF migration guard before privacy disposal and fails closed without changing primary, backup, staging, or journal state while migration is incomplete;
- retain normal disposal after explicit migration resume or rollback and return only a sanitized resume-or-rollback instruction on rejection;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.20`.

Local dry-run results:

- Fresh isolated build source: 66 tracked files copied physically from the reviewed working tree into randomized repository-external temporary storage; every copied file had a distinct device/inode identity from its source.
- Hash-pinned release build requirements installed successfully; Twine 6.2.0 and `cryptography==44.0.0` were installed only in the temporary validation environment.
- All 5 focused APV-R003-F007 regressions passed for preparing/ready no-mutation, resume/rollback completion, sanitized CLI output, and global-guard lock ordering.
- Final `python scripts/check_release.py`: passed in the isolated source copy with 233 tests; source privacy policy passed for the complete source inventory.
- `python -m build --no-isolation`: completed for exactly one wheel and one sdist.
- `twine check`: passed for both artifacts.
- Strict artifact privacy policy passed for every regular entry in the complete wheel/sdist pair.
- Wheel and sdist metadata both report `agent-personal-vault` version `0.1.20`, contain the `0.1.20` README install examples without the former `0.1.19` pinned examples, and preserve the then-current `cryptography>=44` encrypted-extra requirement. The post-release corrective branch raises the next package metadata to `cryptography>=50.0.0`; it does not alter the already-published `0.1.20` artifacts.
- PyPI `0.1.20` was absent during candidate preparation.
- A fresh virtual environment installed the wheel with `cryptography==44.0.0`, exposed `agent-personal-vault`, `apv-gui`, and `apv-mcp`, and passed the installed encrypted round-trip, tamper-rejection, and v1-to-v2 migration smoke test.
- Project-URL metadata in both artifacts:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.20-py3-none-any.whl` | 69,169 bytes | 21 | `661648671720356f3a306d8abdb8720f34a232779b38498e5dba4eb41e0c0957` |
| `agent_personal_vault-0.1.20.tar.gz` | 111,372 bytes | 30 | `c412b8f11e8ea3ab75b3712d35d00f0e20f7a7c87e48beeaf74ab58edf72da49` |

These hashes identify this dry-run's files only. They do not authorize upload and are not a cross-environment reproducible-build claim. A later publish approval must bind freshly rebuilt artifacts to the approved tag and commit through the canonical release manifest workflow.

Post-publish state recorded during the `v0.1.20` sync:

- PyPI latest is `0.1.20`, and GitHub release `v0.1.20` is published as a prerelease pointing to `a1e596edd68f866abc16d4caaa1d6e45e82901e7`.
- Trusted Publishing OIDC run `31861781694` completed successfully after the `pypi` environment approval.
- The approved GitHub artifact archive digest is `sha256:9856d17c331ae1a7473144d0d01b5d59f9dda5aa62340e5588b17855f833081e`; canonical manifest SHA-256 is `421a4fe2a9f442797bcb67f926b6d9ee9f802a64f25dd6816667ea182c69c8e3`.
- Public wheel and sdist SHA-256 are `8e6157855eb71bf1c45091c7b217a7f2a5b5a8a6ebe2fc621d5dc81eb41681b3` and `298dd739f10d885b03605e7743372e7da3bb5076ec55b0b93e40160843d827f5`; both match the canonical manifest.
- Strict artifact privacy scanning passed for the public wheel/sdist pair.
- A fresh encrypted-extra install confirmed version `0.1.20`, all three console scripts, Project-URL metadata, encrypted round trip, tamper rejection, and v1-to-v2 KDF migration.
- The release-commit README bytes and the PyPI/wheel METADATA description body match exactly at SHA-256 `852c4d6c06cc20b0ea7853f36f5d86dcca82eed297cf3a44120c0635e022e30d`.
- The separate SHA-256 of the complete wheel METADATA file, including headers and the description body, is `53e2e56ca408eb5fad5601b6684ca161eb7be42a754045c8c117ee3880ee3cbf`; it is not the README/description-body digest.
- PyPI integrity provenance endpoints returned the expected GitHub Trusted Publisher identity and attestation subjects matching both public artifact digests.

Public artifact records:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.20-py3-none-any.whl` | 69,169 bytes | `8e6157855eb71bf1c45091c7b217a7f2a5b5a8a6ebe2fc621d5dc81eb41681b3` |
| `agent_personal_vault-0.1.20.tar.gz` | 110,864 bytes | `298dd739f10d885b03605e7743372e7da3bb5076ec55b0b93e40160843d827f5` |

Stop conditions before any later merge or publish lane:

- PyPI `0.1.20` exists before the separately approved package publish;
- any artifact includes local vault data, consent state, audit state, credentials, private paths, incomplete inventory, nonregular entries, or undecodable text;
- package or installed metadata does not report version `0.1.20`, the corrective source metadata does not require exactly `cryptography>=50.0.0` for the encrypted extra, or the installed exact-floor check does not use `cryptography==50.0.0`;
- source privacy scan, artifact privacy scan, installed-artifact encryption test, local release-check, PR CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes merge, tag creation, release creation, package publish, announcement, repository setting change, or PyPI setting change without separate explicit approval.

## v0.1.19 Versioned KDF Migration Patch Candidate Dry-Run

Status date: 2026-08-14.

Tracking Issue: #318.

This section records the package dry-run for the `v0.1.19` versioned KDF migration patch candidate based on main commit `da64842453b6130c558f6f854de026895de15a3b` plus the reviewed version, changelog, README, and dry-run evidence changes. It does not merge the candidate or authorize a tag, GitHub release, package publish, announcement, repository setting change, or PyPI setting change. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.18` to `0.1.19`;
- retain strict version 1 PBKDF2 read compatibility and ordinary-write profile preservation while using the allowlisted Argon2id version 2 profile for new encryption;
- include the human-operated CLI-only KDF upgrade, resume, and rollback path with complete vault, consent, and audit prevalidation;
- include owner-only encrypted recovery artifacts, fail-closed ordinary writes during incomplete migration, and idempotent resume or rollback;
- raise the encrypted extra to `cryptography>=44` and validate the exact lower bound;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.19`.

Local dry-run results:

- Fresh isolated build source: 66 tracked files copied physically from the reviewed working tree into randomized repository-external temporary storage; every copied file had a distinct device/inode identity from its source.
- Temporary build environment: Python 3.14.6 with the repository's hash-pinned build requirements; Twine 6.2.0 was installed only in the temporary validation environment.
- `cryptography==44.0.0`: all 19 focused KDF migration tests passed.
- `python scripts/check_release.py`: passed in the isolated source copy with 228 tests; source privacy policy passed for the complete source inventory.
- `python -m build --no-isolation`: completed for exactly one wheel and one sdist.
- `twine check`: passed for both artifacts.
- Strict artifact privacy policy passed for every regular entry in the complete wheel/sdist pair.
- Wheel and sdist metadata both report `agent-personal-vault` version `0.1.19`, require `cryptography>=44` for the encrypted extra, contain the `0.1.19` README install examples, and do not contain the former `0.1.18` pinned install examples.
- PyPI `0.1.19` absence check returned HTTP 404 during candidate preparation.
- A fresh virtual environment installed the wheel with `cryptography==44.0.0`, exposed `agent-personal-vault`, `apv-gui`, and `apv-mcp`, and passed the installed v1-to-v2 migration, encrypted round-trip, and tamper-rejection test.
- Project-URL metadata in both artifacts:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.19-py3-none-any.whl` | 68,910 bytes | 21 | `68fc573a98ce5f9d6ecf2380b7a86259a8c56a74393a0cf9098d283191527b0d` |
| `agent_personal_vault-0.1.19.tar.gz` | 109,808 bytes | 30 | `5fc358dcb2f4caac7da06e3ca3f20503dcffd7c4e994cc5e12a1ed73ca334715` |

These hashes identify this dry-run's files only. They do not authorize upload and are not a cross-environment reproducible-build claim. A later publish approval must bind freshly rebuilt artifacts to the approved tag and commit through the canonical release manifest workflow.

Post-publish state recorded during the `v0.1.19` sync:

- PyPI latest is `0.1.19`, and GitHub release `v0.1.19` is published as a prerelease pointing to `0aecd737a4dfbb5aa10b4d946739c8cb1937ebf0`.
- Trusted Publishing OIDC run `31849828594` completed successfully after the `pypi` environment approval.
- The approved GitHub artifact archive digest is `sha256:1d001efd12105fb34d824566f797087088076176ac202bd3c96d3a374def50cf`; canonical manifest SHA-256 is `3898d7f9757fe843ac32b1ca656fee88c52052bce08eb9cb8cab5c8fdc4ef627`.
- Public wheel and sdist SHA-256 are `3918a4c056ef7408781536cbb5adf712ca118117f7c69a65009ffb79b2d1833d` and `665167ca7b8a060fe1c6a64d6509977ca2306dd6ee00e6023d80eea7dcd858e1`; both match the canonical manifest.
- Strict artifact privacy scanning passed for the public wheel/sdist pair.
- A fresh encrypted-extra install confirmed version `0.1.19`, all three console scripts, Project-URL metadata, encrypted round trip, tamper rejection, and v1-to-v2 KDF migration.
- The PyPI long description matches the current README exactly at SHA-256 `80a652bc09a80e05721276e9c12bf63300456b0526411cf8df31794ef0eef5bf`.
- PyPI integrity provenance endpoints returned the expected GitHub Trusted Publisher identity and attestation subjects matching both public artifact digests.

Public artifact records:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.19-py3-none-any.whl` | 68,910 bytes | `3918a4c056ef7408781536cbb5adf712ca118117f7c69a65009ffb79b2d1833d` |
| `agent_personal_vault-0.1.19.tar.gz` | 109,624 bytes | `665167ca7b8a060fe1c6a64d6509977ca2306dd6ee00e6023d80eea7dcd858e1` |

Stop conditions before any later merge or publish lane:

- PyPI `0.1.19` exists before the separately approved package publish;
- any artifact includes local vault data, consent state, audit state, credentials, private paths, incomplete inventory, nonregular entries, or undecodable text;
- package or installed metadata does not report version `0.1.19` or the encrypted extra does not require `cryptography>=44`;
- source privacy scan, artifact privacy scan, exact-lower-bound KDF tests, installed-artifact migration, local release-check, PR CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes merge, tag creation, release creation, package publish, announcement, repository setting change, or PyPI setting change without separate explicit approval.

## v0.1.18 GPTPro R2 Data Integrity Patch Candidate Dry-Run

Status date: 2026-08-14.

Tracking Issue: #311.

This section records the package dry-run for the `v0.1.18` GPTPro R2 data-integrity patch candidate based on `5a98f404765827750fa5e139887d2c9158aa7b92`. It does not merge the candidate or authorize a history rewrite, branch deletion, tag, GitHub release, package publish, announcement, repository or PyPI setting change, Claude Desktop app UI operation, or API-billed validation. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.17` to `0.1.18`;
- include phone-number preserve-or-reject handling and calendar-valid full/month-only date validation;
- include CLI and GUI regressions proving invalid structured input leaves vault and audit state unchanged;
- include the consent-token guidance correction, publication-gate synchronization, and required test-workflow full-SHA pinning already merged to `main`;
- keep Issue #305 and Issue #309 open and exclude KDF migration and repository-history rewriting from this candidate;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.18`.

Local dry-run results:

- Fresh isolated build source: 61 tracked files copied physically from the reviewed working tree into randomized repository-external temporary storage; every copied file had a distinct device/inode identity from its source.
- Temporary build environment: Python 3.14.6 with the repository's hash-pinned build requirements; Twine 6.2.0 was installed only in the temporary validation environment.
- `python scripts/check_release.py`: passed in the isolated source copy with 209 tests and 14 skips; source privacy policy passed for the complete source inventory.
- `python -m build --no-isolation`: completed for exactly one wheel and one sdist.
- `twine check`: passed for both artifacts.
- Strict artifact privacy policy passed for every regular entry in the complete wheel/sdist pair.
- Wheel and sdist metadata both report `agent-personal-vault` version `0.1.18`, contain the `0.1.18` README install examples, and do not contain the former `0.1.17` pinned install examples.
- PyPI `0.1.18` absence check returned HTTP 404 during candidate preparation.
- A fresh virtual environment installed the wheel with the `encrypted` extra, exposed `agent-personal-vault`, `apv-gui`, and `apv-mcp`, and passed `scripts/check_encrypted_artifact.py` with a synthetic encrypted round trip and tamper rejection.
- Project-URL metadata in both artifacts:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.18-py3-none-any.whl` | 61,827 bytes | 19 | `c6f996689a57a801334f038d2f0efe69fcb8158bef4f7a0338ccd74e04e71b97` |
| `agent_personal_vault-0.1.18.tar.gz` | 98,904 bytes | 27 | `061d21d765cd62f28c27083755279555970e8bb43fad61d00aac400dc35d3ff7` |

The hashes in the preceding local dry-run artifact table identify only the files built during candidate preparation. They did not authorize upload and are not a cross-environment reproducible-build claim. The separate post-publish record below identifies the artifacts approved and uploaded through the canonical release manifest workflow.

Post-publish state recorded during the `v0.1.18` sync:

- PyPI latest is `0.1.18`, and GitHub release `v0.1.18` is published as a prerelease pointing to `d89a5333647670e2320320b9e154d42bc8aafe95`.
- Trusted Publishing OIDC run `31783709421` completed successfully after the `pypi` environment approval.
- The canonical artifact bundle digest is `sha256:3aad870a694646dea9d5e387b0bcc4b69e697c0588e75903db42f70621788111`.
- Public wheel and sdist SHA-256 are `6d5a610aa1c9924b65ac978579702eac2b5fc78ba8a53c343c3c0673932f5c4a` and `25375a942bad77bec7713564a94139c8bb3b53fb02b835dad218442f1ed4cfe8`; both match the canonical publish manifest.
- Strict artifact scanning passed for the complete public wheel/sdist pair.
- A fresh encrypted-extra install confirmed version `0.1.18`, all three console scripts, Project-URL metadata, and synthetic encrypted round-trip/tamper rejection.
- The PyPI long description matches the current README exactly and contains `agent-personal-vault==0.1.18`.
- PyPI integrity provenance endpoints returned attestation subjects matching both public artifact digests.
- Issues #305 and #309 remain open and intentionally outside this patch; open PRs and open CodeQL, Dependabot, and secret-scanning alerts were 0 before this status-sync Issue was opened.

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.18-py3-none-any.whl` | 61,827 bytes | `6d5a610aa1c9924b65ac978579702eac2b5fc78ba8a53c343c3c0673932f5c4a` |
| `agent_personal_vault-0.1.18.tar.gz` | 98,599 bytes | `25375a942bad77bec7713564a94139c8bb3b53fb02b835dad218442f1ed4cfe8` |

Stop conditions before any later merge or publish lane:

- PyPI `0.1.18` exists before the separately approved package publish;
- either open design Issue #305 or #309 is silently closed, or the KDF/history work enters this candidate;
- any artifact includes local vault data, consent state, audit state, credentials, private paths, incomplete inventory, nonregular entries, or undecodable text;
- package or installed metadata does not report version `0.1.18`;
- source privacy scan, artifact privacy scan, encrypted-extra installed-artifact test, local release-check, PR CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes merge, history rewrite, branch deletion, tag creation, release creation, package publish, announcement, repository or PyPI setting change, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

## v0.1.17 Deep Security Scan Remediation Patch Candidate Dry-Run

Status date: 2026-08-14.

Tracking Issue: #301.

This section records the package dry-run for the `v0.1.17` Deep Security Scan remediation patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI setting change, Claude Desktop app UI operation, or API-billed validation. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.16` to `0.1.17`;
- move the 27 post-`v0.1.16` Deep Security Scan remediations and their regression coverage into the `0.1.17` changelog entry;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.17`;
- retain the documented public-alpha limitations and separate approval lanes.

Local dry-run results:

- Fresh isolated build source: 61 tracked files copied physically from the reviewed working tree into a randomized repository-external temporary directory; every copied file had a distinct device/inode identity from its source.
- Temporary build environment: Python 3.14.6 with the repository's hash-pinned build requirements; Twine 6.2.0 was installed only in the temporary validation environment.
- `python scripts/check_release.py`: passed in the isolated source copy with 202 tests and 14 skips; source privacy policy passed for the complete source inventory.
- `python -m build --no-isolation`: completed for one wheel and one sdist.
- `twine check`: passed for both artifacts.
- Strict artifact privacy policy passed for every regular entry in the complete wheel/sdist pair.
- Wheel and sdist metadata both report `agent-personal-vault` version `0.1.17`.
- PyPI `0.1.17` absence check returned HTTP 404 before candidate preparation.
- A fresh virtual environment installed the wheel with the `encrypted` extra, exposed all three console scripts, and passed `scripts/check_encrypted_artifact.py` with a synthetic encrypted round trip and tamper rejection.
- Project-URL metadata in both artifacts:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.17-py3-none-any.whl` | 61,568 bytes | 19 | `46c6a42b6e1bd9451dbfc6d1f5afb268e2164eeffd9a1976870982c6ff96e934` |
| `agent_personal_vault-0.1.17.tar.gz` | 97,422 bytes | 27 | `ae863634e281bb967d8abbfd2e2a615e0a7454b0d2dd9d29838308115c41e6c4` |

These hashes identify this dry-run's files only. They do not authorize upload and are not a cross-environment reproducible-build claim. A later publish approval must bind freshly rebuilt artifacts to the approved tag and commit through the canonical release manifest workflow.

Post-publish state recorded during the `v0.1.17` sync:

- PyPI latest is `0.1.17`, and GitHub release `v0.1.17` is published as a prerelease pointing to `acb20a7dd86c0cc5d6324c408cc5e09c2ccfe6c5`.
- Trusted Publishing OIDC run `31765412595` completed successfully.
- The approved artifact archive digest is `sha256:e8dabe253235cb12a09c6ff7756d333a3972de84d06879d3b9b17c4bd03ef62b`, and the canonical manifest SHA-256 is `92a780921e6e10c5383f5cd96712882a820adb7b0f3efea504e06efb5a402934`.
- PyPI integrity endpoints expose provenance/attestation data for the wheel and sdist.
- A fresh encrypted-extra install confirmed version `0.1.17`, all three console scripts, Project-URL metadata, and synthetic encrypted round-trip/tamper rejection.
- The PyPI long description contains `agent-personal-vault==0.1.17`.
- Open CodeQL, Dependabot, and secret-scanning alerts were 0. Open GitHub state before Issue #303 was opened was 0 Issues and 0 PRs.

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.17-py3-none-any.whl` | 61,568 bytes | `e2ae3792b5bcc9dac2a786aedcd4eed9912b362d4fb695093b6f7b7b4693890f` |
| `agent_personal_vault-0.1.17.tar.gz` | 97,076 bytes | `b5d7f832bc1235511bd1c1007f5c18a55401b6646f7e4f98627a8a64096d6197` |

Stop conditions before any later publish lane:

- PyPI `0.1.17` exists before the separately approved package publish;
- any generated artifact includes local vault data, consent state, audit state, credentials, private paths, incomplete inventory, nonregular entries, or undecodable text;
- package or installed metadata does not report version `0.1.17`;
- source privacy scan, artifact privacy scan, encrypted-extra installed-artifact test, local release-check, PR CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes merge, release creation, tag creation, package publish, announcement, repository setting change, branch deletion, PyPI setting change, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

## v0.1.16 Purpose Redaction Hardening Patch Candidate Dry-Run

Status date: 2026-07-07.

Tracking Issue: #243.

This section records the package dry-run for the `v0.1.16` purpose redaction hardening patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.15` to `0.1.16`;
- move the post-`v0.1.15` purpose redaction hardening into the `0.1.16` changelog entry;
- include split email, ideographic dot, and invisible-character local path variants in raw-looking purpose redaction coverage;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.16`.

Local dry-run results:

- Fresh isolated artifact build path: `/tmp/apv-v016-dry-run`.
- Temporary build/twine environment: temporary local virtual environment.
- `python -m build`: completed.
- `twine check dist/*`: passed for sdist and wheel.
- Wheel metadata reports version `0.1.16`.
- PyPI `0.1.16` absence check returned HTTP 404 before the candidate preparation work.
- Project-URL metadata:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file entry and text scan found no bundled `vault.json`, `consents.json`, `audit.jsonl`, `.pypirc`, `.env`, private job profile file, username-specific path fragment, private project path fragment, or `/Users/` path in artifact entries/text.

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.16-py3-none-any.whl` | 39,423 bytes | 15 | `d66b001a4b68009d15cc2ae455cddfd30a7b02058f79a8f0a601bb32e3821561` |
| `agent_personal_vault-0.1.16.tar.gz` | 54,536 bytes | 22 | `94dcaf3ea23f40b7eb71bef6f591962590bc1051a8a046b6f873a6008c2bf229` |

Stop conditions before any later publish lane:

- PyPI `0.1.16` exists before the separately approved package publish;
- any generated artifact includes local vault data, consent state, audit state, `.pypirc`, `.env`, private job profile data, username-specific paths, private project path fragments, or `/Users/` path entries/text;
- the package metadata does not report version `0.1.16`;
- `twine check`, local release-check, CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes release creation, tag creation, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

Post-publish state recorded during the `v0.1.16` sync:

- PyPI latest is `0.1.16`.
- PyPI `0.1.16` is published.
- GitHub release `v0.1.16` is published as a prerelease and points to `6bb9b66937ee558188bab0f7533d6d77142fe29a`.
- Trusted Publishing OIDC publish has completed successfully for `v0.1.16`.
- The `publish-package` run for `v0.1.16` completed successfully and PyPI integrity endpoints expose provenance/attestation data for the wheel and sdist.
- Fresh post-publish install check confirmed installed metadata version `0.1.16`, console script availability, Project-URL metadata, and a PyPI long description containing `agent-personal-vault==0.1.16`.
- Open CodeQL, Dependabot, and secret-scanning alerts were 0 during the post-publish status sync. Open GitHub state before opening this status-sync PR was Issue #245 only and no open PRs.

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.16-py3-none-any.whl` | 39,423 bytes | `ecbab53328a754cf1ea6cbdd2137814af157dd7babf7fc78aabcf98ebf0b7106` |
| `agent_personal_vault-0.1.16.tar.gz` | 54,291 bytes | `f83909c83b71a08817a789bf8533ad198d00aa5a043ce625181202fb5e68344a` |

## v0.1.15 Raw-Free GUI And Consent Boundary Patch Candidate Dry-Run

Status date: 2026-07-07.

Tracking Issue: #237.

This section records the package dry-run for the `v0.1.15` raw-free GUI and consent boundary patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.14` to `0.1.15`;
- move the post-`v0.1.14` docs freshness sync and raw-free GUI/consent boundary hardening into the `0.1.15` changelog entry;
- include Unicode compatibility-character normalization before raw-looking audit and consent text detection;
- include sanitized JSON `500` responses for GUI GET API failures without Python tracebacks, GUI tokens, or local store paths in stderr;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.15`.

Local dry-run results:

- Fresh isolated artifact build source: temporary local source copy with `.git`, generated outputs, and local package metadata excluded.
- Temporary build/twine environment: temporary local virtual environment.
- Build command: `python -m build --outdir <temp-dist> <temp-src>`.
- `twine check <temp-dist>/*`: passed for sdist and wheel.
- Wheel metadata reports version `0.1.15`.
- PyPI `0.1.15` absence check returned HTTP 404 before the candidate preparation work.
- Project-URL metadata:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file entry and text scan found no bundled `vault.json`, `consents.json`, `audit.jsonl`, `.pypirc`, `.env`, private job profile file, username-specific path fragment, private project path fragment, or `/Users/` path in artifact entries/text.

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.15-py3-none-any.whl` | 39,229 bytes | 15 | `87852ac33d866cc22eb6f4063a07fa1a4d1e390b494dbf0b89a9177edcda2c9a` |
| `agent_personal_vault-0.1.15.tar.gz` | 54,198 bytes | 22 | `07cc44dd8aa0940c49839238d9461ead927832c7175d9bf01fe1232e2d313ef4` |

Stop conditions before any later publish lane:

- PyPI `0.1.15` exists before the separately approved package publish;
- any generated artifact includes local vault data, consent state, audit state, `.pypirc`, `.env`, private job profile data, username-specific paths, private project path fragments, or `/Users/` path entries/text;
- the package metadata does not report version `0.1.15`;
- `twine check`, local release-check, CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes release creation, tag creation, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

Post-publish state recorded during the `v0.1.15` sync:

- PyPI latest is `0.1.15`.
- PyPI `0.1.15` is published.
- GitHub release `v0.1.15` is published as a prerelease and points to `436988542825cfddd19a4538e1354d37c7039b69`.
- Trusted Publishing OIDC publish has completed successfully for `v0.1.15`.
- The `publish-package` run for `v0.1.15` completed successfully and PyPI integrity endpoints expose provenance/attestation data for the wheel and sdist.
- Fresh post-publish install check confirmed installed metadata version `0.1.15`, console script availability, Project-URL metadata, and a PyPI long description containing `agent-personal-vault==0.1.15` without `agent-personal-vault==0.1.14`.
- Open CodeQL, Dependabot, and secret-scanning alerts were 0 during the post-publish status sync. Open GitHub state was Issue #239 only and no open PRs.

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.15-py3-none-any.whl` | 39,229 bytes | `d8727c3fd00301cccf93e042506faba7bb3abe13f6669cd1e724b7e947aa3ebd` |
| `agent_personal_vault-0.1.15.tar.gz` | 53,953 bytes | `71f4f4719fc09375a9b5c80931b2d67fc2321124cc00432055313149c9f928af` |

## v0.1.14 GUI Boundary Hardening Patch Candidate Dry-Run

Status date: 2026-07-06.

Tracking Issue: #229.

This section records the package dry-run and later approved publish status for the `v0.1.14` GUI boundary hardening patch. The original dry-run did not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. The later tag, GitHub prerelease publish, and Trusted Publishing OIDC publish were handled through separate approval lanes.

Candidate scope:

- bump package version from `0.1.13` to `0.1.14`;
- move the post-`v0.1.13` Fable 5 GUI boundary follow-up into the `0.1.14` changelog entry;
- include GUI localhost access-log token redaction;
- include sanitized JSON `400` responses for malformed GUI POST bodies;
- clarify that `human_operated` audit metadata records the local approval path and is not proof of physical human presence;
- document Windows permission and consent-locking caveats;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.14`.

Local dry-run results:

- Fresh isolated artifact build source: temporary local source copy with `.git`, generated outputs, and local package metadata excluded.
- Temporary build/twine environment: temporary local virtual environment.
- Build command: `python -m build --outdir <temp-dist> <temp-src>`.
- `twine check <temp-dist>/*`: passed for sdist and wheel.
- Wheel metadata reports version `0.1.14`.
- PyPI `0.1.14` absence check returned HTTP 404 before the candidate preparation work.
- Project-URL metadata:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file entry and text scan found no bundled `vault.json`, `consents.json`, `audit.jsonl`, `.pypirc`, `.env`, private job profile file, username-specific path fragment, private project path fragment, or `/Users/` path in artifact entries/text.

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.14-py3-none-any.whl` | 39,117 bytes | 15 | `b744f5fd77e736967a078b0430f937d331855a586e7850f0ac8d22ebe4fb9359` |
| `agent_personal_vault-0.1.14.tar.gz` | 53,743 bytes | 22 | `ebcd5f7eeb058e05926656745938ebbf7fe0fbb3c138ee694cae3c0a62355986` |

Stop conditions before any later publish lane:

- PyPI `0.1.14` exists before the separately approved package publish;
- any generated artifact includes local vault data, consent state, audit state, `.pypirc`, `.env`, private job profile data, username-specific paths, private project path fragments, or `/Users/` path entries/text;
- the package metadata does not report version `0.1.14`;
- `twine check`, local release-check, CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes release creation, tag creation, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

Historical post-publish state (2026-07-06):

- At that time (2026-07-06), PyPI latest was `0.1.14`.
- PyPI `0.1.14` is published.
- GitHub release `v0.1.14` is published as a prerelease and points to `43ca9aa768c7453fb34846655bb4539086fb7582`.
- Trusted Publishing OIDC publish has completed successfully for `v0.1.14`.
- The `publish-package` run `28749262081` completed successfully and PyPI integrity endpoints expose provenance/attestation data for the wheel and sdist.
- Fresh post-publish install check confirmed installed metadata version `0.1.14`, console script availability, Project-URL metadata, and a PyPI long description containing `agent-personal-vault==0.1.14` without `agent-personal-vault==0.1.13`.
- Open CodeQL, Dependabot, and secret-scanning alerts were 0 during the post-publish status sync. Open GitHub state was Issue #231 only and no open PRs.

Published artifact records:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.14-py3-none-any.whl` | 39,117 bytes | `3f8db34f339b98f830ac8cda6f193d4465a6f4a3d56577c043edba3e0bfd56b8` |
| `agent_personal_vault-0.1.14.tar.gz` | 53,535 bytes | `3b7f659cba32b69ee789ac54aa60dae1c0501ddb8769629876e2b327cab78aa8` |

## v0.1.13 GUI And Consent Audit Boundary Patch Candidate Dry-Run

Status date: 2026-07-05.

Tracking Issue: #223.

This section records the package dry-run for the `v0.1.13` GUI and consent audit-boundary patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.12` to `0.1.13`;
- move the post-`v0.1.12` Fable 5 P1 follow-up into the `0.1.13` changelog entry;
- include GUI profile-view raw-access audit metadata without raw values, full paths, or tokens;
- include consent direct-grant and request-approval source metadata for audit distinction;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.13`.

Local dry-run results:

- Fresh isolated artifact build source: temporary local source copy with `.git`, generated outputs, and local package metadata excluded.
- Temporary build/twine environment: temporary local virtual environment.
- Build command: `python -m build --outdir <temp-dist> <temp-src>`.
- `twine check <temp-dist>/*`: passed for sdist and wheel.
- Wheel metadata reports version `0.1.13`.
- Project-URL metadata:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file entry and text scan found no bundled `vault.json`, `consents.json`, `audit.jsonl`, `.pypirc`, `.env`, private job profile file, username-specific path fragment, private project path fragment, or `/Users/` path in artifact entries/text.

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.13-py3-none-any.whl` | 38,672 bytes | 15 | `296b79ff3f117f0a12b5bbc91dbf46fbaafea1b784cd98a8b90303e72f8cd97e` |
| `agent_personal_vault-0.1.13.tar.gz` | 52,511 bytes | 26 | `b12e8505276e19461523ceb3fa1db745b145c83cef307e11328514dec3c29fba` |

Stop conditions before any later publish lane:

- PyPI `0.1.13` exists before the separately approved package publish;
- any generated artifact includes local vault data, consent state, audit state, `.pypirc`, `.env`, private job profile data, username-specific paths, private project path fragments, or `/Users/` path entries/text;
- the package metadata does not report version `0.1.13`;
- `twine check`, local release-check, CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes release creation, tag creation, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

Historical post-publish state recorded during the `v0.1.13` sync:

- PyPI latest was `0.1.13`.
- PyPI `0.1.13` was published.
- GitHub release `v0.1.13` is published as a prerelease and points to `7bd91600c6be1741c73f6b73abafc4f697347901`.
- Trusted Publishing OIDC publish has completed successfully for `v0.1.13`.
- The `publish-package` run for `v0.1.13` completed successfully and PyPI integrity endpoints expose provenance/attestation data for the wheel and sdist.
- Fresh post-publish install check confirmed installed metadata version `0.1.13`, console script availability, Project-URL metadata, and a PyPI long description containing `agent-personal-vault==0.1.13` without `agent-personal-vault==0.1.12`.
- Open CodeQL, Dependabot, and secret-scanning alerts were 0 during the post-publish status sync. Open GitHub state was Issue #225 only and no open PRs.

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.13-py3-none-any.whl` | 38,672 bytes | `c1fe2da4a447750a601043759bd8aa1da36aa471ce170e58ac9e9a4a7832bb95` |
| `agent_personal_vault-0.1.13.tar.gz` | 52,313 bytes | `1bbb34e0869600747e7421d1e84ee740e12d5051ded62256b05b00a7ca9dd1d5` |

## v0.1.12 Fable P1 Hardening Patch Candidate Dry-Run

Status date: 2026-07-05.

Tracking Issue: #215.

This section records the package dry-run for the `v0.1.12` Fable 5 P1 hardening patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.11` to `0.1.12`;
- move the post-`v0.1.11` Fable 5 P1 hardening follow-up into the `0.1.12` changelog entry;
- include the CLI/MCP negative-path final defense for invalid vault or consent state shapes;
- include encrypted payload decryption compatibility with the stored PBKDF2 iteration count;
- include PyPI publish workflow action SHA pinning and `docs/LOCAL_GIT_PREP.md` historicalization;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.12`.

Local dry-run results:

- Fresh isolated artifact build source: temporary local source copy with `.git`, generated outputs, and local package metadata excluded.
- Temporary build/twine environment: temporary local virtual environment.
- Build command: `python -m build --outdir <temp-dist> <temp-src>`.
- `twine check <temp-dist>/*`: passed for sdist and wheel.
- Wheel metadata reports version `0.1.12`.
- PyPI `0.1.12` absence check returned HTTP 404 before the candidate preparation work.
- Project-URL metadata:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file entry and text scan found no bundled `vault.json`, `consents.json`, `audit.jsonl`, `.pypirc`, `.env`, private job profile file, username-specific path fragment, private project path fragment, or `/Users/` path in artifact entries/text.

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.12-py3-none-any.whl` | 38,369 bytes | 15 | `8fbc616d3c9554c132dce8e54f024d023fb38896d829f1d0bf174d0ba5f7bca3` |
| `agent_personal_vault-0.1.12.tar.gz` | 51,903 bytes | 26 | `66b2ae570946cde4e76a0563189f0275b446ce4954ca94ff33c3caeb7ee36dde` |

Stop conditions before any later publish lane:

- PyPI `0.1.12` exists before the separately approved package publish;
- any generated artifact includes local vault data, consent state, audit state, `.pypirc`, `.env`, private job profile data, username-specific paths, private project path fragments, or `/Users/` path entries/text;
- the package metadata does not report version `0.1.12`;
- `twine check`, local release-check, CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes release creation, tag creation, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

Historical post-publish state recorded during the `v0.1.12` sync:

- PyPI latest was `0.1.12` at the time of this post-publish check.
- PyPI `0.1.12` is published.
- GitHub release `v0.1.12` is published as a prerelease and points to `aeb808a7112815eae687e42ac812417958b03ad7`.
- Trusted Publishing OIDC publish completed successfully for `v0.1.12`.
- The `publish-package` run for `v0.1.12` completed successfully and produced provenance/attestations for the wheel and sdist.

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.12-py3-none-any.whl` | 38,369 bytes | `2b878e222d7139374807995f186dc92fddd7c9bb0af86d1369325220643da621` |
| `agent_personal_vault-0.1.12.tar.gz` | 51,646 bytes | `37ae679aeb0e760ec94139d3f278209249c635419586f3b01eda308210ef6f81` |

## v0.1.11 Raw-Like Task/Purpose Redaction Patch Candidate Dry-Run

Status date: 2026-07-04.

Tracking Issue: #203.

This section records the package dry-run and later approved publish status for the `v0.1.11` raw-like task and purpose redaction patch. The original dry-run did not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. The later tag, GitHub prerelease publish, and Trusted Publishing OIDC publish were handled through separate approval lanes.

Candidate scope:

- bump package version from `0.1.10` to `0.1.11`;
- move the post-`v0.1.10` Oracle Pro review follow-up into the `0.1.11` changelog entry;
- broaden raw-looking task and purpose redaction for common local/Japanese PII-like shapes, including Japanese name pairs, Japanese address markers, DOB-like dates, ungrouped phone numbers, local path prefixes, postal codes, and long numeric IDs;
- extend MCP consent and audit regression coverage so raw-looking purpose text stays out of agent-facing outputs and audit events;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.11`.

Local dry-run results:

- Fresh isolated artifact build source: temporary local source copy with `.git`, generated outputs, and local package metadata excluded.
- Temporary build/twine environment: temporary local virtual environment.
- Build command: `python -m build --outdir <temp-dist> <temp-src>`.
- `twine check <temp-dist>/*`: passed for sdist and wheel.
- Wheel metadata reports version `0.1.11`.
- PyPI `0.1.11` absence check returned HTTP 404 before the candidate preparation work.
- Project-URL metadata:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file entry and text scan found no bundled `vault.json`, `consents.json`, `audit.jsonl`, `.pypirc`, `.env`, private job profile file, username-specific path fragment, private project path fragment, or `/Users/` path in artifact entries/text.
- PII scan found no obvious private data patterns.

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.11-py3-none-any.whl` | 38,210 bytes | 15 | `db5a3d131e34e80456c5d7d4b0cdec8638d5943d814940d1f3e941480a9b38f1` |
| `agent_personal_vault-0.1.11.tar.gz` | 51,365 bytes | 26 | `9cbe09154e3f39e936561a0cf521278f09ba5c498c5d3bdfb2de27c56db60d50` |

Stop conditions before any later publish lane:

- PyPI `0.1.11` exists before the separately approved package publish;
- any generated artifact includes local vault data, consent state, audit state, `.pypirc`, `.env`, private job profile data, username-specific paths, private project path fragments, or `/Users/` path entries/text;
- the package metadata does not report version `0.1.11`;
- `twine check`, local release-check, CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes release creation, tag creation, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

Historical post-publish state recorded during the `v0.1.11` sync:

- PyPI latest is `0.1.11`.
- PyPI `0.1.11` is published.
- GitHub release `v0.1.11` is published as a prerelease and points to `3b9207b5b4cb7446342ea3a2b12e1a3249be353b`.
- Trusted Publishing OIDC publish has completed successfully for `v0.1.11`.
- The `publish-package` run for `v0.1.11` completed successfully and produced attestation files for the wheel and sdist.

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.11-py3-none-any.whl` | 38,210 bytes | `1e2748d1c385f726cb5924246f355ebe63ec1b1fbee790959c460f298afad0d2` |
| `agent_personal_vault-0.1.11.tar.gz` | 51,130 bytes | `6dfa15741816166bcee0b3dc1df874030bd3d132bbf7c9a0f91bdb97f0692e7c` |

## v0.1.10 Synced Store Path Warning Patch Candidate Dry-Run

Status date: 2026-07-04.

This section records the package dry-run for the `v0.1.10` synced or cloud-backed store path warning patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. Those actions remain separate approval lanes.

Candidate scope:

- bump package version from `0.1.9` to `0.1.10`;
- move the post-`v0.1.9` synced-store warning change into the `0.1.10` changelog entry;
- keep current public-alpha safety boundaries unchanged;
- include CLI `init`, CLI `check`, CLI `set`, and GUI warnings when the vault store path appears to be under a known synced or cloud-backed folder;
- keep warning text advisory and avoid echoing the full local store path in CLI/GUI warning output;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.10`.

Local dry-run results:

- Isolated build environment: temporary local virtual environment.
- Build command: `python -m build --outdir <temp-dist> .`.
- `twine check <temp-dist>/*`: passed for sdist and wheel.
- Wheel metadata reports version `0.1.10`.
- PyPI `0.1.10` absence check returned HTTP 404.
- Project-URL metadata:
  - `Homepage, https://github.com/Driedsandwich/agent-personal-vault`
  - `Source, https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues, https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation, https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file entry scan found no bundled `vault.json`, `consents.json`, `audit.jsonl`, `.pypirc`, `.env`, private job profile file, username-specific path fragment, or `/Users/` path in artifact entries.

Artifact records:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.10-py3-none-any.whl` | 37,110 bytes | 15 | `8fc46acbeadedc796e186d8d43914f87bad9862baed46793caaaa04e5bbec263` |
| `agent_personal_vault-0.1.10.tar.gz` | 50,102 bytes | 26 | `db0e199e3fc1568574d8de7e47b07dbe57e29755982504161d6af2e765bd1a6d` |

Stop conditions before any later publish lane:

- PyPI `0.1.10` exists before the separately approved package publish;
- any generated artifact includes local vault data, consent state, audit state, `.pypirc`, `.env`, private job profile data, username-specific paths, or `/Users/` path entries;
- the package metadata does not report version `0.1.10`;
- `twine check`, local release-check, CI, CodeQL, Dependabot, or secret scanning fails;
- the requested action also includes release creation, tag creation, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation without separate explicit approval.

## v0.1.9 Consent And Local Trust Boundary Patch Candidate Dry-Run

Status date: 2026-07-04.

This section records the package dry-run and later approved publish status for the `v0.1.9` consent and local-trust boundary patch. The original dry-run did not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. The later tag, GitHub prerelease publish, and Trusted Publishing OIDC publish were handled through separate approval lanes.

Candidate scope:

- bump package version from `0.1.8` to `0.1.9`;
- move post-`v0.1.8` safety changes into the `0.1.9` changelog entry;
- include invalid consent expiry hardening that returns sanitized consent errors without raw values, private store paths, full consent tokens, or Python tracebacks;
- include MCP consent-token boundary coverage so token-looking MCP inputs are not treated as authentication or authorization and are not echoed;
- clarify the MCP local process/client trust boundary and the absence of built-in MCP authentication;
- document plaintext JSON backup, sync, snapshot, manual-copy, and terminal-history residual risks;
- clarify that audit logs are raw-free metadata but not immutable, signed, append-only, or tamper-evident forensic logs;
- include cross-process one-time consent consume regression coverage;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.9`.

Local dry-run checks:

- Fresh isolated artifact build source: temporary worktree copy with generated outputs, `.git`, and local metadata excluded.
- `twine check dist/*`: passed.
- Project URL metadata is present in the wheel artifact:
  - `Homepage`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Source`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues`: `https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation`: `https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file scan: passed for both artifacts.
- Wheel metadata reports version `0.1.9`.
- PyPI `0.1.9` absence check returned HTTP 404.

Historical post-publish state recorded during the `v0.1.9` sync:

- PyPI latest is `0.1.9`.
- PyPI `0.1.9` is published.
- GitHub release `v0.1.9` is published as a prerelease and points to `88f16fb5b7afb367655208e842e305f858d991fe`.
- Trusted Publishing OIDC publish has completed successfully for `v0.1.9`.
- The `publish-package` Actions run generated DSSE/in-toto attestations for the wheel and sdist.
- GitHub Actions run: `28694525143`.

Artifact evidence:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.9-py3-none-any.whl` | 36,080 bytes | 15 | `2c0c899056cd691fdd17874ea59fdf9881949fa3f5346d250246a00a99f17d04` |
| `agent_personal_vault-0.1.9.tar.gz` | 48,465 bytes | 26 | `b2e6cfb1dcebc2b12b914f92bf1b40570282cc868a4545c9bde952a2258d1971` |

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| file | size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.9-py3-none-any.whl` | 36,080 bytes | `f1600d961bebd06b2892c9c5b7cb345ce4697d73b37a569872fe31166a9ed144` |
| `agent_personal_vault-0.1.9.tar.gz` | 48,214 bytes | `fa1d9b4c6394b52ec395d272313c91fa61e238974051493acb052ff2675418ec` |

## v0.1.8 Boundary Hardening Patch Candidate Dry-Run

Status date: 2026-07-04.

This section records the package dry-run and later approved publish status for the `v0.1.8` boundary-hardening patch. The original dry-run did not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation. The later tag, GitHub prerelease publish, and Trusted Publishing OIDC publish were handled through separate approval lanes.

Candidate scope:

- bump package version from `0.1.7` to `0.1.8`;
- move post-`v0.1.7` safety changes into the `0.1.8` changelog entry;
- include raw-looking task redaction for CLI `context --task` and MCP `apv.context` planning hints;
- include CLI negative-path hardening so expected local errors do not emit Python tracebacks, raw values, or local store paths;
- include private-mode temporary file creation before atomic vault and consent state replacement;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.8`.

Historical post-publish state recorded during the `v0.1.8` sync:

- PyPI latest is `0.1.8`.
- PyPI `0.1.8` is published.
- GitHub release `v0.1.8` is published as a prerelease and points to `bb0756ab7afdebe6f09aa827963022ea2872ad45`.
- Trusted Publishing OIDC publish has completed successfully for `v0.1.8`.
- The `publish-package` Actions run generated DSSE/in-toto attestations for the wheel and sdist.

Local dry-run checks:

- Fresh isolated artifact build source: temporary worktree copy with generated outputs, `.git`, and local metadata excluded.
- `twine check dist/*`: passed.
- Project URL metadata is present in the wheel artifact:
  - `Homepage`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Source`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues`: `https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation`: `https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file scan: passed for both artifacts.
- Wheel metadata reports version `0.1.8`.

Artifact evidence:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.8-py3-none-any.whl` | 35,689 bytes | 15 | `4983ad573351fc3ef76c033f76f00105d0009102b565b48c75290225cd52603f` |
| `agent_personal_vault-0.1.8.tar.gz` | 46,997 bytes | 26 | `cc450bbccb96d95959ab553ecaf9a746d6f5e0b1bc6f5991d409150e70108051` |

Uploaded PyPI artifacts from the approved Trusted Publishing OIDC run:

| file | size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.8-py3-none-any.whl` | 35,689 bytes | `c1f6946f5db5a48e0ba589cc69a7017827b40fa40880f7a581e962049f0e2338` |
| `agent_personal_vault-0.1.8.tar.gz` | 46,770 bytes | `6ccba7aa2784c84257b894cf6312b6068df4465b51e0a9f6a043de04d7bc0e19` |

## v0.1.7 Purpose Redaction Patch Candidate Dry-Run

Status date: 2026-07-04.

This section records the package dry-run for the `v0.1.7` purpose-redaction patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, PyPI token change/deletion, Claude Desktop app UI operation, or API-billed validation.

Candidate scope:

- bump package version from `0.1.6` to `0.1.7`;
- move post-`v0.1.6` safety and release-hygiene changes into the `0.1.7` changelog entry;
- include raw-looking `purpose` redaction for agent-facing consent and audit outputs;
- include MCP/audit raw-free regression coverage for raw-looking `purpose` text;
- include post-`v0.1.6` release/package status documentation synchronization;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.7`.

External state during this dry-run:

- PyPI latest is `0.1.7`.
- PyPI `0.1.7` is published.
- GitHub release `v0.1.7` is published as a prerelease.
- Trusted Publishing OIDC publish has completed successfully for `v0.1.7`.

Local dry-run checks:

- Fresh isolated artifact build source: temporary worktree copy with generated outputs, `.git`, and local metadata excluded.
- `twine check dist/*`: passed.
- Project URL metadata is present in the wheel artifact:
  - `Homepage`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Source`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues`: `https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation`: `https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file scan: passed for both artifacts.
- Wheel metadata reports version `0.1.7`.

Artifact evidence:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.7-py3-none-any.whl` | 35,331 bytes | 15 | `926b19c4efefeb579237b674b550245eb15e6b51c5e5b6d4f8813e93d07c5896` |
| `agent_personal_vault-0.1.7.tar.gz` | 45,963 bytes | 26 | `4b0b0002ad2ddfb8ea77253f07fae14421fbe68c0246f7df8ffcae9062e7332b` |

Uploaded artifact evidence:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.7-py3-none-any.whl` | 35,331 bytes | `faf18a44091f85f28dffab341632fca25b99d80ede4e8eab6a7f8cba54a6dca3` |
| `agent_personal_vault-0.1.7.tar.gz` | 45,757 bytes | `68c025806242bb04d50b538c3fe174fe62f220fe687ddcf31024b9420e04cb6a` |

## v0.1.6 Safety Patch Candidate Dry-Run

Status date: 2026-07-04.

This section records the package dry-run for the `v0.1.6` safety patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing publish run, Claude Desktop app UI operation, PyPI token change/deletion, or API-billed validation.

Candidate scope:

- bump package version from `0.1.5` to `0.1.6`;
- move post-`v0.1.5` safety and release-hygiene changes into the `0.1.6` changelog entry;
- include CLI `set` non-encrypted/local real-data warning and GUI manual-save alpha/non-encrypted/dummy-data warning;
- include README storage location, one-key `unset`, and disposable test-vault deletion lifecycle clarification;
- include prerelease graduation criteria tightening and Trusted Publishing/manual fallback status synchronization;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.6`.

External state during this dry-run:

- PyPI latest remains `0.1.5`.
- PyPI `0.1.6` is absent.
- GitHub release `v0.1.5` remains the latest GitHub prerelease.
- No `v0.1.6` tag, GitHub release, package publish, or Trusted Publishing publish has been run.

Local dry-run checks:

- Fresh isolated artifact build path: `/tmp/apv-v016-dry-run`.
- Temporary build/twine environment: `/tmp/apv-v016-build-venv`.
- `twine check dist/*`: passed.
- Project URL metadata is present in both artifacts:
  - `Homepage`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Source`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues`: `https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation`: `https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file scan: passed for both artifacts.
- Wheel metadata contains `agent-personal-vault==0.1.6`, contains the storage/deletion lifecycle text, and does not contain the old `agent-personal-vault==0.1.5` install example.

Artifact evidence:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.6-py3-none-any.whl` | 35,045 bytes | 15 | `7956c06d0570fb5eb17d1be2d9355f3af6d98eb55843a084ca3d66fcbf12143f` |
| `agent_personal_vault-0.1.6.tar.gz` | 45,569 bytes | 26 | `2e61571362c42b23c759883f282f227a9f751cf0181ba226b9a5a2028d57ac1a` |

## v0.1.5 Infrastructure Validation Patch Dry-Run

Status date: 2026-07-04.

This section records the package dry-run for the `v0.1.5` infrastructure-validation patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing first publish run, Claude Desktop app UI operation, or API-billed validation.

Candidate scope:

- bump package version from `0.1.4` to `0.1.5`;
- move the post-`v0.1.4` release/package status refresh from `Unreleased` into the `0.1.5` changelog entry;
- include the first Trusted Publishing OIDC publish preflight planning updates;
- refresh README install examples so the package long description points to `agent-personal-vault==0.1.5`.

External state during the original dry-run:

- PyPI latest remains `0.1.4`.
- PyPI `0.1.5` is absent.
- GitHub release `v0.1.4` remains the latest GitHub prerelease.
- No Trusted Publishing OIDC publish has been run yet.

Post-publish status after the separately approved release lanes:

- GitHub release `v0.1.5` is published as a prerelease.
- PyPI latest is `0.1.5`.
- Trusted Publishing OIDC publish succeeded through the `publish-package` workflow.
- Manual token publishing is now an emergency fallback only.

Local dry-run checks:

- Fresh isolated artifact build path: `/tmp/apv-v015-dry-run`.
- `twine check dist/*`: passed.
- Project URL metadata is present in both artifacts:
  - `Homepage`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Source`: `https://github.com/Driedsandwich/agent-personal-vault`
  - `Issues`: `https://github.com/Driedsandwich/agent-personal-vault/issues`
  - `Documentation`: `https://github.com/Driedsandwich/agent-personal-vault#readme`
- Strict forbidden-file scan: passed for both artifacts.
- README install examples contain `agent-personal-vault==0.1.5` and no `agent-personal-vault==0.1.4` examples.

Artifact evidence:

| Artifact | Size | Entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.5-py3-none-any.whl` | 34,723 bytes | 15 | `59ada157b83e7c93d34687760bc76672c8a76855ae79c48b8dbb91a3cf789bc9` |
| `agent_personal_vault-0.1.5.tar.gz` | 44,831 bytes | 22 | `035346aae2064a17ff1528e1ab57ee032d4adf07ff029df5ba60ec02a4ee16d4` |

Uploaded artifact evidence:

| Artifact | Size | SHA-256 |
| --- | ---: | --- |
| `agent_personal_vault-0.1.5-py3-none-any.whl` | 34,723 bytes | `b8b7709a6ca17ca5413a6e7228e963b5b3a16e8d2b8fbd95fc134eb8c06a6633` |
| `agent_personal_vault-0.1.5.tar.gz` | 44,611 bytes | `990259a0d259355e4b88236170a7a843483e10151ecbea2199376b0d3a96884c` |

Completed approval gates:

1. The `v0.1.5` preparation PR was merged after release-check and CI passed.
2. Tag `v0.1.5` was created for the approved commit.
3. GitHub prerelease `v0.1.5` was published.
4. The first OIDC workflow dispatch for tag `v0.1.5` completed successfully.

Remaining approval gate:

1. Separately approve any public announcement.

## Scope

Use this plan before any distribution approval request to confirm that the release path is reproducible, reversible enough for an alpha project, and still raw-free by default.

The dry-run should use dummy data only.

After this dry-run evidence is current, use `docs/RC_APPROVAL_PLAN.md` to separate GitHub release, tag creation, package publish, and announcement into independent approval lanes.

## Versioning

- Treat `pyproject.toml` `project.version` as the package version source of truth.
- Do not bump the version without a dedicated Issue, PR, CI result, and explicit approval.
- Before a release approval request, confirm the intended version, target commit SHA, and whether the release is an alpha, patch, or compatibility-breaking change.
- Do not create tags during dry-run planning.

## Changelog

- Build the changelog from merged PRs and linked Issues.
- Separate user-visible changes, security changes, docs-only changes, and known limitations.
- Do not include raw personal data, local paths, private screenshots, private config snippets, or private support details.
- Keep alpha limitations explicit: local-first, raw-free default, consent-gated raw retrieval, and no external submission automation.
- Before RC preparation, prepare a `CHANGELOG.md` draft or release-note draft that covers all merged public-alpha changes since the last release-readiness decision.

## Release Artifact Check

- Confirm the target commit is on `main` and CI is green before proposing a release.
- Inspect the files that would be included in a source distribution or wheel.
- Apply the same versioned fail-closed policy with `scripts/pii_scan.py` for source and `scripts/scan_release_artifacts.py` for the complete wheel/sdist inventory. Confirm no entry is missing, nonregular, undecodable, or contains a forbidden name, secret pattern, local developer config, image, database, backup, or private path.
- Keep build outputs out of the repository unless a later PR explicitly adds an ignored local artifact path or CI artifact workflow.
- Record source distribution and wheel filenames plus SHA-256 hashes in the future RC proposal. Hash recording is evidence for the proposal only; it does not authorize upload.
- Treat recorded hashes as evidence for the exact generated files from that dry-run, not as a cross-environment reproducible-build guarantee. Before any separately approved release or package publish action, rebuild from the target commit in a pinned local environment, record fresh filenames, sizes, entry counts, and SHA-256 hashes, and use those fresh hashes for the approval request.

## Package Build Check

Dry-run package build must use a detached isolated worktree fixed to the full reviewed commit before any publish approval request. The maintainer's mutable working tree is not an approval input.

Expected future check:

```sh
approved_sha=<full-reviewed-commit>
dry_run_root="$(mktemp -d)"
git worktree add --detach "$dry_run_root/source" "$approved_sha"
cd "$dry_run_root/source"
test "$(git rev-parse HEAD)" = "$approved_sha"
python3 -m venv "$dry_run_root/venv"
. "$dry_run_root/venv/bin/activate"
python3 -m pip install --require-hashes --only-binary=:all: -r .github/release-requirements.txt
python3 scripts/check_release.py
python3 -m build --no-isolation --outdir "$dry_run_root/dist"
(cd "$dry_run_root" && "$dry_run_root/venv/bin/python" "$dry_run_root/source/scripts/scan_release_artifacts.py")
test -z "$(git status --porcelain --untracked-files=no)"
```

`scripts/check_release.py` must not delete or rewrite pre-existing build output. Do not upload the dry-run package. If an additional build dependency or packaging workflow change is needed, handle it in a separate PR.

## RC Entry Snapshot

Before asking to move from public alpha into release-candidate preparation, record this snapshot in `docs/RELEASE_READINESS.md` or a linked Issue:

- target `main` commit SHA
- latest successful GitHub Actions `test` run
- latest successful CodeQL run
- open CodeQL alert count
- Dependabot/vulnerability/secret-scanning status
- local `python3 scripts/check_release.py` result
- whether release/tag absence was confirmed
- whether open Issues/PRs or external feedback contain repeated consent, raw retrieval, MCP setup, or safety-boundary confusion
- which MCP hosts are validated and which remain explicitly unvalidated

## Rollback

Because release and package publish actions can be externally cached, rollback must not rely on deletion as the only control.

Prepare these actions before approval:

- stop or withdraw announcement drafts
- publish a corrective patch release if needed
- yank or mark a package release as unsafe only if the package index supports it
- open a security advisory or Issue when the problem affects user safety
- revert docs or code through PR if the repository state is wrong
- keep a short post-incident note that avoids raw personal data and private paths

## Dependency And Provenance

- Confirm the package metadata in `pyproject.toml`: name, version, Python requirement, license, entry points, and optional `encrypted` dependency.
- Confirm no unexpected runtime dependency was added.
- Record the target commit SHA, CI run URL, and artifact hash before a future release.
- Prefer artifacts built from a clean checkout of the target commit.
- Do not claim supply-chain provenance stronger than what was actually verified.

## v0.1.1 Candidate Planning

This section tracks small follow-up candidates after the `v0.1.0` GitHub prerelease and PyPI publish. It is planning only. It does not authorize a version bump, tag, release, package publish, repository setting change, branch deletion, or announcement.

### Project URL Metadata

Candidate: add `[project.urls]` to `pyproject.toml` in a dedicated v0.1.1 PR so PyPI can show canonical project links.

Recommended initial keys:

- `Homepage`: GitHub repository URL.
- `Source`: GitHub repository URL.
- `Issues`: GitHub Issues URL.
- `Documentation`: README or docs entry point URL.

Acceptance checks before implementation:

- Confirm the URLs are public and stable.
- Confirm `python3 -m build`, `twine check`, and `python3 scripts/check_release.py` still pass.
- Confirm the package metadata shown by PyPI matches the intended links after a separately approved future package publish.

### PyPI Trusted Publishing

Candidate: evaluate PyPI Trusted Publishing for a future publish lane so uploads can use a GitHub Actions OIDC workflow instead of a long-lived local API token.

Trusted Publishing should be handled as a separate repository-setting and workflow-change lane because it requires PyPI-side publisher configuration and a GitHub Actions publish workflow. It is not required for emergency token-based maintenance, but it is preferable before repeated package publishes.

Detailed plan: `docs/PYPI_TRUSTED_PUBLISHING_PLAN.md`.

Do not enable it without separate explicit approval for:

- the first publish attempt through that workflow.

The GitHub `pypi` environment already exists. Changing its reviewers, admin bypass behavior, self-review setting, branch policy, or secrets remains a separate repository-settings approval.
The PyPI Trusted Publisher already exists according to the PyPI management UI. Changing or deleting it remains a separate PyPI account approval.

Before the first OIDC publish dry-run, confirm:

- workflow identity exactly matches the PyPI publisher settings;
- `id-token: write` is granted only to the publishing job;
- the publish job uses the protected `pypi` environment;
- the workflow dispatch input tag resolves to `refs/tags/<tag>`, not a branch;
- artifacts are built from the approved tag and downloaded into the publish job;
- manual token fallback remains available only for separately approved emergency maintenance and is not the normal publish path after the `v0.1.5` OIDC validation.

## v0.1.2 Candidate Planning

This section tracks the minimal follow-up candidate after the `v0.1.1` GitHub prerelease and PyPI publish. It is planning only. It does not authorize a version bump, tag, release, package publish, repository setting change, branch deletion, announcement, Claude Desktop app UI operation, or API-billed validation.

### PyPI Long Description Refresh

Issue #102 records that the PyPI project page for `0.1.1` still shows the old `agent-personal-vault==0.1.0` install examples in the long description. The GitHub README on `main` is already corrected to `0.1.1`, but PyPI renders the long description captured inside the uploaded package metadata.

Recommended v0.1.2 scope:

- Keep v0.1.2 as a documentation/package-metadata patch only.
- Include the corrected README long description so PyPI shows `agent-personal-vault==0.1.1` or the then-current version in install examples.
- Avoid runtime behavior changes unless a separate blocker is found before the v0.1.2 approval packet.

Expected release shape if separately approved:

- dedicated version bump from `0.1.1` to `0.1.2`;
- updated CHANGELOG entry describing the PyPI description refresh;
- fresh isolated sdist/wheel build from the target commit;
- `twine check`, SHA-256 recording, Project-URL metadata check, and strict forbidden-file scan;
- separate approvals for tag creation, GitHub prerelease, PyPI package publish, and any announcement.

Trusted Publishing should not be bundled into this minimal v0.1.2 fix by default. It remains a separate repository/PyPI settings lane because it changes the publish mechanism and requires PyPI publisher configuration, GitHub workflow review, and environment protection decisions. It can be prepared in parallel as documentation or a dry-run plan, but activation should require separate explicit approval.

Stop before any v0.1.2 release/tag/package publish request if:

- PyPI already contains the intended version;
- README, CHANGELOG, package version, release notes, and artifact metadata do not agree;
- artifacts include forbidden local/private files;
- Security alerts, CI, open Issues/PRs, or support signals identify a release-blocking issue;
- the requested action would also activate Trusted Publishing, change repository settings, delete branches, announce publicly, operate Claude Desktop app UI, or use API-billed validation without separate explicit approval.

### Branch Cleanup Candidate Verification

Candidate: prune merged `codex/*` branches after verifying that each branch is already merged to `main` or has a tree matching `main`.

Detailed verification: `docs/BRANCH_CLEANUP_CANDIDATES.md`.

Current branch cleanup must stay read-only unless branch deletion is separately approved. A safe verification pass may record:

- local and remote `codex/*` branch counts;
- `git branch --merged main --list "codex/*"` output;
- `git branch -r --merged origin/main --list "origin/codex/*"` output;
- any branch whose tree differs from `main`, with the relevant PR or risk note.

Snapshot from Issue #83 planning:

- Local `codex/*` branches before pushing this planning branch: 31, including the active planning branch.
- Remote `origin/codex/*` branches before pushing this planning branch: 29.
- Simple tree matching against current `main` is not enough for old squash-merged PR branches, because current `main` can include later commits that were not in the old branch tip.
- GitHub PR history is the better first verification source for squash-merged branches: the visible `origin/codex/*` branches checked in this pass had corresponding merged PRs where a PR association was available.
- Local-only `codex/sync-alpha-readiness-docs` appeared in `git branch --merged main --list "codex/*"` and is a potential local cleanup candidate, but still requires separate branch-deletion approval.

Deletion commands remain prohibited in this planning lane. If deletion is later approved, local and remote deletions should be listed explicitly before execution and verified afterward. Use `gh pr merge` without `--delete-branch` unless branch deletion is separately approved.

## Security Alerts

Before requesting release or package publish approval:

- Confirm Dependabot alerts, vulnerability alerts, secret scanning, push protection, and CodeQL state.
- Open security alerts must be either fixed, closed as false positive, or explicitly documented as accepted risk.
- Re-run local release checks after any security-related change.
- Stop if raw personal data, secrets, local private paths, consent bypass, or audit raw leakage is found.

## Support Load

Public alpha support should stay lightweight.

- Keep Issues focused on bugs, docs gaps, and narrow feature requests.
- Ask users not to post real personal data in Issues or PRs.
- Avoid promising response times, production support, or data-recovery guarantees.
- Prefer docs fixes for repeated onboarding questions.
- Treat repeated confusion about consent, raw retrieval, or MCP setup as a release-blocking signal.
- Treat two or more independent reports about the same consent, raw retrieval, MCP setup, or safety-boundary confusion as a stop condition for RC preparation until the confusion is fixed or explicitly accepted as an alpha limitation.

## Forbidden During Dry-Run

The following remain separate explicit approvals:

- GitHub release creation
- tag creation
- package publish
- SNS, blog, newsletter, or community announcement
- repository setting changes
- branch deletion
- Claude Desktop app UI operation
- API-billed review or validation route
- use of real personal data or secrets
- external submission, upload, form send, or account action

## Minimum Exit Criteria

The dry-run plan is complete only when:

- this document is current
- `docs/RELEASE_READINESS.md` references this plan
- local `python3 scripts/check_release.py` passes
- CI passes on the PR that changes the plan
- the PR is merged through the repository's Issue/PR workflow

Meeting these criteria still does not authorize release creation or package publish.

## v0.1.4 Patch Candidate Dry-Run

This section records the package dry-run for the `v0.1.4` patch candidate. It does not create a tag, GitHub release, package publish, announcement, repository setting change, branch deletion, Trusted Publishing activation, Claude Desktop app UI operation, or API-billed validation.

Post-publish status:

- `v0.1.4` has since been tagged, published as a GitHub prerelease, and uploaded to PyPI through the separately approved release/package lanes.
- The uploaded PyPI files were regenerated from tag `v0.1.4` at `ce0abbef2c899e9d0d227080da4b969f9cfde560`; their hashes are listed below.
- `v0.1.4` itself used the manual token fallback lane. Trusted Publishing setup was handled later and was validated by the separately approved `v0.1.5` OIDC publish.

Candidate scope:

- publish the post-`v0.1.3` boundary cleanup and consent/local-file hardening already merged to `main`;
- keep the release as a patch release;
- keep Trusted Publishing activation outside this patch by default.

Dry-run command shape:

```sh
python -m build --outdir /tmp/apv-v014-rc-dist /tmp/apv-v014-rc-src
twine check /tmp/apv-v014-rc-dist/*
```

Dry-run result:

- `twine check`: passed for sdist and wheel.
- Project-URL metadata present: Homepage, Source, Issues, Documentation.
- Package metadata includes the README install example for `agent-personal-vault==0.1.4` and does not include the old pinned `agent-personal-vault==0.1.3` example.
- Strict forbidden-file scan found no `vault.json`, `consents.json`, `audit.jsonl`, `.pypirc`, `.env`, private job profile path, username-specific path fragment, or `/Users/` path in artifact entries.

Artifacts:

| file | size | entries | SHA-256 |
| --- | ---: | ---: | --- |
| `agent_personal_vault-0.1.4-py3-none-any.whl` | 34,722 bytes | 15 | `08470b40a84f6efcde1661584bf1e647b0001bdecacc6a73925b2a069f8df16e` |
| `agent_personal_vault-0.1.4.tar.gz` | 44,619 bytes | 26 | `d62d2a4c2e8699d1a80fce7c21385bd8d7a057a33a6dfa3103c0d2c81f4c4572` |

Before any future separately approved package publish, regenerate artifacts from the approved tag or target commit and compare the filename, version, metadata, forbidden-file scan, and SHA-256 values. Do not upload dry-run artifacts unless that exact upload is separately approved.

Trusted Publishing note:

- `v0.1.4` was published through the manual token fallback lane.
- `v0.1.5` was published through the Trusted Publishing OIDC lane.
- A future OIDC publish must not reuse old artifact hashes as authorization.
- Future Trusted Publishing runs need fresh artifacts, the existing GitHub `pypi` environment to be reviewed as still correct, matching PyPI publisher settings, and a separate publish approval.
