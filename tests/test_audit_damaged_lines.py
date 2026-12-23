"""The audit log stays readable when single lines are damaged."""

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from agent_personal_vault import cli
from agent_personal_vault.audit import audit_path, audit_summary, audit_tail, prune_audit_events, write_audit_event
from agent_personal_vault.private_io import write_private_bytes
from agent_personal_vault.vault import blank_store, write_store

UNREADABLE = {
    "very long number": b'{"timestamp": ' + b"1" * 4301 + b"}",
    "very deep nesting": b"[" * 100_000,
    "nesting beyond the limit": b'{"a": ' + b"[" * 40 + b"]" * 40 + b"}",
    "unpaired surrogate": b'{"action": "\\ud800"}',
    "not JSON": b'{"action": "cut',
    "not an object": b"[1]",
}


class AuditDamagedLineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "vault.json"
        write_store(blank_store(), self.path)
        for index in range(3):
            self.write(f"dummy{index}")
        self.log = audit_path(self.path)

    def write(self, action: str) -> None:
        write_audit_event(vault_path=self.path, actor="cli", action=action, purpose="test_dummy")

    def actions(self) -> list[str]:
        return [event["action"] for event in audit_tail(self.path, limit=0)["events"]]

    def insert(self, line: bytes, at: int) -> None:
        rows = self.log.read_bytes().splitlines(keepends=True)
        write_private_bytes(self.log, b"".join([*rows[:at], line + b"\n", *rows[at:]]))

    def tail_as_cli(self) -> list[str]:
        with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")) as out:
            with contextlib.redirect_stderr(io.StringIO()):
                cli.main(["--store", str(self.path), "audit", "tail", "--limit", "0"])
            out.flush()
            text = out.buffer.getvalue().decode()
        return [json.loads(line)["action"] for line in text.splitlines()]

    def test_event_after_an_interrupted_line_is_shown(self) -> None:
        write_private_bytes(self.log, self.log.read_bytes()[:-5])
        self.write("after")
        self.assertEqual(self.actions(), ["dummy0", "dummy1", "after"])

    def test_event_after_a_missing_last_newline_keeps_both(self) -> None:
        write_private_bytes(self.log, self.log.read_bytes()[:-1])
        self.write("after")
        self.assertEqual(self.actions(), ["dummy0", "dummy1", "dummy2", "after"])

    def test_unreadable_line_is_skipped_and_counted(self) -> None:
        clean = self.log.read_bytes()
        for name, line in UNREADABLE.items():
            for at in (0, 1, 3):
                with self.subTest(name, at=at):
                    write_private_bytes(self.log, clean)
                    self.insert(line, at)
                    self.assertEqual(self.tail_as_cli(), ["dummy0", "dummy1", "dummy2"])
                    summary = audit_summary(self.path)
                    self.assertEqual((summary["events"], summary["malformed_records_skipped"]), (3, 1))
                    self.write("after")
                    self.assertEqual(self.actions(), ["dummy0", "dummy1", "dummy2", "after"])

    def test_log_of_one_unreadable_line_does_not_stop_writes_or_prune(self) -> None:
        for name, line in UNREADABLE.items():
            with self.subTest(name):
                write_private_bytes(self.log, line + b"\n")
                result = prune_audit_events(self.path)
                self.assertEqual(result, {"removed": 0, "retained": 1, "malformed_retained": 1})
                self.write("after")
                self.assertEqual(self.actions(), ["after"])
                self.assertTrue(self.log.read_bytes().startswith(line))

    def test_summary_accepts_an_unexpected_operation_state(self) -> None:
        for state in ("[]", "{}", "null", "1"):
            with self.subTest(state):
                self.insert(b'{"operation_id": "o_dummy", "operation_state": %s}' % state.encode(), 1)
                self.assertGreaterEqual(audit_summary(self.path)["events"], 3)


if __name__ == "__main__":
    unittest.main()
