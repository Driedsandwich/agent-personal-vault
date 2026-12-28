from __future__ import annotations

import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from agent_personal_vault.audit import audit_path, read_audit_events
from agent_personal_vault.cli import main
from agent_personal_vault.crypto_store import cryptography_available
from agent_personal_vault.sidecar_store import sidecar_is_encrypted, vault_uses_encryption
from agent_personal_vault.vault import blank_store, read_store, write_store


@unittest.skipUnless(cryptography_available(), "cryptography is optional")
class EncryptRecoveryTests(unittest.TestCase):
    def test_encrypt_recovers_a_plain_vault_with_an_encrypted_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "vault.json"
            phrase = "Synthetic Lantern River Quartz 42!"
            store = blank_store()
            store["fields"]["NOTES"] = "synthetic note"
            write_store(store, path)
            prefix = ["--store", str(path), "encryption"]
            encrypt = [*prefix, "encrypt", "--purpose", "encryption_migration"]
            decrypt = [*prefix, "decrypt", "--purpose", "encryption_migration",
                       "--i-understand-plaintext-persistence"]
            with mock.patch.dict(os.environ, {"AGENT_PERSONAL_VAULT_PASSPHRASE": phrase}):
                with redirect_stdout(io.StringIO()):
                    main(encrypt)
                    with mock.patch(
                        "agent_personal_vault.cli.commit_audit_sidecar_migration",
                        side_effect=OSError("simulated write failure"),
                    ), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                        main(decrypt)
                self.assertFalse(vault_uses_encryption(path))
                self.assertTrue(sidecar_is_encrypted(audit_path(path), kind="audit"))
                original = read_audit_events(path)
                def write_with_protected_audit(*args, **kwargs):
                    self.assertTrue(sidecar_is_encrypted(audit_path(path), kind="audit"))
                    return write_store(*args, **kwargs)

                with redirect_stdout(io.StringIO()) as output, mock.patch(
                    "agent_personal_vault.cli.write_store", side_effect=write_with_protected_audit,
                ):
                    main(encrypt)
                self.assertEqual(output.getvalue(), "encrypted: true\n")
                self.assertTrue(vault_uses_encryption(path))
                self.assertTrue(sidecar_is_encrypted(audit_path(path), kind="audit"))
                self.assertEqual(read_store(path=path)["fields"]["NOTES"], "synthetic note")
                events = read_audit_events(path)
                self.assertEqual(events[:len(original)], original)
                self.assertEqual(
                    [event["operation_state"] for event in events[len(original):]],
                    ["prepared", "committed", "delivered"],
                )
