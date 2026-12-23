"""Pin documented limits, stored formats, and guards at their exact edges."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from agent_personal_vault.audit import audit_path, read_audit_events, write_audit_event
from agent_personal_vault.consent import (
    ConsentError,
    consent_path,
    create_consent_request,
    issue_consent,
    list_consent_requests,
    prune_consent_records,
    resolve_consent_request,
)
from agent_personal_vault.crypto_store import cryptography_available, decrypt_store_payload
from agent_personal_vault.mcp_server import MCPServer
from agent_personal_vault.private_io import read_private_bytes, read_private_json, write_private_bytes, write_private_json
from agent_personal_vault.resource_limits import MAX_CONSENT_RECORDS, ResourceLimitError, validate_json_resources
from agent_personal_vault.sidecar_store import read_sidecar_bytes, vault_uses_encryption, write_sidecar_bytes
from agent_personal_vault.vault import blank_store, load_store, normalize_postal_code, validate_store_shape, write_store

PINNED_PASSPHRASE = "dummy pinned fixture phrase"
PINNED_ENVELOPES = (
    {
        "app": "agent-personal-vault", "storage": "encrypted-json-v1", "cipher": "AES-256-GCM", "version": 1,
        "kdf": "pbkdf2-hmac-sha256", "iterations": 390000,
        "salt": "40i6Rxihy/KayLH2KYIZKA==", "nonce": "a/bfJl2bS/aRuMEq",
        "ciphertext": "yz3mbvh/+ulrP5i01rzdTIsfdmD1hsxBZP0K5c0WX0HN",
    },
    {
        "app": "agent-personal-vault", "storage": "encrypted-json-v2", "cipher": "AES-256-GCM", "version": 2,
        "kdf": "argon2id", "iterations": 2, "memory_kib": 19456, "parallelism": 1,
        "salt": "fV0jzPIjSGT5QCA8dl3aUA==", "nonce": "rI95B3fHNWnbwjAv",
        "ciphertext": "Eiq54dOhVdQrXtfsoYj751KaxgeV4YnV02aF0uqi2rNT",
    },
)


def nested_lists(depth: int) -> list:
    value: list = []
    for _ in range(depth - 1):
        value = [value]
    return value


class DocumentedBoundaryTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "vault.json"

    def audit_source(self, source: str) -> str:
        return write_audit_event(vault_path=self.path, actor="test", action="check", source=source)["source"]

    def test_audit_source_redacts_contact_shapes_outside_ascii_and_domestic_formats(self) -> None:
        load_store(create=True, path=self.path)
        for source in ("taro@例え.jp", "312 555 0123", "31255 50123"):
            with self.subTest(source=source):
                self.assertEqual(self.audit_source(source), "[redacted]")
        self.assertEqual(self.audit_source("direct_grant"), "direct_grant")

    def test_audit_log_accepts_a_line_that_exactly_reaches_the_limit(self) -> None:
        load_store(create=True, path=self.path)
        event = {"vault_path": self.path, "actor": "test", "action": "check"}
        with mock.patch("agent_personal_vault.audit.now_iso", return_value="2026-01-01T00:00:00+00:00"):
            write_audit_event(**event)
            line_bytes = audit_path(self.path).stat().st_size
            with mock.patch("agent_personal_vault.audit.MAX_AUDIT_BYTES", line_bytes * 2):
                write_audit_event(**event)
                self.assertEqual(len(read_audit_events(self.path)), 2)
                with self.assertRaises(ResourceLimitError):
                    write_audit_event(**event)

    def test_consent_ttl_stops_at_the_documented_3600_seconds(self) -> None:
        load_store(create=True, path=self.path)
        grant = {"vault_path": self.path, "action": "get", "key": "EMAIL", "purpose": "test_dummy"}
        issue_consent(**grant, ttl_seconds=3600)
        with self.assertRaises(ConsentError):
            issue_consent(**grant, ttl_seconds=3601)

    def test_consent_state_holds_the_documented_number_of_records(self) -> None:
        load_store(create=True, path=self.path)
        request = {"vault_path": self.path, "action": "get", "key": "EMAIL", "purpose": "test_dummy"}
        resolved = create_consent_request(**request)
        resolve_consent_request(vault_path=self.path, request_id=resolved["id"], approve=False)
        path = consent_path(self.path)
        state = read_private_json(path)
        # A resolved request is the largest record, so it is the worst case for the structure limit.
        template = state["requests"][0]
        state["requests"] = [{**template, "id": f"r_{index:024x}"} for index in range(MAX_CONSENT_RECORDS - 2)]
        path.write_text(json.dumps(state), encoding="utf-8")
        pending = create_consent_request(**request)
        resolve_consent_request(vault_path=self.path, request_id=pending["id"], approve=True)
        state = read_private_json(path)
        self.assertEqual(len(state["requests"]) + len(state["grants"]), MAX_CONSENT_RECORDS)
        with self.assertRaisesRegex(ConsentError, "record limit"):
            create_consent_request(**request)

    def test_consent_prune_removes_only_stale_pending_requests(self) -> None:
        load_store(create=True, path=self.path)
        create_consent_request(vault_path=self.path, action="get", key="EMAIL", purpose="test_dummy")
        now = datetime.now(timezone.utc)
        self.assertEqual(prune_consent_records(self.path, now=now + timedelta(days=1))["requests_removed"], 0)
        self.assertEqual(prune_consent_records(self.path, now=now + timedelta(days=40))["requests_removed"], 1)
        self.assertEqual(list_consent_requests(self.path, include_resolved=True), [])

    @unittest.skipUnless(cryptography_available(), "cryptography is optional")
    def test_previously_written_encrypted_vaults_stay_readable(self) -> None:
        for envelope in PINNED_ENVELOPES:
            with self.subTest(storage=envelope["storage"]):
                self.assertEqual(decrypt_store_payload(envelope, PINNED_PASSPHRASE), {"note": "dummy"})

    @unittest.skipUnless(cryptography_available(), "cryptography is optional")
    def test_encrypted_sidecar_accepts_plaintext_that_exactly_reaches_the_limit(self) -> None:
        write_store(blank_store(), self.path, passphrase=PINNED_PASSPHRASE, encrypted=True)
        options = {"vault_path": self.path, "kind": "audit", "passphrase": PINNED_PASSPHRASE}
        payload = b'{"note": "dummy"}\n'
        write_sidecar_bytes(audit_path(self.path), payload, **options)
        read = lambda limit: read_sidecar_bytes(audit_path(self.path), max_bytes=limit, **options)
        self.assertEqual(read(len(payload)), payload)
        with self.assertRaises(ResourceLimitError):
            read(len(payload) - 1)

    def test_mcp_check_reports_missing_keys_without_values_or_path(self) -> None:
        store = blank_store()
        store["fields"]["EMAIL"] = "taro@example.test"
        write_store(store, self.path)
        result = MCPServer(self.path, "job_hunting_profile").call_tool("apv.check")
        summary = json.loads(result["content"][0]["text"])
        self.assertEqual(summary["registered"], 1)
        self.assertNotIn("EMAIL", summary["required_missing"])
        self.assertIn("PHONE", summary["required_missing"])
        self.assertNotIn("path", summary)
        self.assertNotIn("taro@example.test", result["content"][0]["text"])

    def test_mcp_message_limit_is_exactly_256_kib(self) -> None:
        for size, code in ((256 * 1024, -32601), (256 * 1024 + 1, -32600)):
            with self.subTest(size=size):
                message = b'{"id": 1, "method": "dummy"}'
                line = message + b" " * (size - len(message) - 1) + b"\n"
                stdin = mock.Mock(buffer=io.BytesIO(line))
                with mock.patch("sys.stdin", stdin), mock.patch("sys.stdout", io.StringIO()) as stdout:
                    MCPServer(self.path, "job_hunting_profile").serve()
                self.assertEqual(json.loads(stdout.getvalue())["error"]["code"], code)

    def test_private_state_limit_is_exactly_12_mib(self) -> None:
        limit = 12 * 1024 * 1024
        write_private_bytes(self.path, b"x" * limit)
        self.assertEqual(len(read_private_bytes(self.path)), limit)
        write_private_bytes(self.path, b"x" * (limit + 1))
        with self.assertRaises(ResourceLimitError):
            read_private_bytes(self.path)

    def test_private_json_accepts_a_payload_that_exactly_reaches_the_limit(self) -> None:
        payload = {"note": "dummy"}
        size = len((json.dumps(payload, indent=2) + "\n").encode("utf-8"))
        with mock.patch("agent_personal_vault.private_io.MAX_PRIVATE_JSON_BYTES", size):
            write_private_json(self.path, payload)
            self.assertEqual(read_private_json(self.path), payload)
        with mock.patch("agent_personal_vault.private_io.MAX_PRIVATE_JSON_BYTES", size - 1):
            with self.assertRaises(ResourceLimitError):
                write_private_json(self.path, payload)

    def test_json_depth_limit_is_exactly_32(self) -> None:
        validate_json_resources(nested_lists(32))
        with self.assertRaises(ResourceLimitError):
            validate_json_resources(nested_lists(33))

    def test_plain_sidecar_accepts_bytes_that_exactly_reach_the_limit(self) -> None:
        load_store(create=True, path=self.path)
        read = lambda limit: read_sidecar_bytes(audit_path(self.path), vault_path=self.path, kind="audit", max_bytes=limit)
        for payload in (b'{"a": 1}\n', b'{"a": 1}\n{"a": 2}\n'):
            with self.subTest(lines=payload.count(b"\n")):
                write_private_bytes(audit_path(self.path), payload)
                self.assertEqual(read(len(payload)), payload)
                with self.assertRaises(ResourceLimitError):
                    read(len(payload) - 1)

    def test_missing_vault_does_not_use_encryption(self) -> None:
        self.assertFalse(vault_uses_encryption(self.path))

    def test_store_shape_accepts_missing_fields_and_rejects_a_list(self) -> None:
        self.assertEqual(validate_store_shape({"revision": 1}), {"revision": 1})
        with self.assertRaisesRegex(ValueError, "vault store is invalid"):
            validate_store_shape({"fields": []})

    def test_postal_code_without_seven_digits_keeps_the_typed_text(self) -> None:
        self.assertEqual(normalize_postal_code("１２３４５６７"), "123-4567")
        self.assertEqual(normalize_postal_code(" １２３−４５ "), "123-45")


if __name__ == "__main__":
    unittest.main()
