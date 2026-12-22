from __future__ import annotations

import re
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from agent_personal_vault import gui
from agent_personal_vault.audit import audit_path
from agent_personal_vault.vault import load_store

API_CALLS = (
    ("POST", "/api/profile/view"),
    ("POST", "/api/profile"),
    ("POST", "/api/storage/acknowledge"),
    ("POST", "/api/consent/approve"),
    ("POST", "/api/consent/deny"),
    ("GET", "/api/consent/requests"),
    ("GET", "/api/audit"),
    ("GET", "/api/profile"),
)


class GuiPageKeyTests(unittest.TestCase):
    """The launch tab, not the browser-wide cookie alone, identifies the GUI page."""

    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.vault = Path(temp.name) / "vault.json"
        load_store(create=True, path=self.vault)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), gui.Handler)
        self.launch_token = gui.configure_gui_server(self.server, self.vault, "job_hunting_profile")
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 5)
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def request(self, method: str, path: str, headers: dict[str, str] | None = None) -> tuple[int, object, str]:
        request = urllib.request.Request(
            self.base + path,
            data=b"{}" if method == "POST" else None,
            method=method,
            headers={"Origin": self.base, "Content-Type": "application/json", **(headers or {})},
        )
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, response.headers, response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            with error:
                return error.code, error.headers, error.read().decode("utf-8")

    def launch(self) -> tuple[str, str]:
        status, headers, body = self.request("GET", f"/?token={self.launch_token}")
        self.assertEqual(status, 200)
        key = re.search(r'sessionStorage\.setItem\("apv_page_key", "([^"]+)"\)', body)
        self.assertIsNotNone(key)
        return headers["Set-Cookie"].split(";", 1)[0], key.group(1)

    def test_api_rejects_a_session_cookie_without_the_page_key(self) -> None:
        cookie, key = self.launch()
        for method, path in API_CALLS:
            for name, extra in {
                "missing": {},
                "wrong": {"X-APV-Page-Key": "x" * len(key)},
                "empty": {"X-APV-Page-Key": ""},
                "non-ascii": {"X-APV-Page-Key": "\xe9"},
                "cookie value": {"X-APV-Page-Key": cookie.partition("=")[2]},
            }.items():
                with self.subTest(method=method, path=path, key=name):
                    status, _headers, body = self.request(method, path, {"Cookie": cookie, **extra})
                    self.assertEqual((status, body), (403, '{"error": "forbidden"}'))
        self.assertFalse(audit_path(self.vault).exists())

    def test_api_rejects_the_page_key_without_a_session_cookie(self) -> None:
        _cookie, key = self.launch()
        for method, path in API_CALLS:
            with self.subTest(method=method, path=path):
                self.assertEqual(self.request(method, path, {"X-APV-Page-Key": key})[0], 403)

    def test_launch_tab_can_use_the_api(self) -> None:
        cookie, key = self.launch()
        headers = {"Cookie": cookie, "X-APV-Page-Key": key}
        self.assertEqual(self.request("POST", "/api/profile/view", headers)[0], 200)
        self.assertEqual(self.request("GET", "/api/consent/requests", headers)[0], 200)
        self.assertEqual(self.request("GET", "/api/audit", headers)[0], 200)

    def test_page_key_is_only_returned_by_the_one_time_launch(self) -> None:
        cookie, key = self.launch()
        status, headers, body = self.request("GET", "/", {"Cookie": cookie})
        self.assertEqual(status, 200)
        self.assertNotIn(key, body)
        self.assertNotIn(key, str(headers))
        replayed_status, replayed_headers, replayed_body = self.request("GET", f"/?token={self.launch_token}")
        self.assertEqual(replayed_status, 403)
        self.assertNotIn(key, replayed_body + str(replayed_headers))
        self.assertNotIn(key, cookie)

    def test_page_key_expires_with_the_session(self) -> None:
        cookie, key = self.launch()
        self.server.gui_session_expires_at = self.server.monotonic()  # type: ignore[attr-defined]
        headers = {"Cookie": cookie, "X-APV-Page-Key": key}
        self.assertEqual(self.request("POST", "/api/profile/view", headers)[0], 403)

    def test_every_response_refuses_to_be_framed(self) -> None:
        launch = self.request("GET", f"/?token={self.launch_token}")
        cookie = launch[1]["Set-Cookie"].split(";", 1)[0]
        responses = {
            "launch": launch,
            "page": self.request("GET", "/", {"Cookie": cookie}),
            "page without session": self.request("GET", "/"),
            "api": self.request("GET", "/api/audit", {"Cookie": cookie}),
            "unknown path": self.request("GET", "/missing"),
            "unsupported method": self.request("PUT", "/"),
        }
        for name, (_status, headers, _body) in responses.items():
            with self.subTest(response=name):
                self.assertEqual(headers.get_all("X-Frame-Options"), ["DENY"])
                self.assertEqual(headers.get_all("Content-Security-Policy"), ["frame-ancestors 'none'"])


if __name__ == "__main__":
    unittest.main()
