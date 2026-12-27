from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from agent_personal_vault.audit import audit_path, audit_summary, begin_audit_operation, read_audit_events
from agent_personal_vault.cli import main
from agent_personal_vault.consent import issue_consent, list_consents
from agent_personal_vault.vault import blank_store, write_store


class AuditDenialTests(unittest.TestCase):
    def test_summary_counts_denied_get_and_env_once_each(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "vault.json"
            store = blank_store()
            store["fields"]["NOTES"] = "synthetic note"
            write_store(store, path)
            grant = issue_consent(vault_path=path, action="get", key="NOTES", purpose="local_draft")
            for command in (["get", "NOTES"], ["env"], ["env", "--i-understand-bulk-raw-export"]):
                with redirect_stdout(io.StringIO()) as output, self.assertRaises(SystemExit) as denied:
                    main(["--store", str(path), *command, "--purpose", "test_dummy", "--consent-id", grant["id"]])
                self.assertNotEqual(denied.exception.code, 0)
                self.assertEqual(output.getvalue(), "")
            self.assertEqual(len(list_consents(path)), 1)
            self.assertEqual(sum(row["outcome"] == "denied" for row in read_audit_events(path)), 3)
            self.assertEqual(audit_summary(path)["operation_outcomes"]["rejected"], 3)

            operation = begin_audit_operation(vault_path=path, actor="cli", action="encrypt")
            operation.rejected()

            incomplete = dict(read_audit_events(path)[-1])
            del incomplete["operation_state"]
            with audit_path(path).open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(incomplete) + "\n")

            self.assertEqual(audit_summary(path)["operation_outcomes"]["rejected"], 4)
