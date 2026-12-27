// Offline check of what site/assets/errors.js lets out: runs the real file with a fake page and feeds its
// before_send an event shaped like the one posthog-js 1.467 builds. Run: node --test tools/test-errors.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import vm from "node:vm";

const source = readFileSync(new URL("../site/assets/errors.js", import.meta.url), "utf8");

function load(href) {
  let config, script;
  const window = { posthog: { init: (_key, c) => { config = c; }, register() {} } };
  vm.runInNewContext(source, {
    window, URL, URLSearchParams, location: new URL(href),
    document: { createElement: () => (script = {}), head: { appendChild() {} } },
  });
  script.onload();
  return config;
}

function event(href, message, filename = href) {
  return {
    uuid: "u1", event: "$exception", timestamp: new Date(0), $set: { email: "me@example.com" },
    properties: {
      token: "phc_x", distinct_id: "random", $process_person_profile: false, $browser: "Chrome", $browser_version: 140,
      $current_url: href, $pathname: new URL(href).pathname, $referrer: "https://mail.example/?to=me@example.com",
      $session_entry_url: href, $session_entry_referrer: "https://mail.example/?to=me@example.com",
      $raw_user_agent: "UA", $timezone: "Asia/Seoul", $some_future_property: "KIWI7Q",
      $exception_steps: [{ message: "KIWI7Q" }],
      $exception_list: [{
        type: "Error", value: message, extra: "KIWI7Q", mechanism: { type: "generic", handled: false, synthetic: false },
        stacktrace: { type: "raw", frames: [{ filename, function: "copy", in_app: true, lineno: 3, colno: 7, vars: "KIWI7Q" }] },
      }],
    },
  };
}

// Objects from the vm context have other prototypes; compare as JSON.
const send = (href, message, filename) => JSON.parse(JSON.stringify(load(href).before_send(event(href, message, filename))));
const LEAK = /kiwi7q|example\.com|mail\.example|secret|010-1234|whitekiwi/i;

for (const href of [
  "https://heycale.com/i/KIWI7Q",
  "https://heycale.com/i/kiwi7q/",
  "https://heycale.com/i/?c=KIWI7Q",
  "https://heycale.com/i/index.html?c=KIWI7Q#x",
  "https://heycale.com/i/?c=KIWI7Q&email=me%40example.com&t=secret#k=secret",
]) {
  test(`invite address ${href}`, () => {
    const out = send(href, `bad ${href} KIWI7Q kiwi7q me@example.com cale://code/KIWI7Q /i/KIWI7Q ?c=KIWI7Q 010-1234-5678`);
    assert.doesNotMatch(JSON.stringify(out), LEAK);
    assert.equal(out.properties.$current_url, "https://heycale.com/i/");
    assert.equal(out.properties.$pathname, "/i/");
    assert.equal(out.properties.$exception_list[0].stacktrace.frames[0].filename, "https://heycale.com/i/");
  });
}

test("only allowlisted fields leave", () => {
  const out = send("https://heycale.com/support/?q=secret#faq", "x is not a function");
  assert.deepEqual(Object.keys(out).sort(), ["event", "properties", "timestamp", "uuid"]);
  assert.deepEqual(Object.keys(out.properties).sort(), ["$browser", "$browser_version", "$current_url", "$exception_list",
    "$geoip_disable", "$host", "$pathname", "$process_person_profile", "distinct_id", "token"]);
  assert.deepEqual(Object.keys(out.properties.$exception_list[0]).sort(), ["mechanism", "stacktrace", "type", "value"]);
});

test("errors stay useful", () => {
  const out = send("https://heycale.com/support/", "Cannot read properties of null (reading 'classList')", "https://heycale.com/assets/site.js?v=2");
  const [e] = out.properties.$exception_list;
  assert.equal(e.value, "Cannot read properties of null (reading 'classList')");
  assert.deepEqual(e.stacktrace.frames[0], { platform: "web:javascript", filename: "https://heycale.com/assets/site.js",
    function: "copy", in_app: true, lineno: 3, colno: 7 });
  assert.equal(out.properties.$current_url, "https://heycale.com/support/");
});

test("other addresses lose their path", () => {
  const frame = (f) => send("https://heycale.com/", "x", f).properties.$exception_list[0].stacktrace.frames[0].filename;
  assert.equal(frame("https://other.test/u/secret?x=1"), "https://other.test");
  assert.equal(frame("file:///Users/whitekiwi/x.js"), "file://[removed]");
  assert.equal(frame("https://heycale.com/unknown/secret"), "https://heycale.com/[other]");
  assert.equal(frame("me@example.com"), "<anonymous>");
});

test("anything but an exception, or one that can't be cleaned, is dropped", () => {
  const { before_send } = load("https://heycale.com/i/?c=KIWI7Q");
  assert.equal(before_send({ event: "$pageview", properties: {} }), null);
  assert.equal(before_send({ event: "$exception", properties: {} }), null);
  assert.equal(before_send(null), null);
});
