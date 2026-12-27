from __future__ import annotations

import shutil
import subprocess
import unittest

from agent_personal_vault.gui import page_html


@unittest.skipUnless(shutil.which("node"), "JavaScript runtime is unavailable")
class PendingSaveTests(unittest.TestCase):
    def test_edit_during_save_survives_and_uses_new_revision(self) -> None:
        script = page_html("job_hunting_profile").split("<script>", 1)[1].split("</script>", 1)[0]
        harness = r"""
const assert = require("node:assert/strict");
const handlers = {};
const input = {value:""};
const node = {
  style:{}, querySelectorAll: () => [],
  querySelector: selector => selector.includes("NOTES") ? input : null,
  addEventListener: (name, fn) => { handlers[name] = fn; }
};
const document = {getElementById: () => node};
const window = node;
const sessionStorage = {getItem: () => "dummy"};
let timerCallback, release, releaseAudit;
let holdAudit = false;
const setTimeout = fn => { timerCallback = fn; };
const clearTimeout = () => { timerCallback = null; };
const writes = [];
const profile = {fields:{NOTES:""}, revision:1, storage_context:"dummy", storage_protection:"encrypted"};
async function fetch(path, options) {
  let data = {};
  if (path === "/api/profile/view") data = JSON.parse(JSON.stringify(profile));
  if (path === "/api/audit" && holdAudit) {
    holdAudit = false;
    await new Promise(resolve => { releaseAudit = resolve; });
    return {ok:false, status:503, json:async () => ({error:"audit unavailable"})};
  }
  if (path === "/api/profile") {
    const body = JSON.parse(options.body);
    writes.push(body);
    if (writes.length === 1) await new Promise(resolve => { release = resolve; });
    profile.fields = body.fields;
    data = {ok:true, revision:++profile.revision};
  }
  return {ok:true, status:200, json:async () => data};
}
"""
        scenario = r"""
setImmediate(async () => {
  input.value = "first";
  handlers.input();
  const pending = save();
  const duplicate = save();
  input.value = "追記📝";
  handlers.input();
  release();
  await Promise.all([pending, duplicate]);
  assert.equal(fields.NOTES, "追記📝");
  assert.equal(dirty, true);
  assert.equal(writes.length, 1);
  await timerCallback();
  assert.equal(writes[1].revision, 2);
  assert.equal(profile.fields.NOTES, "追記📝");
  assert.equal(dirty, false);

  input.value = "first save while audit is delayed";
  handlers.input();
  holdAudit = true;
  const auditFailure = assert.rejects(save(), /audit unavailable/);
  while (!releaseAudit) await new Promise(resolve => setImmediate(resolve));
  input.value = "監査の応答待ちに追記";
  handlers.input();
  await timerCallback();
  releaseAudit();
  await auditFailure;
  assert.equal(profile.fields.NOTES, "監査の応答待ちに追記");
  assert.equal(dirty, false);
});
"""
        result = subprocess.run(
            ["node", "--unhandled-rejections=strict", "-"], input=harness + script + scenario,
            text=True, capture_output=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
