// Turns saved debates into page elements. Text from the AI or the web is only ever added as text, never as HTML.

export function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(props)) {
    if (value === null || value === undefined || value === false) continue;
    if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else if (name === "class") node.className = value;
    else node.setAttribute(name, value === true ? "" : value);
  }
  node.append(...real(children));
  return node;
}

// `condition && element` leaves false or null behind, which the browser would print as a word.
const real = (children) => children.flat().filter((c) => c !== null && c !== undefined && c !== false);
export const replace = (node, ...children) => node.replaceChildren(...real(children));

export const message = (text, kind = "bad") => el("p", { class: `message ${kind}`, role: kind === "bad" ? "alert" : "status" }, text);

// A pasted text can be long: titles and lists show its beginning, and the trial's page can show all of it.
export const short = (text) => ([...text].length > 160 ? `${[...text].slice(0, 150).join("").trimEnd()}\u2026` : text);
export const topicText = (tag, text) => [el(tag, {}, short(text)),
  short(text) !== text && el("details", { class: "full" }, el("summary", {}, "Show the full text"), el("p", {}, text))];

// The moderator rewrites every topic, and the verdict is about that sentence, so it is shown unless it only repeats the topic.
const plain = (text) => text.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
export const statement = (topic, proposition) => (proposition && plain(proposition) !== plain(topic)
  ? el("p", { class: "statement" }, el("b", {}, "Statement on trial: "), proposition) : null);

const SIDES = { pro: "PRO", con: "CON" };
const OUTCOMES = { stands: ["Stands", "ok"], weakened: ["Weakened", ""], refuted: ["Refuted", "dash"] };
export const KINDS = { claim: "Claim check", decision: "Decision", open: "Open question" };
const many = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;

// A link only if it is a normal web address; anything else is shown as plain text.
function source(label, address, style = "") {
  let url = null;
  try { url = new URL(address); } catch { /* not an address */ }
  if (!url || !["http:", "https:"].includes(url.protocol)) return el("span", { class: `tag ${style}` }, `${label}: ${address}`);
  return el("a", { class: `tag ${style}`, href: url.href, target: "_blank", rel: "noopener noreferrer nofollow", title: url.href },
    `${label}: ${url.hostname.replace(/^www\./, "")}`);
}

// Debates saved before pages were checked have no `support`.
function sources(p) {
  const supports = (url) => p.support?.some((s) => s.url === url && s.fit === "direct");
  const related = (p.support || []).filter((s) => s.fit === "related");
  return [
    p.verified.map((u) => source(supports(u) ? "Supports this" : p.support ? "Page read, not checked" : "Page read", u, supports(u) || !p.support ? "" : "dash")),
    related.map((s) => source("Related page", s.url, "dash")),
    p.search_only.map((u) => source("Search result only", u, "dash")),
    p.own_text && el("span", { class: "tag dash" }, "From the pasted text"),
    !p.verified.length && !related.length && !p.search_only.length && !p.own_text && el("span", { class: "tag dash" }, "No supporting source"),
  ].flat();
}

function passage(s) {
  let host = "";
  try { host = new URL(s.url).hostname.replace(/^www\./, ""); } catch { /* the text is shown without a name */ }
  return el("blockquote", { class: "note" }, `\u201c${s.passage}\u201d `, el("span", {}, `${s.fit === "direct" ? "From" : "Related, from"} ${host}`));
}

function point(p, judged) {
  const [word, style] = p.ruling ? OUTCOMES[p.ruling.outcome] : ["No ruling", "dash"];
  return el("article", { class: "point" },
    el("div", { class: "strength" }, el("b", {}, String(p.strength)), el("span", {}, "of 10")),
    el("div", {},
      el("h3", {}, p.title),
      el("p", {}, p.detail),
      p.evidence && el("p", {}, el("b", {}, "Evidence: "), p.evidence),
      p.ruling && el("p", { class: "note" }, `Judge: ${p.ruling.reason}`),
      el("div", { class: "tags" },
        judged && el("span", { class: `tag ${style}` }, word),
        sources(p)),
      (p.support || []).map(passage),
      p.own_text && el("blockquote", { class: "note" }, `\u201c${p.own_text}\u201d `, el("span", {}, "From the pasted text, not independently checked"))));
}

function side(name, points, label, judged) {
  return el("section", { class: `side ${name}` },
    el("h2", {}, `${SIDES[name]}: ${label}`, el("span", {}, many(points.length, "point"))),
    points.length ? points.map((p) => point(p, judged)) : el("p", { class: "note" }, "No points were found for this side."));
}

function headline(r) {
  const winner = { pro: "PRO has the stronger case", con: "CON has the stronger case", tie: "Neither side has the stronger case" }[r.verdict.winner];
  return r.plan.kind === "claim" && r.verdict.claim_rating ? `Rated ${r.verdict.claim_rating}` : winner;
}

// PRO always argues that a claim is true.
const contradicts = (v) => ({ pro: ["false", "mostly false"], con: ["true", "mostly true"] }[v.winner] || []).includes(v.claim_rating);

function warnings(r) {
  const total = r.pro.length + r.con.length;
  const missing = r.verdict.unruled_points.length;
  const counted = { pro: "PRO", con: "CON", tie: "a tie" };
  return [
    missing > 0 && message(`Incomplete verdict: the judge gave no ruling on ${missing} of ${total} points. Treat this result with caution.`),
    r.tally.majority !== r.verdict.winner && message(`Counting the points favours ${counted[r.tally.majority]}, but the judge chose ${counted[r.verdict.winner]}. Read the rulings to see why.`),
    r.plan.kind === "claim" && contradicts(r.verdict) && message(`The judge chose ${counted[r.verdict.winner]} but rated the claim ${r.verdict.claim_rating}. These do not fit together, so read the rulings before you rely on either.`),
  ];
}

function factChecks(r) {
  if (r.plan.kind !== "claim") return null;
  return el("section", {}, el("h2", {}, "Published fact-checks found"),
    r.fact_checks.length
      ? el("div", { class: "stack" }, r.fact_checks.map((c) => el("div", {}, el("p", {}, c.title),
        el("div", { class: "tags" }, source(c.read ? "Page read" : "Not read", c.url, c.read ? "" : "dash")))))
      : el("p", {}, "None were found. That does not make the claim true or false."));
}

const noPageRead = (points) => points.length > 0 && !points.some((p) => p.verified.length)
  && message(points.some((p) => p.own_text)
    ? "No point is backed by a web page. Quotes from the pasted text show only what that text says, so check the rest yourself."
    : "No point is backed by a page that supports it. The facts may come from the AI's memory or from search results, so check them yourself.");

const list = (items) => (items.length ? el("ul", {}, items.map((i) => el("li", {}, i))) : el("p", { class: "note" }, "None were given."));

function tabs(panels) {
  const buttons = panels.map(([name], i) => el("button", { type: "button", class: "chip", "aria-pressed": String(i === 0), onclick: () => show(i) }, name));
  const show = (chosen) => panels.forEach(([, panel], i) => {
    panel.hidden = i !== chosen;
    buttons[i].setAttribute("aria-pressed", String(i === chosen));
  });
  show(0);
  return buttons;
}

export function result(debate, actions) {
  const r = debate.result;
  const label = (name) => (name === "pro" ? r.plan.pro_label : r.plan.con_label);
  const oneSided = debate.mode === "pros" ? "pro" : debate.mode === "cons" ? "con" : null;
  const about = el("p", { class: "note" }, `Made with ${r.model}`,
    Object.keys(r.roles || {}).length > 0 && ` (${Object.entries(r.roles).map(([k, v]) => `${k}: ${v}`).join(", ")})`,
    r.finished_by && `, finished by ${r.finished_by} because the first model stopped answering`,
    `. This is a summary of the evidence found, not proof of what is true. Quoted passages were found on their pages, but an AI judged that they fit. "Page read" only means that the page was opened.`);
  if (oneSided || !r.verdict) {
    const name = oneSided || "pro";
    return el("div", { class: "stack" }, topicText("p", debate.topic),
      el("h1", {}, name === "pro" ? "The case for" : "The case against"),
      statement(debate.topic, r.plan.proposition),
      el("div", { class: "tabs" }, el("span", { class: "acts" }, actions)),
      noPageRead(r[name]), side(name, r[name], label(name), false), factChecks(r), about);
  }
  const points = el("div", {}, el("div", { class: "sides" }, side("pro", r.pro, label("pro"), true), side("con", r.con, label("con"), true)), factChecks(r));
  const rebuttals = el("div", { class: "stack" }, el("p", { class: "note" }, "Links written in these replies were not checked."), r.rebuttals.map((t) => el("article", { class: "turn" },
    el("h2", { class: `badge ${t.side}` }, SIDES[t.side]),
    t.tools.length > 0 && el("p", { class: "note" }, "Looked things up on the web while replying."), el("p", {}, t.text))));
  const questions = el("div", {}, el("h2", {}, "What could change this result"), list(r.verdict.key_uncertainties),
    el("h2", {}, "Next steps"), list(r.verdict.next_steps));
  const buttons = tabs([["Points", points], ["Rebuttals", rebuttals], ["Open questions", questions]]);
  return el("div", {},
    el("div", { class: "verdict" },
      el("div", {}, topicText("p", debate.topic), el("h1", {}, headline(r)), statement(debate.topic, r.plan.proposition), el("p", {}, r.verdict.summary)),
      el("div", { class: "score" }, el("b", {}, `${Math.round(r.verdict.confidence * 100)}%`), "judge's confidence")),
    el("div", { class: "stack" }, noPageRead([...r.pro, ...r.con]), warnings(r)),
    el("div", { class: "tabs", role: "group", "aria-label": "Parts of the trial" }, buttons, el("span", { class: "acts" }, actions)),
    points, rebuttals, questions, el("p", {}, "\u00a0"), about);
}

export function stages(debate) {
  const done = new Map(debate.steps);
  const wanted = debate.mode === "pros" ? ["pro"] : debate.mode === "cons" ? ["con"] : ["pro", "con"];
  const both = debate.mode === "both";
  const rebuttals = ["pro_rebut", "con_rebut"].filter((s) => done.has(s)).length;
  const rows = [["Topic framed", done.has("framed"), "done"]];
  if (done.has("fact_check")) rows.push(["Published fact-checks looked up", true, done.get("fact_check")]);
  for (const s of wanted) rows.push([`${SIDES[s]} researches the web`, done.has(s), done.get(s)]);
  if (both) rows.push(["Both sides rebut", rebuttals === 2, "done"], ["Judge rules on every point", done.has("judge"), "done"]);
  const researching = done.has("framed") && wanted.some((s) => !done.has(s));
  let found = false;
  const states = rows.map(([name, finished]) => {
    if (finished) return "done";
    const now = researching ? name.includes("researches") : !found;
    found = true;
    return now ? "now" : "wait";
  });
  return el("ol", { class: "stages" }, rows.map(([name, , detail], i) => el("li", { class: states[i] },
    el("span", { class: "dot" }), name, el("span", {}, { done: detail, now: "working", wait: "waiting" }[states[i]]))));
}
