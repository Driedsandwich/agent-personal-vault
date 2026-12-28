from __future__ import annotations

import shutil
import subprocess
import unittest

from agent_personal_vault.gui import page_html


@unittest.skipUnless(shutil.which("node"), "JavaScript runtime is unavailable")
class ReloadTests(unittest.TestCase):
    def run_scenario(self, scenario: str) -> None:
        script = page_html("job_hunting_profile").split("<script>", 1)[1].split("</script>", 1)[0]
        harness = r"""
const assert = require("node:assert/strict");
const elements = new Map();
const note = {value: ""};
function element(id) {
  if (!elements.has(id)) {
    const handlers = {};
    elements.set(id, {
      style: {},
      querySelectorAll: () => [],
      querySelector: selector => selector === '[data-key="NOTES"]' ? note : null,
      set innerHTML(html) {
        if (id === "form") note.value = html.match(/<textarea data-key="NOTES">(.*?)<\/textarea>/s)[1];
      },
      addEventListener: (event, fn) => { handlers[event] = fn; },
      dispatch: event => handlers[event]({preventDefault() {}})
    });
  }
  return elements.get(id);
}
const document = {getElementById: element};
const window = element("window");
const sessionStorage = {getItem: () => "dummy"};
const profile = {
  fields: {NOTES: "stored"}, revision: 1, storage_context: "dummy", storage_protection: "encrypted"
};
let timerCallback, holdWrite, failRead;
const setTimeout = callback => { timerCallback = callback; return callback; };
const clearTimeout = handle => { if (handle === timerCallback) timerCallback = null; };
const tick = () => new Promise(resolve => setImmediate(resolve));
function edit(value) {
  note.value = value;
  element("form").dispatch("input");
}
function click(id) {
  element(id).dispatch("click");
}
async function runTimer() {
  const callback = timerCallback;
  timerCallback = null;
  if (callback) await callback();
  await tick();
}
async function fetch(path, options) {
  let data = {};
  if (path === "/api/profile/view") {
    if (failRead) {
      failRead = false;
      return {ok: false, status: 503, json: async () => ({error: "profile unavailable"})};
    }
    data = structuredClone(profile);
  }
  if (path === "/api/profile") {
    const body = JSON.parse(options.body);
    if (holdWrite) await holdWrite;
    assert.equal(body.revision, profile.revision);
    profile.fields = body.fields;
    data = {ok: true, revision: ++profile.revision};
  }
  return {ok: true, status: 200, json: async () => data};
}
"""
        result = subprocess.run(
            ["node", "--unhandled-rejections=strict", "-"], input=harness + script + scenario,
            text=True, capture_output=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "scenario complete")

    def test_failed_reload_keeps_a_pending_autosave(self) -> None:
        self.run_scenario(r"""
setImmediate(async () => {
  edit("追記");
  failRead = true;
  click("reload");
  await tick();
  assert.equal(element("state").textContent, "profile unavailable");
  assert.equal(note.value, "追記");
  await runTimer();
  assert.equal(profile.fields.NOTES, "追記");
  console.log("scenario complete");
});
""")

    def test_reload_during_save_discards_the_queued_edit(self) -> None:
        self.run_scenario(r"""
setImmediate(async () => {
  let release;
  holdWrite = new Promise(resolve => { release = resolve; });
  edit("first save");
  click("save");
  edit("discard this edit");
  click("reload");
  await tick();
  release();
  await tick();
  await runTimer();
  assert.equal(profile.fields.NOTES, "first save");
  assert.equal(note.value, "first save");
  console.log("scenario complete");
});
""")
