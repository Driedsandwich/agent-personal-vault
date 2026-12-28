from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from agent_personal_vault.audit import write_audit_event
from agent_personal_vault.cli import main


class LegacyAuditDenialTests(unittest.TestCase):
    def test_resolved_legacy_consent_denial_is_not_a_rejected_operation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "vault.json"
            # Older versions wrote a single event for a completed human decision.
            write_audit_event(
                vault_path=path, actor="cli", action="consent_deny", key="NOTES",
                purpose="test_dummy", outcome="denied", source="request_denial",
                human_operated=True, request_id="r_dummy",
            )
            with redirect_stdout(io.StringIO()) as output:
                main(["--store", str(path), "audit", "summary"])
            summary = json.loads(output.getvalue())
            self.assertEqual(summary["by_action"]["consent_deny"], 1)
            self.assertEqual(summary["operation_outcomes"]["rejected"], 0)
