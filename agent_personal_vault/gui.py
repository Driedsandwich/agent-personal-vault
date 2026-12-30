"""Small local browser GUI."""

from __future__ import annotations

import argparse
import hashlib
import html
import hmac
import io
import json
import os
import secrets
import threading
import time
import tempfile
import webbrowser
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socket import socket
from urllib.parse import parse_qs, urlparse

from .audit import AuditOperation, audit_summary, audit_tail, begin_audit_operation, write_audit_event
from .consent import ConsentError, list_consent_requests, resolve_consent_request
from .crypto_store import is_encrypted_payload
from .private_io import private_file_exists, read_private_json
from .resource_limits import MAX_GUI_BODY_BYTES, validate_json_resources
from .schemas import DERIVED_FIELDS
from .vault import (
    VaultConflictError,
    check_summary,
    derived_fields,
    get_schema,
    load_store,
    normalize_value,
    read_store,
    resolve_store_path,
    store_path_warnings,
    store_revision,
    write_store,
)


GUI_BOOTSTRAP_TTL_SECONDS = 300
GUI_SESSION_TTL_SECONDS = 900
GUI_SESSION_COOKIE = "apv_session"
GUI_PAGE_KEY_HEADER = "X-APV-Page-Key"
GUI_PAGE_KEY_STORAGE = "apv_page_key"
GUI_REQUEST_TIMEOUT_SECONDS = 10
GUI_MAX_ACTIVE_REQUESTS = 16


def schema_payload(schema_name: str) -> dict:
    return {
        key: {
            "label": spec.label,
            "group": spec.group,
            "optional": spec.optional,
            "hint": spec.hint,
            "example": spec.example,
            "input_type": spec.input_type,
            "options": list(spec.options),
        }
        for key, spec in get_schema(schema_name).items()
    }


def page_html(schema_name: str, store_warnings: list[str] | None = None) -> str:
    warning_html = "".join(f'<p class="danger">{html.escape(warning)}</p>' for warning in (store_warnings or []))
    return f"""<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Agent Personal Vault</title>
  <style>
    body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Yu Gothic", sans-serif; background: #f6f7f9; color: #17202a; }}
    .app {{ display: grid; grid-template-columns: 240px minmax(420px, 1fr) 320px; min-height: 100vh; }}
    aside {{ background: #101828; color: #eef2f6; padding: 20px; }}
    main {{ padding: 22px; }}
    .panel {{ background: #fff; border: 1px solid #d9dee7; border-radius: 8px; padding: 16px; margin-bottom: 16px; color: #17202a; }}
    .nav button {{ display: block; width: 100%; margin: 0 0 8px; text-align: left; }}
    button, input, textarea, select {{ font: inherit; }}
    button {{ min-height: 34px; border: 1px solid #c4cad6; border-radius: 7px; background: #fff; padding: 0 10px; cursor: pointer; }}
    button.primary {{ background: #2764d8; border-color: #2764d8; color: #fff; }}
    input, textarea, select {{ width: 100%; border: 1px solid #c4cad6; border-radius: 7px; padding: 8px; }}
    textarea {{ min-height: 80px; }}
    .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
    .field.full {{ grid-column: 1 / -1; }}
    label {{ display: flex; justify-content: space-between; gap: 8px; font-weight: 600; margin-bottom: 5px; }}
    .hint, .example, .key {{ color: #667085; font-size: 12px; }}
    .bar {{ height: 8px; background: #e5e7eb; border-radius: 99px; overflow: hidden; }}
    .bar > span {{ display: block; height: 100%; background: #13795b; }}
    .request {{ border-top: 1px solid #e5e7eb; padding: 10px 0; }}
    .request:first-child {{ border-top: 0; }}
    .request-actions {{ display: flex; gap: 8px; margin-top: 8px; }}
    .bulk-warning {{ border: 1px solid #f04438; background: #fff4f2; color: #9f1f12; border-radius: 6px; padding: 8px; margin-top: 8px; font-weight: 600; }}
    .danger {{ color: #b42318; }}
    .muted {{ color: #667085; }}
    @media (max-width: 900px) {{ .app {{ display: block; }} aside {{ position: static; }} .grid {{ grid-template-columns: 1fr; }} }}
  </style>
</head>
<body>
<div class="app">
  <aside>
    <h1>Agent Personal Vault</h1>
    <p class="muted">AIエージェントが必要時だけ参照するローカル個人情報vault。alpha版。</p>
    <div class="nav" id="nav"></div>
  </aside>
  <main>
    <div class="panel">
      <button class="primary" id="save">保存</button>
      <button id="reload">再読込</button>
      <button id="mask">マスク切替</button>
      <span id="state">保存済み</span>
      <p class="danger">alpha版です。既定では暗号化しません。共有端末、侵害済み端末、公開Issue、スクリーンショットでは使わないでください。</p>
      <p class="danger">平文JSONはbackup、cloud sync、snapshot、手動コピーに残る可能性があります。同期・共有される保存先は避けてください。</p>
      {warning_html}
      <p class="danger">外部送信はしません。応募、登録、メール送信、アップロードは別途人間確認してください。</p>
    </div>
    <form id="form"></form>
  </main>
  <aside>
    <section class="panel">
      <h2>状態</h2>
      <div id="count">0/0</div>
      <div class="bar"><span id="progress" style="width:0%"></span></div>
      <h3>不足項目</h3>
      <ul id="missing"></ul>
    </section>
    <section class="panel">
      <h2>派生項目</h2>
      <div id="derived"></div>
    </section>
    <section class="panel">
      <h2>同意リクエスト</h2>
      <p class="hint">consent tokenは人間承認の受け渡し用であり、認証・認可境界ではありません。同じOSユーザー権限のローカルprocessを信頼できる範囲で使ってください。</p>
      <div id="consentResult" class="hint"></div>
      <div id="consentRequests">読み込み中</div>
    </section>
    <section class="panel">
      <h2>監査ログ</h2>
      <p class="hint">監査ログはraw-free metadataです。改ざん不能・署名済み・外部保全済みの証跡ではありません。</p>
      <div id="auditSummary">読み込み中</div>
      <div id="auditEvents"></div>
    </section>
  </aside>
</div>
<script>
const SCHEMA_NAME = "{html.escape(schema_name, quote=True)}";
const schema = {json.dumps(schema_payload(schema_name), ensure_ascii=False)};
const derivedSchema = {json.dumps(DERIVED_FIELDS, ensure_ascii=False)};
const form = document.getElementById("form");
let fields = {{}};
let masked = false;
let dirty = false;
let editVersion = 0;
let profileRead = 0;
let auditRead = 0;
let saving = null;
let reloading = null;
let timer = null;
let storageContext = "";
let storageProtection = "plain-json";
let plaintextAcknowledgedContext = "";
let revision = 0;

// Every API call carries the key held by the launch tab.
let pageKey = "";
try {{ pageKey = sessionStorage.getItem("{GUI_PAGE_KEY_STORAGE}") || ""; }} catch (_err) {{ pageKey = ""; }}

function esc(value) {{ return String(value).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;"); }}
function api(path, options={{}}) {{
  if (!pageKey) return Promise.reject(new Error("このタブは起動時に開いたGUIのタブではありません。元のタブを使うか、apv-guiを起動し直してください。"));
  return fetch(path, {{...options, headers: {{...(options.headers || {{}}), "{GUI_PAGE_KEY_HEADER}": pageKey}}}}).then(async r => {{
    const data = await r.json().catch(() => ({{}}));
    if (r.status === 403) throw new Error("接続の期限が切れたか、このタブからは操作できません。apv-guiを起動し直してください。");
    if (!r.ok) throw new Error(data.error || "request failed");
    return data;
  }});
}}
function groups() {{ return [...new Set(Object.values(schema).map(x => x.group))]; }}
function value(key) {{ return String(fields[key] || ""); }}
function maskValue(v) {{ return v ? "••••" : ""; }}
function derived() {{
  return {{
    FULL_NAME: [value("FAMILY_NAME").trim(), value("GIVEN_NAME").trim()].filter(Boolean).join("　"),
    FULL_NAME_KANA: [value("FAMILY_NAME_KANA").trim(), value("GIVEN_NAME_KANA").trim()].filter(Boolean).join("　"),
    NAME_SEPARATOR: "全角スペース",
  }};
}}
function setState(text) {{ document.getElementById("state").textContent = text; }}
function showError(error, id = "state") {{
  if (!error.staleAudit) document.getElementById(id).textContent = error.message;
}}
function collect() {{
  if (masked) return fields;
  const next = {{...fields}};
  for (const key of Object.keys(schema)) {{
    const node = form.querySelector(`[data-key="${{key}}"]`);
    if (node) next[key] = node.value;
  }}
  return next;
}}
function renderControl(key) {{
  const info = schema[key];
  const raw = value(key);
  const shown = masked ? maskValue(raw) : raw;
  if (masked) return `<input type="text" data-key="${{key}}" value="${{esc(shown)}}" readonly>`;
  if (info.options && info.options.length) {{
    return `<select data-key="${{key}}">` + info.options.map(o => `<option value="${{esc(o)}}" ${{o === raw ? "selected" : ""}}>${{esc(o || "選択してください")}}</option>`).join("") + `</select>`;
  }}
  if (key === "ADDRESS" || key === "QUALIFICATIONS" || key === "NOTES") return `<textarea data-key="${{key}}">${{esc(shown)}}</textarea>`;
  return `<input type="${{esc(info.input_type || "text")}}" data-key="${{key}}" value="${{esc(shown)}}">`;
}}
function render() {{
  document.getElementById("nav").innerHTML = groups().map(g => `<button onclick="document.getElementById('${{esc(g)}}').scrollIntoView()">${{esc(g)}}</button>`).join("");
  form.innerHTML = groups().map(group => {{
    const keys = Object.keys(schema).filter(k => schema[k].group === group);
    return `<section class="panel" id="${{esc(group)}}"><h2>${{esc(group)}}</h2><div class="grid">` + keys.map(key => {{
      const info = schema[key];
      return `<div class="field ${{["ADDRESS","QUALIFICATIONS","NOTES"].includes(key) ? "full" : ""}}"><label>${{esc(info.label)}}<span class="key">${{esc(key)}}</span></label>${{renderControl(key)}}<div class="hint">${{esc(info.hint || "")}}</div><div class="example">例: ${{esc(info.example || "")}}</div></div>`;
    }}).join("") + `</div></section>`;
  }}).join("");
  updateSide();
}}
function updateSide() {{
  const required = Object.keys(schema).filter(k => !schema[k].optional);
  const missing = required.filter(k => !value(k).trim());
  const filled = required.length - missing.length;
  document.getElementById("count").textContent = `${{filled}}/${{required.length}}`;
  document.getElementById("progress").style.width = `${{Math.round((filled / required.length) * 100)}}%`;
  document.getElementById("missing").innerHTML = missing.length ? missing.map(k => `<li>${{esc(schema[k].label)}} <span class="key">${{esc(k)}}</span></li>`).join("") : "<li>不足項目なし</li>";
  const d = masked ? null : derived();
  document.getElementById("derived").innerHTML = Object.keys(derivedSchema).map(k => `<div>${{esc(derivedSchema[k])}}: <strong>${{masked ? "非表示" : esc(d[k] || "未生成")}}</strong></div>`).join("");
}}
async function loadConsentRequests() {{
  const data = await api("/api/consent/requests");
  const requests = data.requests || [];
  const node = document.getElementById("consentRequests");
  if (!requests.length) {{ node.innerHTML = "<p class='muted'>保留中のリクエストなし</p>"; return; }}
  node.innerHTML = requests.map(req => `<div class="request">
    <div><strong>${{esc(req.action)}} ${{esc(req.key)}}</strong></div>
    <div class="hint">目的: ${{esc(req.purpose || "")}}</div>
    <div class="hint">要求元: ${{esc(req.actor || "")}} / ${{esc(req.requested_at || "")}} / 期限: ${{esc(req.expires_at || "")}}</div>
    ${{(req.action === "env" || req.key === "*") ? `<div class="bulk-warning">一括raw exportの同意リクエストです。public alphaのAIエージェント通常導線ではありません。必要性を人間が確認してから判断してください。</div>` : ""}}
    <div class="request-actions">
      <button data-consent-id="${{esc(req.id)}}" data-consent-decision="approve">承認</button>
      <button data-consent-id="${{esc(req.id)}}" data-consent-decision="deny">拒否</button>
    </div>
  </div>`).join("");
  node.querySelectorAll("[data-consent-id][data-consent-decision]").forEach(button => {{
    button.addEventListener("click", () => {{
      decideConsent(button.dataset.consentId || "", button.dataset.consentDecision || "").catch(error => {{
        showError(error, "consentResult");
      }});
    }});
  }});
}}
async function decideConsent(id, decision) {{
  const data = await api(`/api/consent/${{decision}}`, {{method:"POST", headers:{{"Content-Type":"application/json"}}, body:JSON.stringify({{id}})}});
  const resultNode = document.getElementById("consentResult");
  if (decision === "approve" && data.result && data.result.grant && data.result.grant.id) {{
    const grant = data.result.grant;
    resultNode.innerHTML = `承認しました。CLI get の --consent-id に <code>${{esc(grant.id)}}</code> を渡してください。action=${{esc(grant.action || "")}} / key=${{esc(grant.key || "")}}`;
  }} else if (decision === "deny") {{
    resultNode.textContent = "拒否しました。consent tokenは発行されていません。";
  }} else {{
    resultNode.textContent = "";
  }}
  await loadConsentRequests();
  await loadAudit();
}}
async function loadAudit() {{
  const read = ++auditRead;
  const version = editVersion;
  const profile = profileRead;
  const data = await api("/api/audit").catch(error => {{
    // Keep the rejection for callers, but don't replace a newer status in the UI.
    error.staleAudit = read !== auditRead || version !== editVersion || profile !== profileRead;
    throw error;
  }});
  if (read !== auditRead) return;
  const summary = data.summary || {{}};
  const events = data.events || [];
  const byAction = summary.by_action || {{}};
  const rawByKey = summary.raw_access_by_key || {{}};
  document.getElementById("auditSummary").innerHTML = `
    <div>events: <strong>${{esc(summary.events || 0)}}</strong></div>
    <div>raw values included: <strong>${{esc(summary.raw_values_included)}}</strong></div>
    ${{summary.integrity_warning ? `<div class="danger">破損した監査レコードを ${{esc(summary.malformed_records_skipped || 0)}} 件スキップしました。</div>` : ""}}
    <div class="hint">actions: ${{esc(JSON.stringify(byAction))}}</div>
    <div class="hint">raw access by key: ${{esc(JSON.stringify(rawByKey))}}</div>
  `;
  document.getElementById("auditEvents").innerHTML = events.length ? events.map(ev => `<div class="request">
    <div><strong>${{esc(ev.action || "")}}</strong> <span class="key">${{esc(ev.key || "")}}</span></div>
    <div class="hint">${{esc(ev.timestamp || "")}} / ${{esc(ev.actor || "")}} / outcome: ${{esc(ev.outcome || "")}} / raw_returned: ${{esc(ev.raw_returned)}}</div>
  </div>`).join("") : "<p class='muted'>監査イベントなし</p>";
}}
function requiresPlaintextAcknowledgement() {{ return storageProtection === "plain-json" && plaintextAcknowledgedContext !== storageContext; }}
function scheduleSave() {{
  clearTimeout(timer);
  if (requiresPlaintextAcknowledgement()) {{ setState("未保存（保存確認が必要）"); return; }}
  timer = setTimeout(() => save(false).catch(showError), 900);
}}
async function loadProfile(status = "保存済み") {{
  const version = editVersion;
  const read = ++profileRead;
  const data = await api("/api/profile/view", {{method:"POST"}});
  if (version !== editVersion || read !== profileRead) return false;
  const nextContext = String(data.storage_context || "");
  if (storageContext && storageContext !== nextContext) plaintextAcknowledgedContext = "";
  storageContext = nextContext;
  storageProtection = String(data.storage_protection || "plain-json");
  revision = Number.isInteger(data.revision) ? data.revision : 0;
  fields = data.fields || {{}};
  clearTimeout(timer);
  render(); dirty=false; setState(status);
  return true;
}}
async function loadPanels() {{
  await loadConsentRequests(); await loadAudit();
}}
async function load() {{
  const version = editVersion;
  const request = {{version, autosaveDue: reloading?.version === version && reloading.autosaveDue}};
  reloading = request;
  try {{
    if (saving) await saving.catch(() => {{}});
    if (reloading !== request || version !== editVersion || !await loadProfile()) return;
  }} finally {{
    if (reloading === request) {{
      reloading = null;
      // A successful reload clears dirty. A failed reload leaves the edit pending.
      if (request.autosaveDue && dirty && version === editVersion) scheduleSave();
    }}
  }}
  await loadPanels();
}}
async function acknowledgeStorage() {{
  await api("/api/storage/acknowledge", {{method:"POST", headers:{{"Content-Type":"application/json"}}, body:JSON.stringify({{storage_context:storageContext}})}});
  plaintextAcknowledgedContext = storageContext;
}}
async function save(show=true) {{
  if (!show && reloading?.version === editVersion) {{
    reloading.autosaveDue = true;
    return;
  }}
  if (saving || (!show && !dirty)) return;
  saving = saveProfile(show);
  try {{
    if (!await saving) return;
  }} finally {{
    saving = null;
  }}
  await loadPanels();
}}
async function saveProfile(show) {{
  clearTimeout(timer);
  if (show) {{
    if (requiresPlaintextAcknowledgement()) {{
      const ok = window.confirm("保存前の確認: Agent Personal Vaultはalpha版で、既定では保存データを暗号化しません。平文JSONはbackup、cloud sync、snapshot、手動コピーに残る可能性があります。dummy dataか、この端末に保存してよい値だけを保存してください。続行しますか？");
      if (!ok) {{ setState("保存を中止しました"); return; }}
      await acknowledgeStorage();
    }}
  }}
  if (requiresPlaintextAcknowledgement()) {{ setState("未保存（保存確認が必要）"); return; }}
  fields = collect();
  const sentVersion = editVersion;
  profileRead++;
  setState("保存中");
  try {{
    const result = await api("/api/profile", {{method:"POST", headers:{{"Content-Type":"application/json"}}, body:JSON.stringify({{fields, revision, storage_context:storageContext}})}});
    if (!result.ok || !Number.isInteger(result.revision)) throw new Error("保存結果を確認できません");
    revision = result.revision;
  }} catch (err) {{
    plaintextAcknowledgedContext = "";
    throw err;
  }}
  try {{
    // Only reload normalized fields if they still match the submitted edit.
    if (sentVersion === editVersion) {{
      dirty = false;
      const status = show ? "保存しました" : "保存済み";
      setState(status);
      await loadProfile(status);
    }}
  }} finally {{
    if (dirty) scheduleSave();
  }}
  return true;
}}
document.getElementById("save").addEventListener("click", e => {{ e.preventDefault(); save(true).catch(showError); }});
document.getElementById("reload").addEventListener("click", e => {{ e.preventDefault(); load().catch(showError); }});
document.getElementById("mask").addEventListener("click", e => {{ e.preventDefault(); fields=collect(); masked=!masked; render(); }});
form.addEventListener("input", () => {{ fields=collect(); editVersion++; dirty=true; setState("未保存"); updateSide(); scheduleSave(); }});
window.addEventListener("beforeunload", e => {{ if (dirty) {{ e.preventDefault(); e.returnValue=""; }} }});
load().catch(showError);
</script>
</body>
</html>"""


def save_profile_fields(
    path: Path,
    schema_name: str,
    incoming: dict,
    expected_revision: int,
    *,
    return_operation: bool = False,
) -> dict | tuple[dict, AuditOperation]:
    store = load_store(path=path, schema_name=schema_name)
    schema = get_schema(store["schema"])
    if store_revision(store) != expected_revision:
        raise VaultConflictError("vault changed; reload and retry")
    unknown_keys = set(incoming) - set(schema)
    if unknown_keys:
        raise ValueError("fields contain unknown keys")
    for key, value in incoming.items():
        store["fields"][key] = normalize_value(key, str(value))
    operation = begin_audit_operation(
        vault_path=path,
        actor="gui",
        action="profile_save",
        key="*",
        purpose="profile_update",
        source="localhost_gui",
        human_operated=True,
    )
    write_store(store, path)
    operation.committed()
    if return_operation:
        return store, operation
    operation.delivered()
    return store


def profile_view_payload(path: Path, schema_name: str, *, return_operation: bool = False) -> dict | tuple[dict, AuditOperation]:
    store = read_store(path=path, schema_name=schema_name)
    operation = begin_audit_operation(
        vault_path=path,
        actor="gui",
        action="profile_view",
        key="*",
        purpose="profile_update",
        source="localhost_gui",
        human_operated=True,
    )
    operation.committed()
    payload = {
        "fields": store.get("fields", {}),
        "revision": store_revision(store),
        "summary": check_summary(store, path),
    }
    if return_operation:
        return payload, operation
    operation.delivered(raw_returned=True)
    return payload


def storage_protection(path: Path) -> str:
    if not private_file_exists(path):
        return "plain-json"
    return "encrypted" if is_encrypted_payload(read_private_json(path)) else "plain-json"


def storage_context(path: Path, secret: bytes) -> tuple[str, str]:
    protection = storage_protection(path)
    identity = f"{path.absolute()}\0{protection}".encode("utf-8")
    return hmac.new(secret, identity, hashlib.sha256).hexdigest(), protection


def audit_view_payload(path: Path, limit: int = 10) -> dict:
    tail = audit_tail(path, limit=limit)
    events = []
    for event in tail["events"]:
        events.append(
            {
                "timestamp": event.get("timestamp", ""),
                "actor": event.get("actor", ""),
                "action": event.get("action", ""),
                "key": event.get("key", ""),
                "raw_returned": bool(event.get("raw_returned")),
                "outcome": event.get("outcome", ""),
            }
        )
    return {
        "summary": audit_summary(path),
        "events": events,
        "raw_values_included": False,
        "malformed_records_skipped": tail["malformed_records_skipped"],
        "integrity_warning": tail["integrity_warning"],
    }


def _redact_request_target(target: str) -> str:
    parsed = urlparse(target)
    if not parsed.query:
        return target
    query = parse_qs(parsed.query, keep_blank_values=True)
    if "token" not in query:
        return target
    return parsed._replace(query="token=[redacted]").geturl()


class _GuiHTTPServer(ThreadingHTTPServer):
    def __init__(self, server_address: tuple[str, int], handler_class: type[BaseHTTPRequestHandler]) -> None:
        self._request_slots = threading.BoundedSemaphore(GUI_MAX_ACTIVE_REQUESTS)
        super().__init__(server_address, handler_class)

    def process_request(self, request: socket, client_address: tuple[str, int]) -> None:
        if not self._request_slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self._request_slots.release()
            raise

    def process_request_thread(self, request: socket, client_address: tuple[str, int]) -> None:
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._request_slots.release()


class _DeadlineReader(io.RawIOBase):
    def __init__(self, connection: socket, timeout: float) -> None:
        self._connection = connection
        self._timeout = timeout
        self._deadline = time.monotonic() + timeout

    def readable(self) -> bool:
        return True

    def readinto(self, buffer) -> int:
        remaining = self._deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("request read deadline exceeded")
        self._connection.settimeout(remaining)
        try:
            return self._connection.recv_into(buffer)
        finally:
            self._connection.settimeout(self._timeout)


class Handler(BaseHTTPRequestHandler):
    server_version = "AgentPersonalVault/0.1"

    def setup(self) -> None:
        self.timeout = GUI_REQUEST_TIMEOUT_SECONDS
        super().setup()
        # Share one read budget across the request line, headers and body.
        self.rfile.close()
        self.rfile = io.BufferedReader(_DeadlineReader(self.connection, self.timeout))

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        # Python 3.15's base implementation reconstructs the raw request line
        # for colored logs, bypassing the redacted log_message arguments.
        if isinstance(code, HTTPStatus):
            code = code.value
        self.log_message('"%s" %s %s', self.requestline, str(code), str(size))

    def log_message(self, format: str, *args: object) -> None:
        redacted_args = tuple(
            arg if isinstance(arg, (int, float)) else _redact_request_target(str(arg))
            for arg in args
        )
        super().log_message(format, *redacted_args)

    def session_ok(self) -> bool:
        cookie_header = self.headers.get("Cookie", "")
        cookie_names = [part.partition("=")[0].strip() for part in cookie_header.split(";") if "=" in part]
        if cookie_names.count(GUI_SESSION_COOKIE) != 1:
            return False
        if "token" in parse_qs(urlparse(self.path).query, keep_blank_values=True):
            return False
        try:
            cookies = SimpleCookie(cookie_header)
        except CookieError:
            return False
        session = cookies.get(GUI_SESSION_COOKIE)
        if session is None or self.server.monotonic() >= self.server.gui_session_expires_at:
            return False
        return hmac.compare_digest(session.value, self.server.gui_session_token)

    def page_key_ok(self) -> bool:
        # The launch tab identifies the GUI page; the session cookie alone does not.
        values = self.headers.get_all(GUI_PAGE_KEY_HEADER) or []
        if len(values) != 1:
            return False
        return hmac.compare_digest(
            values[0].encode("utf-8", "surrogateescape"),
            self.server.gui_page_key.encode("utf-8"),
        )

    def api_ok(self, *, post: bool = False) -> bool:
        return self.origin_ok(post=post) and self.session_ok() and self.page_key_ok()

    def end_headers(self) -> None:
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "frame-ancestors 'none'")
        super().end_headers()

    def local_host(self) -> str:
        return f"127.0.0.1:{self.server.server_address[1]}"

    def host_ok(self) -> bool:
        return self.headers.get_all("Host") == [self.local_host()]

    def origin_ok(self, *, post: bool = False) -> bool:
        origins = self.headers.get_all("Origin")
        if origins is not None:
            return origins == [f"http://{self.local_host()}"]
        return not post or self.headers.get_all("Sec-Fetch-Site") == ["same-origin"]

    def exchange_bootstrap_token(self, query: str) -> str | None:
        values = parse_qs(query, keep_blank_values=True).get("token", [])
        if len(values) != 1:
            return None
        with self.server.gui_session_lock:
            if self.server.gui_bootstrap_used or self.server.monotonic() >= self.server.gui_bootstrap_expires_at:
                return None
            if not hmac.compare_digest(values[0], self.server.gui_bootstrap_token):
                return None
            self.server.gui_bootstrap_used = True
            self.server.gui_session_expires_at = self.server.monotonic() + GUI_SESSION_TTL_SECONDS
            session_token = self.server.gui_session_token
        cleanup = getattr(self.server, "gui_bootstrap_file_cleanup", None)
        if cleanup is not None:
            cleanup()
        return session_token

    def send_bootstrap_redirect(self, session_token: str) -> None:
        # Continue with a same-origin document navigation instead of an HTTP
        # redirect: a redirect inherits the bootstrap navigation's initiator, so
        # a launch from a local file would not send the SameSite=Strict cookie.
        body = (
            "<!doctype html><html><head><meta charset=\"utf-8\">"
            '<meta name="referrer" content="no-referrer">'
            '<meta http-equiv="refresh" content="0;url=/">'
            "<title>Agent Personal Vault</title></head><body>"
            '<p><a href="/">Continue</a></p>'
            f"<script>sessionStorage.setItem({json.dumps(GUI_PAGE_KEY_STORAGE)}, "
            f"{json.dumps(self.server.gui_page_key)});"
            'location.replace("/");</script>'
            "</body></html>"
        ).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header(
            "Set-Cookie",
            f"{GUI_SESSION_COOKIE}={session_token}; HttpOnly; SameSite=Strict; Path=/; Max-Age={GUI_SESSION_TTL_SECONDS}",
        )
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def current_storage_context(self) -> tuple[str, str]:
        return storage_context(self.server.store_path, self.server.storage_context_secret)

    def send_json(self, status: HTTPStatus, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def send_internal_error(self) -> None:
        self.send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "internal error"})

    def read_json_body(self) -> dict | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0:
                raise ValueError
            if length > MAX_GUI_BODY_BYTES:
                self.send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "request body too large"})
                return None
            raw_body = self.rfile.read(length)
            if len(raw_body) != length:
                raise ValueError
            payload = json.loads(raw_body.decode("utf-8"))
            validate_json_resources(payload)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError, RecursionError):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid json"})
            return None
        if not isinstance(payload, dict):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "json body must be an object"})
            return None
        return payload

    def do_GET(self) -> None:
        if not self.host_ok():
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "forbidden"})
            return
        parsed = urlparse(self.path)
        if parsed.path == "/":
            if parsed.query:
                session_token = self.exchange_bootstrap_token(parsed.query)
                if session_token is None:
                    self.send_response(HTTPStatus.FORBIDDEN)
                    self.end_headers()
                    return
                self.send_bootstrap_redirect(session_token)
                return
            if not self.session_ok():
                self.send_response(HTTPStatus.FORBIDDEN)
                self.end_headers()
                return
            body = page_html(self.server.schema_name, store_path_warnings(self.server.store_path)).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path in {"/api/profile", "/api/consent/requests", "/api/audit"}:
            if not self.api_ok():
                self.send_json(HTTPStatus.FORBIDDEN, {"error": "forbidden"})
                return
        if parsed.path == "/api/profile":
            self.send_json(HTTPStatus.METHOD_NOT_ALLOWED, {"error": "profile view requires an audited POST action"})
            return
        if parsed.path == "/api/consent/requests":
            try:
                payload = {"requests": list_consent_requests(self.server.store_path)}
            except Exception:
                self.send_internal_error()
                return
            self.send_json(HTTPStatus.OK, payload)
            return
        if parsed.path == "/api/audit":
            try:
                payload = audit_view_payload(self.server.store_path)
            except Exception:
                self.send_internal_error()
                return
            self.send_json(HTTPStatus.OK, payload)
            return
        self.send_response(HTTPStatus.NOT_FOUND)
        self.end_headers()

    def do_POST(self) -> None:
        if not self.host_ok() or not self.api_ok(post=True):
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "forbidden"})
            return
        parsed_path = urlparse(self.path).path
        if parsed_path == "/api/profile/view":
            operation: AuditOperation | None = None
            try:
                payload, operation = profile_view_payload(
                    self.server.store_path,
                    self.server.schema_name,
                    return_operation=True,
                )
                context, protection = self.current_storage_context()
                payload["storage_context"] = context
                payload["storage_protection"] = protection
            except Exception:
                if operation is not None:
                    operation.try_outcome_unknown(raw_returned=True)
                self.send_internal_error()
                return
            try:
                self.send_json(HTTPStatus.OK, payload)
            except (BrokenPipeError, ConnectionError, OSError):
                operation.try_outcome_unknown(raw_returned=True)
                return
            operation.try_delivered(raw_returned=True)
            return
        if parsed_path == "/api/storage/acknowledge":
            payload = self.read_json_body()
            if payload is None:
                return
            current_context, _protection = self.current_storage_context()
            if str(payload.get("storage_context") or "") != current_context:
                self.send_json(HTTPStatus.CONFLICT, {"error": "storage context changed; reload and confirm again"})
                return
            self.server.plaintext_acknowledged_context = current_context
            self.send_json(HTTPStatus.OK, {"ok": True})
            return
        if parsed_path in {"/api/consent/approve", "/api/consent/deny"}:
            payload = self.read_json_body()
            if payload is None:
                return
            request_id = str(payload.get("id", ""))
            try:
                result = resolve_consent_request(
                    vault_path=self.server.store_path,
                    request_id=request_id,
                    approve=parsed_path.endswith("/approve"),
                    actor="gui",
                )
            except ConsentError as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            self.send_json(HTTPStatus.OK, {"ok": True, "result": result})
            return
        if parsed_path != "/api/profile":
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return
        payload = self.read_json_body()
        if payload is None:
            return
        incoming = payload.get("fields", {})
        if not isinstance(incoming, dict):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "fields must be an object"})
            return
        expected_revision = payload.get("revision")
        if type(expected_revision) is not int or expected_revision < 0:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "revision must be a non-negative integer"})
            return
        current_context, protection = self.current_storage_context()
        if str(payload.get("storage_context") or "") != current_context:
            self.send_json(HTTPStatus.CONFLICT, {"error": "storage context changed; reload and confirm again"})
            return
        if protection == "plain-json" and self.server.plaintext_acknowledged_context != current_context:
            self.send_json(HTTPStatus.PRECONDITION_REQUIRED, {"error": "plaintext storage acknowledgement required"})
            return
        try:
            store, operation = save_profile_fields(
                self.server.store_path,
                self.server.schema_name,
                incoming,
                expected_revision,
                return_operation=True,
            )
        except (VaultConflictError, FileNotFoundError):
            self.send_json(HTTPStatus.CONFLICT, {"error": "vault changed; reload and retry"})
            return
        except ValueError:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid profile update"})
            return
        except Exception:
            self.send_internal_error()
            return
        try:
            self.send_json(
                HTTPStatus.OK,
                {"ok": True, "revision": store_revision(store), "summary": check_summary(store, self.server.store_path)},
            )
        except (BrokenPipeError, ConnectionError, OSError):
            operation.try_outcome_unknown()
            return
        operation.try_delivered()


def configure_gui_server(
    server: ThreadingHTTPServer,
    path: Path,
    schema_name: str,
    *,
    bootstrap_token: str | None = None,
    session_token: str | None = None,
    monotonic=time.monotonic,
) -> str:
    token = bootstrap_token or secrets.token_urlsafe(24)
    server.gui_bootstrap_token = token  # type: ignore[attr-defined]
    server.gui_bootstrap_used = False  # type: ignore[attr-defined]
    server.gui_bootstrap_expires_at = monotonic() + GUI_BOOTSTRAP_TTL_SECONDS  # type: ignore[attr-defined]
    server.gui_session_token = session_token or secrets.token_urlsafe(32)  # type: ignore[attr-defined]
    server.gui_page_key = secrets.token_urlsafe(32)  # type: ignore[attr-defined]
    server.gui_session_expires_at = 0.0  # type: ignore[attr-defined]
    server.gui_session_lock = threading.Lock()  # type: ignore[attr-defined]
    server.monotonic = monotonic  # type: ignore[attr-defined]
    server.store_path = path  # type: ignore[attr-defined]
    server.schema_name = schema_name  # type: ignore[attr-defined]
    server.storage_context_secret = secrets.token_bytes(32)  # type: ignore[attr-defined]
    server.plaintext_acknowledged_context = None  # type: ignore[attr-defined]
    return token


def run_server(port: int, open_browser: bool, path: Path, schema_name: str) -> None:
    server = _GuiHTTPServer(("127.0.0.1", port), Handler)
    cleanup_browser_file = None
    expiry_timer = None
    try:
        token = configure_gui_server(server, path, schema_name)
        actual_port = server.server_address[1]
        url = f"http://127.0.0.1:{actual_port}/?token={token}"
        load_store(create=True, path=path, schema_name=schema_name)
        print("Agent Personal Vault GUI", flush=True)
        print(f"url: {url}", flush=True)
        print("bind: 127.0.0.1", flush=True)
        print(f"store: {path}", flush=True)
        print("stop: Ctrl-C", flush=True)
        if open_browser:
            temp_dir = Path(tempfile.mkdtemp(prefix="apv-gui-"))
            os.chmod(temp_dir, 0o700)
            bootstrap_file = temp_dir / "open.html"
            file_descriptor = os.open(bootstrap_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(file_descriptor, "w", encoding="utf-8") as handle:
                handle.write(
                    "<!doctype html><html><head>"
                    '<meta name="referrer" content="no-referrer">'
                    f'<meta http-equiv="refresh" content="0;url={html.escape(url, quote=True)}">'
                    "</head><body>"
                    f"<script>location.replace({json.dumps(url)});</script>"
                    "</body></html>"
                )
            os.chmod(bootstrap_file, 0o600)

            def cleanup_browser_file() -> None:
                try:
                    bootstrap_file.unlink(missing_ok=True)
                except OSError:
                    pass
                try:
                    temp_dir.rmdir()
                except OSError:
                    pass

            server.gui_bootstrap_file_cleanup = cleanup_browser_file  # type: ignore[attr-defined]
            threading.Timer(0.2, lambda: webbrowser.open(bootstrap_file.as_uri())).start()
            expiry_timer = threading.Timer(GUI_BOOTSTRAP_TTL_SECONDS, cleanup_browser_file)
            expiry_timer.daemon = True
            expiry_timer.start()
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        if expiry_timer is not None:
            expiry_timer.cancel()
        if cleanup_browser_file is not None:
            cleanup_browser_file()
        server.server_close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local Agent Personal Vault GUI.")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--open", action="store_true")
    parser.add_argument("--store", help="Override vault path.")
    parser.add_argument("--schema", default="job_hunting_profile")
    args = parser.parse_args()
    try:
        path = resolve_store_path(args.store)
    except ValueError as exc:
        parser.error(str(exc))
    run_server(args.port, args.open, path, args.schema)


if __name__ == "__main__":
    main()
