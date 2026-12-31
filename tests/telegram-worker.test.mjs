import test, { afterEach } from "node:test";
import assert from "node:assert/strict";
import worker, { handleCommand } from "../cloudflare/telegram-worker.mjs";

const originalFetch = globalThis.fetch;
afterEach(() => { globalThis.fetch = originalFetch; });

function mockGitHub(statusText = "BUSINESS_STATUS_MARKER") {
  const calls = [];
  globalThis.fetch = async (input, init = {}) => {
    const url = String(input);
    const method = init.method || "GET";
    calls.push({ url, method, body: init.body });
    if (url.includes("/contents/docs/BUSINESS_STATUS.md")) {
      return new Response(JSON.stringify({
        content: Buffer.from(statusText, "utf8").toString("base64"),
      }), { status: 200, headers: { "content-type": "application/json" } });
    }
    if (url.includes("/actions/workflows/weekly-operations.yml/runs")) {
      return new Response(JSON.stringify({
        workflow_runs: [{
          run_number: 205, status: "completed", conclusion: "success",
          updated_at: "2026-12-29T04:00:00Z",
          html_url: "https://github.com/kastetealeksevs-web/gatisjonaks-studio-bots/actions/runs/205",
        }],
      }), { status: 200, headers: { "content-type": "application/json" } });
    }
    if (url.includes("api.telegram.org")) {
      return new Response(JSON.stringify({ ok: true, result: { message_id: 1 } }), {
        status: 200, headers: { "content-type": "application/json" },
      });
    }
    throw new Error("Unexpected network request: " + url);
  };
  return calls;
}

test("/atskaite reads business status and latest weekly run without GitHub write access", async () => {
  const calls = mockGitHub("BUSINESS_STATUS_MARKER");
  const reply = await handleCommand("/atskaite", { GITHUB_TOKEN: "read-only-token" });
  assert.match(reply, /BUSINESS_STATUS_MARKER/);
  assert.match(reply, /#205/);
  assert.match(reply, /success/);
  assert.ok(calls.every(call => call.method === "GET"));
  assert.equal(calls.some(call => call.url.includes("dispatches")), false);
});

test("/turpinat reports the missing Actions permission and provides the exact workflow link", async () => {
  const calls = [];
  globalThis.fetch = async (...args) => { calls.push(args); throw new Error("Unexpected network request"); };
  const reply = await handleCommand("/turpinat", {});
  assert.match(reply, /Actions: write/);
  assert.match(reply, /actions\/workflows\/continue\.yml/);
  assert.equal(calls.length, 0);
});


test("/dziesma creates and stores a local multilingual campaign without GitHub dispatch", async () => {
  const calls = [];
  globalThis.fetch = async (...args) => { calls.push(args); throw new Error("GitHub must not be called"); };
  let savedKey = "";
  let savedValue = "";
  let savedOptions = null;
  const reply = await handleCommand("/dziesma RISE ABOVE | Rise above the noise", {
    STUDIO_STATE: {
      async put(key, value, options) {
        savedKey = key;
        savedValue = value;
        savedOptions = options;
      },
    },
  });
  const campaign = JSON.parse(savedValue);
  assert.match(savedKey, /^music-campaign:/);
  assert.equal(campaign.song_title, "RISE ABOVE");
  assert.equal(campaign.hook_line, "Rise above the noise");
  assert.equal(campaign.status, "draft");
  assert.equal(campaign.publication_action, "not_performed");
  assert.deepEqual(Object.keys(campaign.captions).sort(), ["en", "lv", "ru"]);
  assert.equal(savedOptions.expirationTtl, 2592000);
  assert.match(reply, /Nekas nav publicēts/);
  assert.equal(calls.length, 0);
});

test("/boti reports one active controller and twelve partial modules", async () => {
  const reply = await handleCommand("/boti", {});
  assert.match(reply, /Telegram Control: darbojas/);
  assert.match(reply, /12 moduļi daļēji/);
  assert.match(reply, /Voice/);
});

test("Worker rejects requests without the Telegram webhook secret", async () => {
  const response = await worker.fetch(new Request("https://worker.test", { method: "POST", body: "{}" }), {
    TELEGRAM_WEBHOOK_SECRET: "expected",
  });
  assert.equal(response.status, 403);
});

test("Worker ignores messages from a chat outside the allowlist", async () => {
  const calls = [];
  globalThis.fetch = async (...args) => { calls.push(args); throw new Error("Should not call external API"); };
  const request = new Request("https://worker.test", {
    method: "POST",
    headers: { "X-Telegram-Bot-Api-Secret-Token": "secret", "content-type": "application/json" },
    body: JSON.stringify({ message: { chat: { id: 999 }, text: "/atskaite" } }),
  });
  const response = await worker.fetch(request, {
    TELEGRAM_WEBHOOK_SECRET: "secret", ALLOWED_CHAT_ID: "123",
  });
  assert.equal(response.status, 200);
  assert.equal(calls.length, 0);
});

test("Authorized Telegram /atskaite sends a read-only report", async () => {
  const calls = mockGitHub("BUSINESS_STATUS_MARKER");
  const request = new Request("https://worker.test", {
    method: "POST",
    headers: { "X-Telegram-Bot-Api-Secret-Token": "secret", "content-type": "application/json" },
    body: JSON.stringify({ message: { chat: { id: 123 }, text: "/atskaite" } }),
  });
  const response = await worker.fetch(request, {
    TELEGRAM_WEBHOOK_SECRET: "secret", ALLOWED_CHAT_ID: "123",
    TELEGRAM_BOT_TOKEN: "telegram-token", GITHUB_TOKEN: "read-only-token",
  });
  assert.equal(response.status, 200);
  const githubCalls = calls.filter(call => call.url.includes("api.github.com"));
  assert.ok(githubCalls.length >= 2);
  assert.ok(githubCalls.every(call => call.method === "GET"));
  const telegramCall = calls.find(call => call.url.includes("api.telegram.org"));
  assert.ok(telegramCall);
  const sent = JSON.parse(telegramCall.body);
  assert.match(sent.text, /BUSINESS_STATUS_MARKER/);
  assert.match(sent.text, /#205/);
});


test("/agent runs a bounded read-only AI decision and never dispatches workflows", async () => {
  const calls = [];
  globalThis.fetch = async (input, init = {}) => {
    const url = String(input);
    const method = init.method || "GET";
    calls.push({ url, method, body: init.body });
    if (url.includes("/actions/runs?per_page=12")) {
      return new Response(JSON.stringify({ workflow_runs: [] }), { status: 200 });
    }
    if (url.includes("/contents/docs/BUSINESS_STATUS.md")) {
      return new Response(JSON.stringify({ content: Buffer.from("verified status").toString("base64") }), { status: 200 });
    }
    if (url.includes("/contents/data/content_queue.json")) {
      return new Response(JSON.stringify({ content: Buffer.from("{\"items\":[]}").toString("base64") }), { status: 200 });
    }
    if (url.includes("/issues/1")) {
      return new Response(JSON.stringify({ title: "Next task", body: "Run tests", state: "open" }), { status: 200 });
    }
    throw new Error("Unexpected request: " + url);
  };
  let used = 0;
  let aiCalls = 0;
  const env = {
    GITHUB_TOKEN: "read-only-token",
    STUDIO_STATE: {
      async get() { return String(used); },
      async put(_key, value) { used = Number(value); },
    },
    AI: {
      async run(model, input) {
        aiCalls += 1;
        assert.match(model, /granite/);
        assert.match(input.messages[1].content, /verified status/);
        return { choices: [{ message: { content: JSON.stringify({
          action: "none", reason: "No safe task is ready",
        }) } }] };
      },
    },
  };
  const reply = await handleCommand("/agent", env);
  assert.match(reply, /AI aģents pārbaudīja Studio/);
  assert.equal(aiCalls, 1);
  assert.equal(used, 1);
  assert.ok(calls.length >= 3);
  assert.ok(calls.every(call => call.method === "GET"));
  assert.equal(calls.some(call => call.url.includes("/dispatches")), false);
});

test("/agent stops safely when its required AI or state binding is missing", async () => {
  await assert.rejects(
    () => handleCommand("/agent", { GITHUB_TOKEN: "read-only-token" }),
    /STUDIO_STATE/,
  );
});

test("/produce mechanic dispatches one safe cloud render when none is active", async () => {
  const calls = [];
  globalThis.fetch = async (input, init = {}) => {
    const url = String(input); const method = init.method || "GET"; calls.push({url,method,body:init.body});
    if (url.includes("/actions/runs?per_page=20")) return new Response(JSON.stringify({workflow_runs:[]}),{status:200});
    if (url.includes("/dispatches")) return new Response(null,{status:204});
    throw new Error("Unexpected request: "+url);
  };
  const writes=[];
  const reply=await handleCommand("/produce mechanic",{
    GITHUB_TOKEN:"token",
    STUDIO_STATE:{async get(){return "0";},async put(k,v,o){writes.push({k,v,o});}}
  });
  assert.match(reply,/renderis palaists/);
  const post=calls.find(x=>x.method==="POST");
  assert.ok(post);
  assert.match(post.url,/cloud-video-factory\.yml\/dispatches/);
  assert.deepEqual(JSON.parse(post.body).inputs,{channel:"mechanic",render_frames:"192"});
  assert.equal(writes.length,1);
});

test("/produce mechanic does not duplicate an active cloud render", async () => {
  let dispatches=0;
  globalThis.fetch=async (input,init={})=>{
    const url=String(input); const method=init.method||"GET";
    if(url.includes("/actions/runs?per_page=20")) return new Response(JSON.stringify({workflow_runs:[{path:".github/workflows/cloud-video-factory.yml",status:"in_progress",run_number:77,html_url:"https://github.com/run/77"}]}),{status:200});
    if(url.includes("/dispatches")) dispatches++;
    throw new Error("Unexpected request: "+url);
  };
  const reply=await handleCommand("/produce mechanic",{
    GITHUB_TOKEN:"token",STUDIO_STATE:{async get(){return "0";},async put(){}}
  });
  assert.match(reply,/jau darbojas/);
  assert.equal(dispatches,0);
});

test("/queue reads the full queue and reports all four channels", async () => {
  const payload={items:[
    {channel:"Gatisjonak Music",status:"script_ready"},
    {channel:"Gatisjonaks Fun",status:"published"},
    {channel:"Gatisjonaks Kid",status:"script_ready"},
    {channel:"Gatisjonaks Mechanic",status:"script_ready"}
  ]};
  globalThis.fetch=async input=>{
    const url=String(input);
    if(url.includes("/contents/data/content_queue.json")) return new Response(JSON.stringify({content:Buffer.from(JSON.stringify(payload)).toString("base64")}),{status:200});
    throw new Error("Unexpected request: "+url);
  };
  const reply=await handleCommand("/queue",{GITHUB_TOKEN:"token"});
  assert.match(reply,/Gatisjonak Music: 1 vienumi/);
  assert.match(reply,/Gatisjonaks Fun: 1 vienumi/);
  assert.match(reply,/Gatisjonaks Kid: 1 vienumi/);
  assert.match(reply,/Gatisjonaks Mechanic: 1 vienumi/);
});
