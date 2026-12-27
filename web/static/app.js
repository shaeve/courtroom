// The page: which view is shown, talking to the server, and what this browser remembers.
import { KINDS, el, message, replace, result, short, stages, statement, topicText } from "./render.js";

const $ = (id) => document.getElementById(id);
const MAX_TOPIC = 2000;
const POLL = 2000, SLOW = 5 * 60 * 1000;

// ---- What this browser remembers. The key goes when the tab closes; the list of debates stays.
function read(store, name, empty) {
  try { return JSON.parse(store().getItem(name)) ?? empty; } catch { return empty; }
}
function write(store, name, value) {
  try { value === null ? store().removeItem(name) : store().setItem(name, JSON.stringify(value)); return true; } catch { return false; }
}
// Even naming the storage fails in a browser that blocks it, so it is only named inside the try above.
const tab = () => sessionStorage, browser = () => localStorage;
const session = { get: (n, e) => read(tab, n, e), set: (n, v) => write(tab, n, v) };
const saved = {
  all: () => read(browser, "debates", []),
  add: (d) => write(browser, "debates", [d, ...saved.all().filter((x) => x.id !== d.id)].slice(0, 50)),
  remove: (id) => write(browser, "debates", saved.all().filter((x) => x.id !== id)),
};

// ---- The server
class Problem extends Error { constructor(text, status) { super(text); this.status = status; } }
async function api(path, body, seconds = 30) {
  let reply, data;
  try {
    reply = await fetch(path, { signal: AbortSignal.timeout?.(seconds * 1000),
      ...(body && { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) }) });
    data = await reply.json().catch((e) => { if (reply.ok || e.name === "TimeoutError") throw e; return {}; });
  } catch (e) {
    throw new Problem(e.name === "TimeoutError" ? "The site is taking too long to answer. Please try again in a minute."
      : "Can't reach the site. Check your connection and try again.", 0);
  }
  if (!reply.ok) throw new Problem(data.message || "Something went wrong on the site. Please try again.", reply.status);
  return data;
}

// ---- Views
let view = 0; // goes up with every change of view, so late answers for an old view are ignored
let wake = null; // asks a live view to look again now

function show(page, title, ...content) {
  document.title = title ? `${title} - Courtroom` : "Courtroom";
  document.querySelectorAll("nav a").forEach((a) => (a.dataset.page === page ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
  replace($("view"), ...content);
}
// Says so if the site needs a moment, so that a click never seems to do nothing.
async function patiently(page, mine, asked) {
  const timer = setTimeout(() => { if (mine === view) show(page, "Loading", el("p", { class: "note", role: "status" }, "Loading. This can take a few seconds.")); }, 300);
  try { return await asked; } finally { clearTimeout(timer); }
}
const announce = (text) => { $("announce").textContent = text; };

async function route(moveFocus) {
  const mine = ++view;
  wake = null;
  const [, kind, id] = location.pathname.split("/");
  const page = { "#saved": savedPage, "#settings": settingsPage, "#guide": guidePage, "#about": guidePage }[location.hash];
  if (kind === "d" && id && !page) await debatePage(id, mine);
  else if (kind === "e" && id && !page) await examplePage(id, mine);
  else await (page || startPage)(mine);
  if (mine !== view) return;
  if (moveFocus) { $("view").focus({ preventScroll: true }); scrollTo(0, 0); }
  updateBar();
}
function open(address) { history.pushState(null, "", address); route(true); }

function choice(label, options, chosen, onchange) {
  const buttons = options.map(([value, name]) => el("button", {
    type: "button", class: "chip", "aria-pressed": String(value === chosen),
    onclick: () => { buttons.forEach((b, i) => b.setAttribute("aria-pressed", String(options[i][0] === value))); onchange(value); },
  }, name));
  return el("div", { class: "row", role: "group", "aria-label": label }, buttons);
}

async function whileBusy(button, text, work) {
  const before = button.textContent;
  button.disabled = true;
  button.textContent = text;
  try { await work(); } finally { button.disabled = false; button.textContent = before; }
}

let starting = false; // a trial was asked for, and the site has not answered yet
let notStarted = ""; // why it could not start, if the visitor was elsewhere when the answer came
const onStartPage = () => location.pathname === "/" && !location.hash;

async function startPage(mine) {
  const again = session.get("again", null) || {};
  let mode = again.mode || "both";
  const topic = el("textarea", { class: "field", rows: "3", required: true, placeholder: "A claim, a decision or a question. You can also paste a longer text, such as a post." });
  topic.value = again.topic || "";
  const keep = () => session.set("again", { topic: topic.value, mode }); // a visit to Settings must not lose it
  const size = () => [...topic.value.trim()].length;
  const count = el("p", { class: "note", id: "size" });
  const measure = () => {
    count.textContent = `${size().toLocaleString("en")} of ${MAX_TOPIC.toLocaleString("en")} characters`;
    count.classList.toggle("over", size() > MAX_TOPIC);
  };
  topic.setAttribute("aria-describedby", "size");
  topic.addEventListener("input", () => { keep(); measure(); });
  measure();
  const answer = el("div");
  const button = el("button", { class: "go" }, "Start the trial");
  const ai = session.get("ai", null);
  if (starting) { button.disabled = true; button.textContent = "Starting"; }
  if (notStarted) { answer.append(message(notStarted)); notStarted = ""; }
  const submit = (event) => {
    event.preventDefault();
    if (starting) return;
    whileBusy(button, "Starting", async () => {
      answer.replaceChildren();
      const words = topic.value.trim();
      if (!words) { answer.replaceChildren(message("Write a topic first.")); topic.focus(); return; }
      if (size() > MAX_TOPIC) { answer.replaceChildren(message(`Your text is ${(size() - MAX_TOPIC).toLocaleString("en")} characters too long.`)); topic.focus(); return; }
      starting = true;
      try {
        const { id } = await api("/api/debates", { topic: words, mode, ...(ai && { ai }) }, 60);
        session.set("again", null);
        saved.add({ id, topic: words, started: Date.now(), running: true });
        starting = false;
        if (mine === view || onStartPage()) open(`/d/${id}`); else updateBar(); // somebody who went elsewhere is not pulled away
      } catch (problem) {
        starting = false;
        if (mine === view) answer.replaceChildren(message(problem.message));
        else { notStarted = problem.message; if (onStartPage()) route(false); else updateBar(); }
      }
      updateStatus();
    });
  };
  const examples = el("div");
  show("new", "",
    el("form", { class: "ask", onsubmit: submit, novalidate: true },
      el("h1", {}, "What should go on trial?"),
      el("label", {}, "Topic", topic),
      count,
      choice("Type of trial", [["both", "Full trial"], ["pros", "Pros only"], ["cons", "Cons only"]], mode, (m) => { mode = m; keep(); }),
      el("div", { class: "row" }, button),
      answer,
      el("p", { class: "note" }, "AI: ", ai ? `your own key, ${ai.model}` : "the site's free model", ". ", el("a", { href: "/#settings" }, "Change")),
      el("p", { class: "note" }, "Your topic is sent to outside AI and search services, which may store it or use it to improve their products. Don't enter private information. Anyone with a trial's link can read it."),
      el("p", { class: "note" }, "New here? ", el("a", { href: "/#guide" }, "Read the guide"))),
    examples);
  const found = await api("/api/examples").catch(() => []);
  if (mine === view && found.length) {
    examples.append(el("h2", {}, "Read an example"), el("div", { class: "grid" }, found.map((e) => el("div", { class: "card" },
      el("h3", {}, short(e.topic)), el("p", {}, KINDS[e.kind] || ""), el("a", { class: "go", href: `/e/${e.id}` }, "Read trial")))));
  }
}

function startAgain(debate) {
  return el("button", { type: "button", class: "go", onclick: () => { session.set("again", { topic: debate.topic, mode: debate.mode }); open("/"); } }, "Start again");
}

function showResult(debate, page) {
  const copy = el("button", { type: "button", class: "chip", onclick: async () => {
    try { await navigator.clipboard.writeText(location.href); copy.textContent = "Link copied"; announce("Link copied"); } catch { copy.textContent = "Copy it from the address bar"; }
  } }, "Copy link");
  const actions = [copy, page !== "example" && el("a", { class: "chip", href: `/api/debates/${debate.id}/report.md`, download: "trial-report.md" }, "Download")];
  show(page === "example" ? "new" : "saved", short(debate.topic), result(debate, actions));
}

async function examplePage(id, mine) {
  try {
    const debate = await patiently("new", mine, api(`/api/examples/${encodeURIComponent(id)}`));
    if (mine === view) showResult(debate, "example");
  } catch (problem) { if (mine === view) show("new", "Not found", message(problem.message)); }
}

async function debatePage(id, mine) {
  let last = "", first = true, connected = true;
  let live = null; // the parts of a running or waiting trial that change; the rest stays, with what the reader opened in it
  const lost = el("div");
  const look = async () => {
    let debate;
    const asked = api(`/api/debates/${encodeURIComponent(id)}`);
    try { debate = await (first ? patiently("saved", mine, asked) : asked); } catch (problem) {
      if (mine !== view) return true;
      if (problem.status === 404) {
        saved.remove(id);
        show("saved", "Not found", el("div", { class: "ask" }, el("h1", {}, "Trial not found"), message(problem.message), el("a", { href: "/" }, "Start a new trial")));
        return true;
      }
      connected = false;
      if (first) show("saved", "Reconnecting", lost);
      if (!lost.firstChild) lost.replaceChildren(message("Reconnecting. The trial goes on without this page.", "good"));
      return false;
    }
    if (mine !== view) return true;
    if (!connected) { connected = true; lost.replaceChildren(); }
    first = false;
    if (debate.status === "waiting") {
      const now = `waiting ${debate.place}`;
      if (now !== last) {
        const where = debate.place ? `You are number ${debate.place} in line` : "Your trial is waiting in line";
        if (last) announce(where);
        last = now;
        if (live?.status !== "waiting") {
          live = { status: "waiting", line: el("div") };
          show("saved", short(debate.topic), el("div", { class: "ask" }, topicText("h1", debate.topic), live.line, lost,
            el("p", { class: "note" }, "Your trial starts by itself when it is your turn. You can close this page: this link will still show the result.")));
        }
        live.line.replaceChildren(message(`${where}.`, "good"));
      }
      return false;
    }
    if (debate.status !== "running") {
      const mineToo = saved.all().find((d) => d.id === id);
      if (mineToo?.running) saved.add({ ...mineToo, running: false });
      if (last) announce(debate.status === "done" ? "The trial is finished." : "The trial stopped.");
      if (debate.status === "done") showResult(debate, "own");
      else {
        const why = debate.status === "interrupted" ? "The site restarted before this trial was finished, so it was interrupted." : debate.message;
        show("saved", short(debate.topic), el("div", { class: "ask" }, topicText("h1", debate.topic), message(why), el("div", {}, startAgain(debate))));
      }
      updateStatus();
      updateBar();
      return true;
    }
    const slow = Date.now() / 1000 - debate.created > SLOW / 1000;
    const now = JSON.stringify([debate.steps, slow]);
    if (now !== last) {
      const latest = debate.steps.at(-1);
      if (last && latest) announce(`${debate.steps.length} steps done`);
      last = now;
      if (live?.status !== "running") {
        live = { status: "running", steps: el("div"), slow: el("div") };
        show("saved", short(debate.topic), topicText("h1", debate.topic), live.steps, lost, live.slow,
          el("p", { class: "note" }, "This usually takes a few minutes. You can close this page: this link will still show the result."));
      }
      replace(live.steps, statement(debate.topic, new Map(debate.steps).get("framed")), stages(debate));
      replace(live.slow, slow && message("Still working. Free AI services are sometimes slow. A trial is stopped after 10 minutes.", "good"));
    }
    return false;
  };
  if (await look()) return;
  (async () => {
    for (;;) {
      await new Promise((go) => { const timer = setTimeout(go, POLL); wake = () => { clearTimeout(timer); go(); }; });
      try { if (mine !== view || await look()) return; } catch (e) { console.error(e); } // the trial goes on, so asking does too
    }
  })();
}

async function savedPage() {
  const debates = saved.all();
  const row = (d) => el("div", { class: "card" }, el("h3", {}, short(d.topic)), el("p", {}, new Date(d.started).toLocaleString()),
    el("a", { class: "go", href: `/d/${d.id}` }, "Open"),
    el("button", { type: "button", class: "chip", "aria-label": `Remove from this list: ${short(d.topic)}`, onclick: () => { saved.remove(d.id); route(true); } }, "Remove from this list"));
  show("saved", "Saved trials", el("h1", {}, "Saved trials"),
    el("p", { class: "note" }, "Trials started in this browser. The site deletes every trial after 30 days, so download the ones you want to keep."),
    debates.length ? el("div", { class: "grid" }, debates.map(row)) : el("p", {}, "Nothing here yet. ", el("a", { href: "/" }, "Start a trial")));
}

const AGENTS = [["pro", "PRO researcher"], ["con", "CON researcher"], ["judge", "Judge"], ["moderator", "Moderator"]];

async function settingsPage(mine) {
  let sources;
  try { sources = await patiently("settings", mine, api("/api/sources")); } catch (problem) { if (mine === view) show("settings", "Settings", message(problem.message)); return; }
  if (mine !== view) return;
  let ai = session.get("ai", null);
  let chosen = ai?.source || "";
  let answerFormat = ai?.answer_format || null;
  const own = el("form", { class: "ask", novalidate: true, onsubmit: (e) => { e.preventDefault(); use(); } });
  const answer = el("div");
  let fields;

  const current = () => {
    const roles = Object.fromEntries(AGENTS.map(([role]) => [role, fields[role].value.trim()]).filter(([, m]) => m));
    return { source: chosen, model: fields.model.value.trim(), key: fields.key.value.trim(), roles, answer_format: answerFormat };
  };
  const complete = (now) => {
    if (now.model && now.key) return true;
    answer.replaceChildren(message(now.model ? "Enter your API key." : "Enter a model name."));
    (now.model ? fields.key : fields.model).focus();
    return false;
  };
  const use = (text = "Saved for this tab. Your next trial uses this AI.") => {
    const now = current();
    if (!complete(now)) return;
    if (!session.set("ai", now)) { answer.replaceChildren(message("Your browser blocks storage for this site, so your own AI can't be used here.")); return; }
    ai = now;
    answer.replaceChildren(message(text, "good"));
    updateStatus();
  };
  const sameAi = (a, b) => ["source", "model", "key"].every((part) => a[part] === b[part]);
  const test = (button) => whileBusy(button, "Testing, this can take a few minutes", async () => {
    const now = current();
    if (!complete(now)) return;
    answer.replaceChildren();
    try {
      const { ok, answer_format, errors } = await api("/api/check", { ai: { ...now, roles: {}, answer_format: null } }, 300);
      if (mine !== view || !sameAi(current(), now)) return; // left or changed while we waited: the key may be forgotten by now
      answerFormat = answer_format;
      if (ok) use("It works, and it is saved for this tab. Your next trial uses this AI.");
      else answer.replaceChildren(el("div", { class: "stack" }, message("This model can't run a trial. It must be able to use tools and fill in forms."), errors.map((e) => el("p", { class: "note" }, e))));
    } catch (problem) { if (mine === view && sameAi(current(), now)) answer.replaceChildren(message(problem.message)); }
  });

  const forget = () => {
    session.set("ai", null);
    ai = null;
    draw();
    answer.replaceChildren(message("Your key is deleted from this browser. Trials use the site's free AI again.", "good"));
    updateStatus();
  };
  const draw = () => {
    const source = sources.find((s) => s.id === chosen);
    answer.replaceChildren();
    if (!source) {
      own.replaceChildren(el("p", {}, "The site's own free models are used. No key is needed, but only a limited number of trials a day are possible."));
      return;
    }
    const keep = ai?.source === chosen ? ai : { model: source.suggested[0] || "", key: "", roles: {} };
    const input = (value, more = {}) => el("input", { class: "field", autocomplete: "off", autocapitalize: "off", spellcheck: "false", value, ...more });
    const changed = () => { answerFormat = null; };
    fields = { model: input(keep.model, { list: "models", oninput: changed }), key: input(keep.key, { type: "password" }) };
    for (const [role] of AGENTS) fields[role] = input(keep.roles[role] || "", { placeholder: "Same as above", list: "models" });
    const tester = el("button", { type: "button", class: "chip", onclick: () => test(tester) }, "Test connection");
    replace(own,
      !source.tested && message(`${source.label} has not been tried with a real key yet. Test the connection first.`, "good"),
      el("label", {}, "Model", fields.model), el("datalist", { id: "models" }, source.suggested.map((m) => el("option", { value: m }))),
      el("label", {}, `${source.label} API key`, fields.key),
      el("p", { class: "note" }, el("a", { href: source.key_url, target: "_blank", rel: "noopener noreferrer" }, "Get a key"), " from the service. It may charge you: a trial can use up to 34 AI calls."),
      el("h2", {}, "A different model for each agent (optional)"),
      el("div", { class: "agents" }, AGENTS.map(([role, name]) => el("label", {}, name, fields[role]))),
      el("div", { class: "row" }, el("button", { class: "go" }, "Use this AI"), tester,
        el("button", { type: "button", class: "chip", onclick: forget }, "Forget my key")),
      el("p", { class: "note" }, "The test makes up to 6 calls on your key and checks the main model only. Your key stays in this browser tab and is sent only for a test or your own trials. The site never saves it. On a shared computer, press Forget my key when you are done: a browser can bring back a closed tab."));
  };
  draw();
  show("settings", "Settings", el("div", { class: "ask" }, el("h1", {}, "Choose the AI"),
    el("p", {}, "The site works without any setup, on a free model. Use your own key to pick another."),
    choice("AI source", [["", "Site default, free"], ...sources.map((s) => [s.id, s.label])], chosen, (id) => {
      chosen = id;
      answerFormat = ai?.source === id ? ai.answer_format : null;
      if (!id) { session.set("ai", null); ai = null; updateStatus(); }
      draw();
    }), own, answer));
}

async function guidePage() {
  const steps = (...items) => el("ol", {}, items.map((t) => el("li", {}, t)));
  const terms = (...items) => el("ul", {}, items.map(([name, text]) => el("li", {}, el("b", {}, `${name}: `), text)));
  const plain = (...items) => el("ul", {}, items.map((t) => el("li", {}, t)));
  show("guide", "Guide", el("div", { class: "ask" }, el("h1", {}, "How to use Courtroom"),
    el("p", {}, "Courtroom puts a claim, a decision or a question on trial. Two AI researchers argue opposite sides with evidence from the web, and an AI judge rules on every point."),
    el("h2", {}, "Start a trial"),
    steps(
      "Open New and write your topic in one or two sentences, or paste a longer text of up to 2,000 characters, such as a social media post. In a long text, say clearly what you want judged.",
      "Choose Full trial for both sides and a judge. Pros only and Cons only give you one side's list, without a judge.",
      "Press Start the trial. It usually takes a few minutes. Three trials can run at once. If they do, yours waits in line, shows its place and starts by itself.",
      "You can close the page. The trial goes on, and you find it under Saved in the same browser."),
    el("h2", {}, "What to ask"),
    terms(
      ["A claim", "\u201cRs 2,000 notes are still legal tender in India\u201d"],
      ["A decision", "\u201cShould I learn Python before JavaScript?\u201d"],
      ["An open question", "\u201cIs remote work better for new graduates?\u201d"]),
    el("p", {}, "Say exactly what you mean, with names, places and dates. \u201cIs this true?\u201d alone gives the researchers nothing to look for."),
    el("h2", {}, "What happens in a trial"),
    steps(
      "The topic is turned into one clear statement. If it differs from your words, the page shows it as Statement on trial. The verdict is about that statement, so check that it is what you meant.",
      "For a claim, the site looks for published fact-checks and gives them to both sides and the judge.",
      "PRO and CON each search the web, read pages and list their best points.",
      "Each side answers the other.",
      "The judge rules on every point and gives a verdict."),
    el("h2", {}, "Read the verdict"),
    terms(
      ["Rating", "claims are rated True, Mostly true, Mixed, Mostly false, False or Unverifiable. Unverifiable means that the evidence found was not enough to decide."],
      ["Stronger case", "decisions and questions have no true or false, so the judge says which side argued better."],
      ["Percentage", "the judge's confidence in its own verdict. It is not the chance that the verdict is right, and it is often too high."],
      ["Number of 10", "how strong the researcher thinks its own point is."],
      ["Stands, Weakened or Refuted", "the judge's ruling on that point after both sides have answered."]),
    el("h2", {}, "What the source labels mean"),
    terms(
      ["Supports this", "the page was read, and the passage shown was found on it word for word. An AI judged that it fits the point."],
      ["Related page", "the page is about something similar, but does not prove the point."],
      ["Page read, not checked", "the page was opened, but the check for this link did not work."],
      ["Search result only", "the page was not read, for example because it could not be opened."],
      ["From the pasted text", "the sentence is in the text that was put on trial, word for word. Nobody checked whether it is true. A pasted claim is never quoted as support for itself."],
      ["No supporting source", "nothing backs this point, so treat it as an opinion."]),
    el("h2", {}, "Use your own AI"),
    el("p", {}, "The site works for free without any setup, but only a limited number of free trials a day are possible. To go on after that, or to choose the AI yourself:"),
    steps(
      "Open Settings and choose an AI source.",
      "Choose a model, and paste an API key from that service. The link there shows where to get one.",
      "Press Test connection, then Use this AI. You can also give PRO, CON and the judge different models."),
    el("p", {}, "The key stays in your browser tab and goes when you close it, but most browsers can bring back a closed tab. On a shared computer, press Forget my key in Settings when you are done. The service may charge you for its use."),
    el("h2", {}, "What it can't do"),
    plain(
      "It can be wrong. The result is a summary of the evidence found, not proof. It is not a real court, and its verdict has no legal meaning.",
      "It has only had a small test: ten claims with known answers, on one AI model. Eight verdicts were right, two were unsure and none was wrong. Most of those claims had already been fact-checked, so brand-new rumours are harder.",
      "It can't open posts behind a login, such as Instagram, and it can't check pictures or videos. Paste the text instead.",
      "Don't rely on it for medical, legal or money decisions."),
    el("h2", {}, "Using it fairly"),
    plain(
      "Don't use it to harass, accuse or judge private people.",
      "Use it lawfully and by the rules of the services behind it: the AI service, and Tavily for search.",
      "Before you share a verdict, open its sources and check them."),
    el("h2", {}, "Your data"),
    el("p", {}, "Topics go to outside AI and search services, which may store them or use them to improve their products. Don't enter private information. Trials are deleted after 30 days, so download the ones you want to keep. Anyone with a trial's link can read it. There are no trackers.")));
}

// ---- The top corner and the bar for a running debate
async function updateStatus() {
  const box = $("status");
  const set = (big, small) => { box.replaceChildren(el("b", {}, big), el("span", {}, small)); box.hidden = false; };
  if (session.get("ai", null)) return set("Your own AI", "no daily limit here");
  try {
    const s = await api("/api/status");
    const at = new Date(s.resets_at).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
    if (session.get("ai", null)) return; // changed while we waited
    if (s.busy) set("All places are taken", s.waiting ? `${s.waiting} waiting in line` : "new trials wait in line");
    else if (!s.open && s.one_sided) set("Only Pros or Cons left", `full trials are back at ${at}`);
    else if (!s.open) set("Free trials used up", `back at ${at}`);
    else set("Free trials: open", `resets at ${at}`);
  } catch { box.hidden = true; }
}

const runningDebate = () => saved.all().find((d) => d.running && Date.now() - d.started < 60 * 60 * 1000);

// The debate may end while another view is open.
async function checkRunning() {
  const running = runningDebate();
  if (!running || $("bar").hidden) return;
  const debate = await api(`/api/debates/${running.id}`).catch(() => null);
  if (!debate || ["waiting", "running"].includes(debate.status)) return;
  saved.add({ ...running, running: false });
  $("bar").replaceChildren(el("div", {}, el("b", {}, short(running.topic)), debate.status === "done" ? "Your trial is finished" : "Your trial stopped"),
    el("a", { class: "chip", href: `/d/${running.id}` }, "Open"));
  announce("Your trial has ended.");
  updateStatus();
}

function updateBar() {
  const bar = $("bar");
  if (notStarted) {
    bar.hidden = false;
    bar.replaceChildren(el("div", {}, el("b", {}, "Your trial did not start"), notStarted), el("a", { class: "chip", href: "/" }, "Try again"));
    announce("Your trial did not start.");
    return;
  }
  const running = runningDebate();
  bar.hidden = !running || location.pathname === `/d/${running.id}` && !location.hash;
  if (!bar.hidden) bar.replaceChildren(el("div", {}, el("b", {}, short(running.topic)), "Your trial isn't finished yet"), el("a", { class: "chip", href: `/d/${running.id}` }, "Watch"));
}

// Links inside the site change the view without loading the page again.
document.addEventListener("click", (event) => {
  const link = event.target.closest("a");
  if (!link || link.target || link.hasAttribute("download") || link.classList.contains("skip") || event.button || event.ctrlKey || event.metaKey || event.shiftKey) return;
  const url = new URL(link.href);
  if (url.origin !== location.origin) return;
  event.preventDefault();
  open(url.pathname + url.hash);
});
document.querySelector(".skip").addEventListener("click", (event) => { event.preventDefault(); $("view").focus(); });
addEventListener("popstate", () => route(true));
document.addEventListener("visibilitychange", () => { if (!document.hidden) { wake?.(); updateStatus(); } });
addEventListener("online", () => wake?.());
setInterval(() => { if (!document.hidden) updateStatus(); }, 30000);
setInterval(() => { if (!document.hidden) checkRunning(); }, 5000);
updateStatus();
route(false);
