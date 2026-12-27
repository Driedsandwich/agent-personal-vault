from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from agent_personal_vault.audit import audit_path, audit_summary
from agent_personal_vault.consent import issue_consent
from agent_personal_vault.vault import blank_store, write_store


class OutputEncodingTests(unittest.TestCase):
    def test_unencodable_value_is_absent_even_as_an_escape_in_stderr(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "vault.json"
            store = blank_store()
            marker = "🧪"
            store["fields"]["NOTES"] = marker
            write_store(store, path)
            grant = issue_consent(vault_path=path, action="get", key="NOTES", purpose="test_dummy")
            result = subprocess.run(
                [
                    sys.executable, "-m", "agent_personal_vault.cli", "--store", str(path),
                    "get", "NOTES", "--purpose", "test_dummy", "--consent-id", grant["id"],
                ],
                env={**os.environ, "PYTHONIOENCODING": "ascii:strict"},
                capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            for diagnostics in (result.stderr, audit_path(path).read_bytes()):
                self.assertNotIn(marker.encode(), diagnostics)
                self.assertNotIn(marker.encode("unicode_escape"), diagnostics)
            self.assertEqual(audit_summary(path)["operation_outcomes"]["outcome_unknown"], 1)
