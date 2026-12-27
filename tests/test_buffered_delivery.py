from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from agent_personal_vault.audit import read_audit_events
from agent_personal_vault.consent import issue_consent, list_consents
from agent_personal_vault.vault import blank_store, read_store, write_store


class BufferedDeliveryTests(unittest.TestCase):
    def run_with_closed_reader(self, path: Path, *args: str) -> None:
        reader, writer = os.pipe()
        os.close(reader)
        env = os.environ.copy()
        env.pop("PYTHONUNBUFFERED", None)
        with os.fdopen(writer, "wb") as pipe:
            result = subprocess.run(
                [sys.executable, "-m", "agent_personal_vault.cli", "--store", str(path), *args],
                input=b"synthetic note", stdout=pipe, stderr=subprocess.PIPE, env=env, timeout=60,
            )
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(b"synthetic note", result.stderr)

    def test_closed_pipe_does_not_confirm_raw_delivery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "vault.json"
            store = blank_store()
            store["fields"]["NOTES"] = "synthetic note"
            write_store(store, path)
            grant = issue_consent(vault_path=path, action="get", key="NOTES", purpose="test_dummy")
            self.run_with_closed_reader(path, "get", "NOTES", "--purpose", "test_dummy", "--consent-id", grant["id"])
            self.assertEqual(list_consents(path), [])
            self.assertEqual(read_audit_events(path)[-1]["operation_state"], "outcome_unknown")

    def test_closed_pipe_keeps_the_set_but_does_not_confirm_delivery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "vault.json"
            self.run_with_closed_reader(path, "set", "NOTES", "--stdin", "--purpose", "test_dummy")
            self.assertEqual(read_store(path=path)["fields"]["NOTES"], "synthetic note")
            self.assertEqual(read_audit_events(path)[-1]["operation_state"], "outcome_unknown")
