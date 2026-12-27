const OWNER = "kastetealeksevs-web";
const REPO = "gatisjonaks-studio-bots";
const API = "https://api.github.com";

async function tg(token, method, body) {
  const r = await fetch(`https://api.telegram.org/bot${token}/${method}`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body)
  });
  const data = await r.json();
  if (!data.ok) throw new Error(data.description || "Telegram API error");
  return data.result;
}

async function github(env, path, method = "GET", body) {
  const r = await fetch(API + path, {
    method,
    headers: {
      "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
      "Accept": "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "Gatisjonaks-Studio-Bot"
    },
    ...(body ? { body: JSON.stringify(body) } : {})
  });
  const data = r.status === 204 ? null : await r.json();
  if (!r.ok) throw new Error(data?.message || `GitHub API ${r.status}`);
  return data;
}

async function handleCommand(text, env) {
  const command = text.trim().split(/\s+/)[0].split("@")[0].toLowerCase();
  if (["/start", "/help"].includes(command)) {
    return "Gatisjonaks Studio vadība 🎵\n/status - pēdējās pārbaudes\n/boti - visu 13 moduļu statuss\n/dziesma Nosaukums | spēcīgākā rinda - izveidot dziesmas kampaņas komplektu\n/kanali - mūsu četri kanāli\n/turpinat - palaist nākamo drošo darba ciklu\n/palidziba - komandas";
  }
  if (command === "/status") {
    const data = await github(env, `/repos/${OWNER}/${REPO}/actions/runs?per_page=8`);
    const runs = data.workflow_runs || [];
    if (!runs.length) return "Vēl nav GitHub Actions izpildes.";
    return "Pēdējās pārbaudes:\n" + runs.map(x =>
      `• ${x.name}: ${x.conclusion || x.status} (${new Date(x.updated_at).toLocaleString("en-IE", { timeZone: "Europe/Dublin" })})`
    ).join("\n");
  }
  if (command === "/atskaite") {\n    await github(env, `/repos/${OWNER}/${REPO}/actions/workflows/weekly-operations.yml/dispatches`, "POST", { ref: "main" });\n    return "Nedēļas biznesa atskaite palaista. 📊 Rezultāts būs GitHub Actions artefaktos: weekly-operations-brief.";\n  }\n  if (command === "/boti") {\n    return "BOTU KOMANDA: 13 moduļi\\n\\n✅ Darbojas: Telegram Control Bot (komandas un webhook).\\n🟡 Daļēji: Studio Manager, Views, Content, Video QA, Voice, Analytics, Quality.\\n⚪ Vēl jāuzbūvē: Growth, Trend, Competitor, Publishing un Monetization.\\n\\nPiezīme: daļēji nozīmē, ka ir tikai daļa funkciju. Visi 13 vēl nav autonomi.";\n  }\n  if (command === "/kanali") {
    return "Mūsu kanāli:\n• Gatisjonak Music\n• Gatisjonaks Fun\n• Gatisjonaks Kid\n• Gatisjonaks Mechanic";
  }
  if (command === "/dziesma") {
    const raw = text.trim().slice(command.length).trim();
    const parts = raw.split("|").map(x => x.trim());
    const title = parts[0] || "";
    const hook = parts.slice(1).join(" | ").slice(0, 300);
    if (!title) return "Lieto šādi:\n/dziesma Dziesmas nosaukums | spēcīgākā dziesmas rinda";
    await github(env, `/repos/${OWNER}/${REPO}/actions/workflows/music-campaign.yml/dispatches`, "POST", {
      ref: "main",
      inputs: { song_title: title.slice(0, 120), hook_line: hook }
    });
    return `Pieņemts! 🎵 Sagatavoju kampaņas komplektu dziesmai: ${title.slice(0, 120)}. Kad GitHub pabeigs darbu, rezultāts būs repo mapē output/music_campaign.md. Šobrīd tiek ģenerēts kampaņas teksts, nevis video.`;
  }
  if (["/turpinat", "/turpināt"].includes(command)) {
    await github(env, `/repos/${OWNER}/${REPO}/actions/workflows/continue.yml/dispatches`, "POST", { ref: "main" });
    return "Komanda pieņemta. GitHub palaida darba ciklu. Ziņošu par rezultātu, ja paziņojumu kanāls ir konfigurēts.";
  }
  return "Neatpazīta komanda. Raksti /help.";
}

export default {
  async fetch(request, env) {
    if (request.method !== "POST") return new Response("Gatisjonaks Studio bot is online.");
    const secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token");
    if (!secret || secret !== env.TELEGRAM_WEBHOOK_SECRET) return new Response("Forbidden", { status: 403 });
    try {
      const update = await request.json();
      const msg = update.message;
      if (!msg?.text || !msg.chat?.id) return new Response("OK");
      const chatId = String(msg.chat.id);
      if (!env.ALLOWED_CHAT_ID || chatId !== env.ALLOWED_CHAT_ID) return new Response("OK");
      let reply;
      try {
        reply = await handleCommand(msg.text, env);
      } catch (e) {
        reply = `Kļūda: ${String(e.message || e).slice(0, 700)}\nMums jāiejaucas.`;
      }
      await tg(env.TELEGRAM_BOT_TOKEN, "sendMessage", { chat_id: msg.chat.id, text: reply });
      return new Response("OK");
    } catch {
      return new Response("Bad request", { status: 400 });
    }
  }
};