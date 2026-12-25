from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from agent_personal_vault.privacy import DISPOSE_CONFIRMATION

ROOT = Path(__file__).resolve().parents[1]
STATE_FILES = ("vault.json", "consents.json", "audit.jsonl")
BLANKS = ("", " ", "\t \n")


class EmptyStoreTests(unittest.TestCase):
    """An empty --store must never mean "the default vault"."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve() / "home"
        self.default_dir = self.home / ".local" / "share" / "agent-personal-vault"
        self.env = {key: value for key, value in os.environ.items() if not key.startswith(("AGENT_PERSONAL_VAULT_", "XDG_"))}
        self.env.update(HOME=str(self.home), USERPROFILE=str(self.home), PYTHONPATH=str(ROOT), PYTHONDONTWRITEBYTECODE="1")
        # Never go on unless a child process really sees the temporary home as its default.
        probe = self.python("-c", "from agent_personal_vault.vault import store_path; print(store_path())")
        if probe.stdout.strip() != str(self.default_dir / "vault.json"):
            raise RuntimeError("the default store is not inside the temporary home; refusing to run")

        self.default_dir.mkdir(parents=True, mode=0o700)
        self.cli("init", check=True)
        self.cli("set", "FAMILY_NAME", "--stdin", "--purpose", "test", stdin="Example\n", check=True)
        self.default_dir.joinpath("consents.json").touch(mode=0o600)
        self.before = self.snapshot()
        self.assertEqual(set(STATE_FILES), set(self.before))

    def python(self, *args: str, stdin: str = "", env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, *args], input=stdin, env=env or self.env, cwd=self.home.parent, capture_output=True, text=True, timeout=15
        )

    def cli(self, *args: str, stdin: str = "", check: bool = False, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        result = self.python("-m", "agent_personal_vault.cli", *args, stdin=stdin, env=env)
        if check:
            self.assertEqual(0, result.returncode, result.stderr)
        return result

    def snapshot(self) -> dict[str, bytes]:
        return {name: (self.default_dir / name).read_bytes() for name in STATE_FILES if (self.default_dir / name).exists()}

    def assert_refused(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertNotEqual(0, result.returncode)
        self.assertIn("must not be empty", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual("", result.stdout)
        self.assertEqual(self.before, self.snapshot())

    def test_cli_refuses_a_blank_store_and_keeps_the_default_files(self) -> None:
        for blank in BLANKS:
            for command in (
                ("privacy", "dispose", "--confirm", DISPOSE_CONFIRMATION),
                ("privacy", "prune"),
                ("check",),
                ("init",),
            ):
                with self.subTest(blank=blank, command=command):
                    self.assert_refused(self.cli("--store", blank, *command))
        self.assert_refused(self.cli("--store=", "privacy", "dispose", "--confirm", DISPOSE_CONFIRMATION))

    def test_gui_and_mcp_refuse_a_blank_store(self) -> None:
        for module in ("gui", "mcp_server"):
            for blank in BLANKS:
                with self.subTest(module=module, blank=blank):
                    # A server that starts anyway is stopped by the timeout and fails the test.
                    self.assert_refused(self.python("-m", f"agent_personal_vault.{module}", "--store", blank))

    def test_blank_home_variable_is_refused_too(self) -> None:
        for blank in BLANKS:
            with self.subTest(blank=blank):
                env = {**self.env, "AGENT_PERSONAL_VAULT_HOME": blank}
                self.assert_refused(self.cli("privacy", "dispose", "--confirm", DISPOSE_CONFIRMATION, env=env))

    def test_dispose_and_prune_name_their_target_and_touch_nothing_else(self) -> None:
        other = self.home.parent / "other" / "vault.json"
        self.cli("--store", str(other), "init", check=True)
        for command in (("privacy", "prune"), ("privacy", "dispose", "--confirm", DISPOSE_CONFIRMATION)):
            with self.subTest(command=command):
                result = self.cli("--store", str(other), *command, check=True)
                self.assertIn(f"target: {other}", result.stderr)
                self.assertNotIn("target:", result.stdout)
        self.assertFalse(other.exists())
        self.assertEqual(self.before, self.snapshot())

    def test_without_store_the_default_vault_is_still_used(self) -> None:
        self.assertIn("target: ", self.cli("privacy", "dispose", "--confirm", DISPOSE_CONFIRMATION, check=True).stderr)
        self.assertEqual({}, self.snapshot())


if __name__ == "__main__":
    unittest.main()
