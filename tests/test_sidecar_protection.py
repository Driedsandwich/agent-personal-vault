from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from agent_personal_vault.audit import audit_path, write_audit_event
from agent_personal_vault.consent import consent_path, issue_consent, prune_consent_records
from agent_personal_vault.crypto_store import cryptography_available
from agent_personal_vault.sidecar_store import sidecar_is_encrypted
from agent_personal_vault.vault import blank_store, write_store


@unittest.skipUnless(cryptography_available(), "cryptography is optional")
class SidecarProtectionTests(unittest.TestCase):
    def test_plain_sibling_cannot_rewrite_encrypted_metadata_as_plaintext(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            protected = Path(tmp) / "vault.json"
            plain = Path(tmp) / "other.json"
            phrase = "Synthetic Lantern River Quartz 42!"
            write_store(blank_store(), protected, encrypted=True, passphrase=phrase)
            write_store(blank_store(), plain)
            with mock.patch.dict(os.environ, {"AGENT_PERSONAL_VAULT_PASSPHRASE": phrase}):
                issue_consent(vault_path=protected, action="get", key="EMAIL", purpose="test_dummy")
                for path, kind, update in (
                    (consent_path(protected), "consent", lambda: prune_consent_records(plain)),
                    (audit_path(protected), "audit", lambda: write_audit_event(vault_path=plain, actor="cli", action="set")),
                ):
                    with self.subTest(sidecar=path.name):
                        before = path.read_bytes()
                        self.assertTrue(sidecar_is_encrypted(path, kind=kind))
                        try:
                            update()
                        except ValueError:
                            pass
                        else:
                            self.assertTrue(sidecar_is_encrypted(path, kind=kind), "sidecar became plaintext")
                            self.fail("expected a storage protection conflict")
                        self.assertEqual(path.read_bytes(), before)
