// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Sona Kids Education contributors
// Sona Kids Education for Android and Windows. Same games as the Linux version.
"use strict";
const $ = id => document.getElementById(id);
const native = window.AppNative || null;
const PRAISE = ["Great job!", "You got it!", "Wonderful!", "Yes!", "Super!"];

// ---- Saving -------------------------------------------------------------
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { tell("Could not save. The storage for this app may be full."); } }
};
const readerOn = () => !!(native && native.isScreenReaderOn && native.isScreenReaderOn());
const newUser = () => ({ settings: { voice: "", reader: "sarah", speech: null, rate: 1, size: "large", theme: "" }, quizzes: {}, unfinished: {}, books: {} });
// users: [{ name, salt, hash }]. Without a password there is no salt or hash.
let users = store.get("users", []), user = null, me = newUser();
function loadUser(name) {
  user = name;
  const d = newUser(), s = name ? store.get("user:" + name, {}) : {};
  me = { ...d, ...s, settings: { ...d.settings, ...(s.settings || {}) } };
  if (name) store.set("last", name);
  applyLooks();
}
const save = () => { if (user) store.set("user:" + user, me); };
// Keep the best score, and forget the place in the game, which is now done.
function record(name, score, total) {
  const pct = Math.round(100 * score / total), old = me.quizzes[name], tries = (old ? old.tries || 0 : 0) + 1;
  me.quizzes[name] = !old || pct >= old.percent ? { score, total, percent: pct, tries } : { ...old, tries };
  delete me.unfinished[name]; save();
}
function applyLooks() {
  document.body.className = me.settings.theme;
  document.documentElement.className = me.settings.size;
}
// A convenience lock for shared devices: only a salted hash is stored.
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
async function hashOf(password, salt) {
  const enc = new TextEncoder(), key = await crypto.subtle.importKey("raw", enc.encode(password), "PBKDF2", false, ["deriveBits"]);
  return hex(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: enc.encode(salt), iterations: 200000 }, key, 256));
}

// ---- Speaking -----------------------------------------------------------
const speechOn = () => me.settings.speech === null ? !readerOn() : me.settings.speech;
function voice(text) {
  clearTimeout(storyTimer);
  if (native && native.speakAs) { native.speakAs(text, me.settings.rate, 1, me.settings.voice, true); return; }
  if (!window.speechSynthesis) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text); u.lang = "en-US"; u.rate = me.settings.rate;
  u.voice = speechSynthesis.getVoices().find(v => v.name === me.settings.voice) || null; speechSynthesis.speak(u);
}
// The voices to choose from, as [name, words to show].
function voiceList() {
  if (native && native.voices) return JSON.parse(native.voices()).map((v, n) => [v, "Voice " + (n + 1)]);
  return window.speechSynthesis ? speechSynthesis.getVoices().filter(v => /^en/i.test(v.lang)).map(v => [v.name, v.name]) : [];
}
// The stories were recorded by A.I. voices. The same four, and the same names, are in recording.py.
const READERS = [["sarah", "A.I. voice Sarah, an American woman"], ["michael", "A.I. voice Michael, an American man"], ["emma", "A.I. voice Emma, a British woman"], ["george", "A.I. voice George, a British man"],
  ["cast", "The device's own voices"], ["screen", "My screen reader"]];
let audio = null, playing = 0;
async function playPages(reader, b, pages, onPage, failed) {
  const id = ++playing;
  if (audio) audio.pause();
  for (const p of pages) {
    const file = "audio/" + reader + "/" + b.files[p];
    try {
      let src = file;
      if (native && native.speakAs) src = URL.createObjectURL(await (await fetch(file)).blob());  // on Android
      if (id !== playing) return;
      if (onPage) onPage(p);
      audio = audio || new Audio();
      audio.src = src;
      await new Promise((yes, no) => { audio.onended = yes; audio.onerror = no; audio.onpause = () => { if (id !== playing) yes(); }; audio.play().catch(no); });
      if (src !== file) URL.revokeObjectURL(src);
    } catch (e) { if (id === playing && failed) failed(p); return; }
    if (id !== playing) return;
  }
}
// Who speaks in a story: [pitch, speed, a name to look for]. n is the narrator, who has the chosen voice.
const MAN = /\b(david|mark|george|guy|james|ryan|male)\b/i, WOMAN = /\b(zira|hazel|susan|jenny|aria|linda|female)\b/i;
const ROLES = { n: [1, 1], c: [1.5, 1.05, WOMAN], t: [1.9, 1.1, WOMAN], w: [.5, .9, MAN], m: [.85, 1, MAN], f: [1.15, 1, WOMAN], g: [.95, .9, WOMAN], o: [.7, .85, MAN] };
let storyTimer = 0;
function tellStory(parts) {
  hush();
  // Let a screen reader finish first.
  storyTimer = setTimeout(() => parts.forEach(([who, text], n) => {
    const [pitch, speed, name] = ROLES[who], rate = me.settings.rate * speed;
    if (native && native.speakAs) { native.speakAs(text, rate, pitch, me.settings.voice, n === 0); return; }
    if (!window.speechSynthesis) return;
    const all = speechSynthesis.getVoices().filter(v => /^en/i.test(v.lang)), u = new SpeechSynthesisUtterance(text);
    u.lang = "en-US"; u.rate = rate; u.pitch = pitch;
    u.voice = (name && all.find(v => name.test(v.name))) || all.find(v => v.name === me.settings.voice) || null;
    speechSynthesis.speak(u);
  }), readerOn() ? 1200 : 50);
}
function hush() { clearTimeout(storyTimer); playing++; if (audio) audio.pause(); if (native && native.stop) native.stop(); else if (window.speechSynthesis) speechSynthesis.cancel(); }
// say: the built-in voice only (a screen reader reads the page by itself).
function say(text) { if (speechOn()) voice(text); }
// tell: an important message, also put in the live region for screen readers.
let flip = false, tellTimer = 0;
function tell(text) {
  flip = !flip; clearTimeout(tellTimer);
  $("status").textContent = "";
  // A moment later, so it is heard after any change of focus.
  tellTimer = setTimeout(() => { $("status").textContent = text + (flip ? " " : ""); }, 120);
  say(text);
}

// ---- Building pages -----------------------------------------------------
function el(tag, props, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k.startsWith("aria-") || k === "role") e.setAttribute(k, v);
    else e[k] = v;
  }
  e.append(...kids); return e;
}
const para = t => el("p", { textContent: t });
function button(text, fn, hint) {
  const b = el("button", { type: "button", onclick: () => fn() }, text);
  if (hint) b.append(el("small", { textContent: hint }));
  return b;
}
let goBack = null;
// Show a page. Focus goes to its heading, so screen readers start at the top.
function page(title, back, kids, spoken, backWord) {
  $("main").onkeydown = null;
  hush(); goBack = back; clearTimeout(tellTimer); $("status").textContent = "";
  const h = el("h1", { textContent: title, tabIndex: -1 }), m = $("main");
  m.textContent = "";
  m.append(h, ...kids);
  if (back) m.append(button(backWord || "Back", back));
  document.title = title + " - Sona Kids Education";
  scrollTo(0, 0); h.focus();
  say(title + ". " + (spoken || ""));
}
window.appBack = () => { if (goBack) { goBack(); return true; } return false; };
window.appPause = hush;
addEventListener("keydown", e => { if (e.key === "Escape" && goBack) { e.preventDefault(); goBack(); } });
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const L = i => "ABCDEFGH"[i];
function mix(q) { const right = q.c[q.a], c = shuffle(q.c); return { ...q, c, a: c.indexOf(right) }; }
const sample = (pool, n) => shuffle(pool).slice(0, n).map(mix);
function options(legend, name, items, value, fn) {
  const f = el("fieldset", {}, el("legend", { textContent: legend }));
  for (const [v, t] of items)
    f.append(el("label", { className: "opt" }, el("input", { type: "radio", name, value: String(v), checked: v === value, onchange: () => fn(v) }), t));
  return f;
}

// ---- Pictures: everything in them is also said in words --------------------
const INK = "#0a2a6b", SIDES = { triangle: 3, pentagon: 5, hexagon: 6, octagon: 8 };
function picture(card) {
  const [kind, v] = card.p, NS = "http://www.w3.org/2000/svg";
  const g = document.createElementNS(NS, "svg");
  g.setAttribute("viewBox", "-200 -110 400 220"); g.setAttribute("class", "pic"); g.setAttribute("aria-hidden", "true");
  const add = (tag, at, text) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (text) e.textContent = text; g.append(e); };
  const word = (t, size, x) => add("text", { x, y: size * .36, "font-size": size, "font-weight": "bold", "font-family": "sans-serif", "text-anchor": "middle", fill: INK }, t);
  const circle = (cx, cy, r, fill) => add("circle", { cx, cy, r, fill: fill || INK });
  const poly = pts => add("polygon", { points: pts.map(p => p.map(n => n.toFixed(1)).join(",")).join(" "), fill: INK });
  const path = d => add("path", { d, fill: INK });
  if (kind === "letter") {
    word(v + " " + v.toLowerCase(), 110, -60);
    const on = CONTENT.braille[v].split(" ");  // a braille cell, dots 1 to 3 on the left
    for (let n = 0; n < 6; n++) circle(105 + (n > 2 ? 50 : 0), (n % 3 - 1) * 50, on.includes(String(n + 1)) ? 18 : 5);
  } else if (kind === "number") {
    word(String(v), 120, -100);
    for (let i = 0; i < v; i++) circle(20 + i % 5 * 34, (Math.floor(i / 5) - 1.5) * 40, 14);
  } else if (kind === "color") add("circle", { r: 95, fill: v, stroke: "#000", "stroke-width": 4 });
  else if (kind === "emoji") word(v + "️", 130, 0);
  else if (kind === "word") { word(v[0], 90, v[1] ? -70 : 0); if (v[1]) word(v[1] + "️", 90, 100); }
  else if (kind === "text") word(v, v.length < 7 ? 70 : 54, 0);
  else {
    const r = 98, P = Math.PI;
    if (SIDES[v]) { const n = SIDES[v], t = -P / 2 + (n === 8 ? P / n : 0); poly([...Array(n)].map((_, i) => [r * Math.cos(t + 2 * P * i / n), r * Math.sin(t + 2 * P * i / n)])); }
    else if (v === "circle") circle(0, 0, r);
    else if (v === "oval") add("ellipse", { rx: 140, ry: 85, fill: INK });
    else if (v === "square") poly([[-80, -80], [80, -80], [80, 80], [-80, 80]]);
    else if (v === "rectangle") poly([[-140, -75], [140, -75], [140, 75], [-140, 75]]);
    else if (v === "diamond") poly([[0, -r], [70, 0], [0, r], [-70, 0]]);
    else if (v === "star") poly([...Array(10)].map((_, i) => { const s = i % 2 ? r * .4 : r, t = -P / 2 + P * i / 5; return [s * Math.cos(t), s * Math.sin(t)]; }));
    else if (v === "heart") path("M0 98 C-157 -10 -69 -118 0 -44 C69 -118 157 -10 0 98 Z");
    else if (v === "crescent") path("M63 75 A98 98 0 1 1 63 -75 C-25 -45 -25 45 63 75 Z");
  }
  return g;
}

// ---- Learning cards --------------------------------------------------------
// Focus stays on the big button, and each card is announced, so that a child
// can keep pressing the same thing. any: the press-any-key game for ages 2 to 5.
function cards(c, back, any) {
  let i = any ? 0 : Math.min(me.books[c.name] || 0, c.cards.length - 1), order = [];
  const pic = el("div"), count = para(""), name = el("h2"), text = para("");
  const words = () => c.cards[i].t + ". " + c.cards[i].x;
  function show(before) {
    const k = c.cards[i];
    count.textContent = (i + 1) + " of " + c.cards.length; name.textContent = k.t; text.textContent = k.x;
    pic.textContent = ""; pic.append(picture(k));
    if (!any) { me.books[c.name] = i; save(); }
    tell((before || "") + words());
  }
  function move(step) {
    if (any && step > 0) {  // a fresh surprise, with no repeats until all are heard
      if (!order.length) order = shuffle([...c.cards.keys()].filter(n => n !== i));
      i = order.pop();
    } else i = (i + step + c.cards.length) % c.cards.length;
    show();
  }
  const next = button(any ? "Press me" : "Next", () => move(1)); next.classList.add("big");
  const box = [pic, count, name, text, next, button("Go back one", () => move(-1)), button("Hear it again", () => tell(words()))];
  page(any ? "Press any key" : c.learn, back, box);
  $("main").onkeydown = e => {
    if (e.ctrlKey || e.altKey || e.metaKey) return;
    if (e.key === "ArrowRight" || e.key === "ArrowLeft") { e.preventDefault(); move(e.key === "ArrowRight" ? 1 : -1); return; }
    if (!any || e.key.length !== 1 || e.key === " ") return;
    // In Letters, B tells about B. In Numbers, 3 tells about 3.
    const n = c.cards.findIndex(k => String(k.p[1]) === e.key.toUpperCase());
    if (n < 0) move(1); else { i = n; show(); }
  };
  next.focus(); show(any ? "Press any key! " : "");
}

// ---- Books, read aloud -------------------------------------------------------
function book(c, b, back) {
  const key = c.name + ": " + b.t, many = b.pages.length > 1, here = () => book(c, b, back);
  let i = me.books[key] || 0; if (i >= b.pages.length - 1) i = 0;  // a finished book starts from the beginning
  const pic = el("div"), count = para(""), text = para("");
  function show(before, quiet) {
    const [p, x] = b.pages[i];
    count.textContent = "Page " + (i + 1) + " of " + b.pages.length; text.textContent = x;
    pic.textContent = ""; pic.append(picture({ p: ["emoji", p] }));
    next.textContent = i + 1 < b.pages.length ? "Next page" : "Start the book again";
    me.books[key] = i; save();
    if (!quiet) read(before);
  }
  const R = () => me.settings.reader, voices = before => tellStory([...(before ? [["n", before]] : []), ...b.parts[i]]);
  function read(before) {
    hush(); clearTimeout(tellTimer);
    if (R() === "screen") tell((before || "") + b.pages[i][1]);
    else if (R() === "cast") voices(before);
    else storyTimer = setTimeout(() => playPages(R(), b, [i], null, () => voices(before)), readerOn() ? 1200 : 50);  // let a screen reader finish first
  }
  const move = n => { i = (i + n + b.pages.length) % b.pages.length; show(); };
  const next = button("Next page", () => move(1)); next.classList.add("big");
  const whole = button(many ? "Read the whole book to me" : "Read it to me again", () => {
    hush(); clearTimeout(tellTimer);
    if (R() === "screen") { tell(b.t + ". " + b.pages.map(p => p[1]).join(" ")); return; }
    const all = () => tellStory([["n", b.t], ...b.parts.flat()]);
    if (R() === "cast") all(); else playPages(R(), b, b.pages.keys(), n => { i = n; show("", true); }, all);
  });
  const kids = [pic, count, text];
  if (many) kids.push(next);
  kids.push(whole, button("Stop reading", hush));
  if (many) kids.push(button("Go back one page", () => move(-1)), button("Hear this page again", () => read()));
  const g = b.game && c.games.find(g => g.title === b.game);
  if (g) kids.push(button("Answer questions, and earn stars", () => play(c, g, here)));
  page(b.t, back, kids);
  $("main").onkeydown = e => { if (many && !e.ctrlKey && !e.altKey && (e.key === "ArrowRight" || e.key === "ArrowLeft")) { e.preventDefault(); move(e.key === "ArrowRight" ? 1 : -1); } };
  (many ? next : whole).focus(); show(b.t + ". ");
}

// ---- Games -----------------------------------------------------------------
const stars = (score, total) => score === total ? 3 : score * 4 >= total * 3 ? 2 : 1;
const starWords = n => n + (n === 1 ? " star" : " stars");
const letters = w => w.toUpperCase().split("").join(", ");
function pickRounds(g) {
  const out = [], seen = new Set();
  // First questions that differ; then, if there are too few, any others.
  const pool = shuffle(g.pool);
  for (const x of pool) { const k = x.q || x; if (out.length < g.rounds && !seen.has(k)) { seen.add(k); out.push(x); } }
  for (const x of pool) if (out.length < g.rounds && !out.includes(x)) out.push(x);
  return shuffle(out).map(x => x.q ? mix(x) : x);
}
function play(c, g, back) {
  if (g.kind === "any") { cards(c, back, true); return; }
  const name = c.name + ": " + g.title, saved = me.unfinished[name];
  const rounds = saved ? saved.rounds : pickRounds(g);
  let i = saved ? saved.index : 0, score = saved ? saved.score : 0, resumed = !!saved;
  const again = () => { delete me.unfinished[name]; save(); play(c, g, back); };
  function show() {
    const item = rounds[i], where = "Question " + (i + 1) + " of " + rounds.length;
    let first = true, right = false;
    const result = para(""); result.hidden = true;
    const next = button(i + 1 < rounds.length ? "Next" : "See my stars", () => { i++; i < rounds.length ? show() : finish(); });
    next.hidden = true;
    // A wrong answer is never the end: try again.
    // Shown as well as spoken, so that children who cannot hear it still see it.
    const wrong = t => { first = false; result.textContent = t; result.hidden = false; tell(t); };
    function correct(t) {
      right = true; if (first) score++;
      if (i + 1 < rounds.length) { me.unfinished[name] = { index: i + 1, score, rounds }; save(); } else record(name, score, rounds.length);  // saved now, so nothing is lost
      const m = PRAISE[Math.floor(Math.random() * PRAISE.length)] + " " + t;
      result.textContent = m; result.hidden = false; next.hidden = false; next.focus(); tell(m);
    }
    const put = (title, kids, spoken, focus) => {
      const hi = resumed ? "Welcome back. " : ""; resumed = false;
      page(title, back, [para(hi + where), ...kids, result, next], hi + where + ". " + (spoken || ""), "Save and leave");
      if (focus) { focus.focus(); tell(title); }
    };
    if (g.kind === "quiz" || g.kind === "find") {
      const choose = n => { if (right) return; n === item.a ? correct(item.e) : wrong("Not " + item.c[n] + ". Try again!"); };
      const bs = item.c.map((t, n) => {
        const b = button((n + 1) + ". " + t, () => choose(n));
        if (g.kind === "find") b.prepend(picture(c.cards.find(k => k.t === t)));
        // So that children who cannot read yet hear each choice.
        b.addEventListener("focus", () => { if (!right && b.matches(":focus-visible")) say(t); });
        return b;
      });
      put(item.q, bs, item.c.map((t, n) => (n + 1) + ": " + t + ".").join(" "));
      $("main").onkeydown = e => {
        if (e.ctrlKey || e.altKey || e.metaKey || right || e.key.length !== 1) return;
        const n = Math.max("123".indexOf(e.key), "abc".indexOf(e.key.toLowerCase()));
        if (n >= 0 && n < bs.length) { e.preventDefault(); bs[n].focus(); choose(n); }
      };
    } else if (g.kind === "count") {
      let n = 0;
      const ask = "Count to " + item + ". Press Count " + item + (item === 1 ? " time" : " times") + ", then press I am done.";
      // The dots are for the eyes; a screen reader hears only the number.
      const num = el("span"), dots = el("span", { className: "dots", "aria-hidden": "true" }), shown = el("p", {}, "You counted: ", num, " ", dots);
      const set = x => { n = x; num.textContent = String(n); dots.textContent = "● ".repeat(n); };
      set(0);
      const b = button("Count", () => { if (!right) { set(n + 1); tell(String(n)); } }); b.classList.add("big");
      put(ask, [shown, b, button("I am done", () => {
        if (right) return;
        if (n === item) { correct("You counted to " + n + "."); return; }
        const was = n; set(0); b.focus(); wrong("You counted to " + was + ". Let's count to " + item + ". Start again!");
      }), button("Start counting again", () => { if (!right) { set(0); b.focus(); tell("Zero. Count to " + item + "."); } })], "", b);
    } else {  // find a key, or spell a word
      const spell = g.kind === "spell", ask = spell ? "Spell " + item + "." : "Find the " + (/\d/.test(item) ? "number " : "letter ") + item + ".";
      let place = 0;
      const a = el("input", { type: "text", autocomplete: "off", spellcheck: false, autocapitalize: "off", inputMode: /^\d$/.test(item) ? "numeric" : "text" });
      const soFar = para(""), line = () => { soFar.textContent = "So far: " + (place ? letters(item.slice(0, place)) : "nothing"); };
      const back2 = t => { if (!right) { a.focus(); tell(t); } };
      a.addEventListener("input", () => {
        const key = a.value.trim().slice(-1).toUpperCase(); a.value = "";
        if (!key || right) return;
        const want = spell ? item[place].toUpperCase() : item;
        if (key !== want) { wrong(spell ? "That was " + key + ". Try again. Listen: " + CONTENT.sounds[want.toLowerCase()] + "." : "That was " + key + ". Find " + item + "."); return; }
        if (!spell) { correct("You found " + key + "."); return; }
        place++; line();
        if (place === item.length) correct(letters(item) + " spells " + item + "."); else tell(key + ". Good! What is next?");
      });
      const kids = [el("label", {}, "Press the key here", a), button("Hear it again", () => back2(ask))];
      if (spell) {
        line(); kids.unshift(soFar);
        kids.push(button("Sound it out", () => back2(CONTENT.parts[item] + ". " + item + ".")), button("Give me a hint", () => { if (right) return; first = false; back2("The next letter is " + item[place].toUpperCase() + "."); }));
      }
      put(ask, kids, "", a);
    }
  }
  function finish() {
    const n = stars(score, rounds.length), t = "You finished, and you earned " + starWords(n) + "! You got " + score + " out of " + rounds.length + " on the first try.";
    page("Hooray!", back, [para(t), el("p", { className: "big", textContent: "★ ".repeat(n), "aria-hidden": "true" }), button("Play again", again)], t);
  }
  show();
}

// ---- Sign in and home ---------------------------------------------------
const field = (text, type) => {
  const i = el("input", { type, maxLength: 30, autocomplete: "off", autocapitalize: type === "password" ? "off" : "words" });
  return [el("label", {}, text, i), i];
};
function signIn() {
  const last = store.get("last", null);
  loadUser(null);
  if (last) { const s = store.get("user:" + last, {}); if (s.settings) { Object.assign(me.settings, s.settings); applyLooks(); } }
  page("Sign in", null, [
    para("Welcome to Sona Kids Education, for blind and sighted children. Letters, numbers, shapes and more. Sign in so your progress is saved."),
    ...users.map(u => button("Sign in as " + u.name, () => { if (u.hash) askPassword(u); else { loadUser(u.name); home(); } }, u.hash ? "Needs a password" : "")),
    button("Create a new profile", createProfile), button("Continue as guest", () => { loadUser(null); home(); }, "Progress is not saved")
  ], "Choose a profile, create a new profile, or continue as guest.");
}
function askPassword(u) {
  const [label, pw] = field("Password for " + u.name, "password");
  async function go() {
    const ok = await hashOf(pw.value, u.salt) === u.hash;
    if (!pw.isConnected) return;  // the learner has already left this page
    if (ok) { loadUser(u.name); home(); } else { pw.value = ""; pw.focus(); tell("That password is not correct. Please try again."); }
  }
  pw.addEventListener("keydown", e => { if (e.key === "Enter") go(); });
  page("Sign in as " + u.name, signIn, [label, button("Sign in", go)], "Type your password.");
  pw.focus();
}
function createProfile() {
  const [l1, name] = field("Your name", "text"), [l2, pw] = field("Password, optional", "password"), [l3, pw2] = field("Type the password again", "password");
  let busy = false;
  const wrong = (t, i) => { tell(t); i.focus(); };
  async function create() {
    const n = name.value.trim(), p = pw.value;
    if (busy) return;
    if (!/[\p{L}\p{N}]/u.test(n)) return wrong("Please type a name.", name);
    if (users.some(u => u.name.toLowerCase() === n.toLowerCase())) return wrong("A profile named " + n + " already exists.", name);
    if (p !== pw2.value) return wrong("The two passwords do not match. Please try again.", pw);
    if (p && p.length < 4) return wrong("A password needs at least 4 characters.", pw);
    busy = true;
    const u = { name: n };
    if (p) { u.salt = hex(crypto.getRandomValues(new Uint8Array(16))); u.hash = await hashOf(p, u.salt); }
    users.push(u); store.set("users", users); loadUser(n); save(); home();
  }
  for (const i of [name, pw, pw2]) i.addEventListener("keydown", e => { if (e.key === "Enter") create(); });
  page("Create a new profile", signIn, [para("The password is optional. Leave both password boxes empty for no password."), l1, l2, l3, button("Create profile", create)], "Type your name. The password is optional.");
}
function home() {
  page("Home", signIn, [
    para(user ? "Signed in as " + user + ". Your progress is saved after every answer." : "Guest. Your progress is not saved."),
    ...CONTENT.categories.map(c => button(c.name, () => category(c), c.desc)),
    button("My stars", progress, "Hear the stars you have earned"), button("Settings", settings, "Speech, text size, and colors"),
    para("Sona Kids Education, version " + CONTENT.version + ". Free software under the GNU GPL, version 3 or later. It comes with no warranty. Source code: github.com/carol-weeks/sona-kids-education")
  ], "Choose what to play.", "Sign out");
}
function chooseReader(back) {
  page("Who should read to you?", back, READERS.map(([k, t]) => button(t + (k === me.settings.reader ? ", chosen now" : ""), () => { me.settings.reader = k; save(); back(); tell(t + " will read to you."); })));
}
function category(c) {
  const here = () => category(c);
  const status = g => {
    const u = me.unfinished[c.name + ": " + g.title], b = me.quizzes[c.name + ": " + g.title];
    return (u ? ". Keep playing at question " + (u.index + 1) : "") + (b ? ". " + starWords(stars(b.score, b.total)) : "");
  };
  const bookStatus = b => {
    const p = me.books[c.name + ": " + b.t] || 0, g = b.game && me.quizzes[c.name + ": " + b.game];
    return "Read aloud" + (p && p < b.pages.length - 1 ? ". Continue at page " + (p + 1) : "") + (g ? ". " + starWords(stars(g.score, g.total)) : "");
  };
  page(c.name, home, [para(c.desc + "."),
    ...(!c.cards.length ? [button("Who reads to me", () => chooseReader(here), READERS.find(x => x[0] === me.settings.reader)[1])] : []),
    ...(c.cards.length ? [button("Learn: " + c.learn, () => cards(c, here))] : []),
    ...c.games.filter(g => !g.book).map(g => button((g.little ? "Ages 2 to 5: " : "Game: ") + g.title, () => play(c, g, here), g.tip + status(g))),
    ...c.books.map(b => button((b.kind && !c.cards.length ? b.kind + ": " : "") + b.t, () => book(c, b, here), bookStatus(b)))
  ], "Choose a game.");
}

// ---- Stars and settings -----------------------------------------------------
function progress() {
  const kids = []; let all = 0;
  for (const c of CONTENT.categories) {
    const lines = [];
    for (const g of c.games) {
      const b = me.quizzes[c.name + ": " + g.title], u = me.unfinished[c.name + ": " + g.title];
      if (b) { const n = stars(b.score, b.total); all += n; lines.push(g.title + ": " + starWords(n) + "."); }
      if (u) lines.push(g.title + ": you are at question " + (u.index + 1) + ".");
    }
    if (lines.length) kids.push(el("h2", { textContent: c.name }), el("ul", {}, ...lines.map(x => el("li", { textContent: x }))));
  }
  if (all) kids.unshift(para("You have " + starWords(all) + " in all!"));
  if (!kids.length) kids.push(para("Nothing here yet. Play a game and your stars will appear here."));
  if (!user) kids.unshift(para("You are a guest, so stars are not saved."));
  page("My stars", home, kids, kids.map(k => k.textContent).join(" "));
}
function settings() {
  const s = me.settings, set = (k, v) => { s[k] = v; save(); applyLooks(); };
  const check = (k, t, on) => el("label", { className: "opt" }, el("input", { type: "checkbox", checked: on, onchange: e => { set(k, e.target.checked); if (!e.target.checked) hush(); } }), t);
  page("Settings", home, [
    el("fieldset", {}, el("legend", { textContent: "Sound and speech" }),
      check("speech", "Built-in voice. Turn this off if you use a screen reader.", speechOn())),
    el("label", {}, "Voice", el("select", { onchange: e => { set("voice", e.target.value); voice("Hello! This is my voice."); } },
      ...[["", "The device's own voice"], ...voiceList()].map(([v, t]) => el("option", { value: v, textContent: t, selected: v === s.voice })))),
    options("Who reads the stories", "reader", READERS, s.reader, v => set("reader", v)),
    options("Voice speed", "rate", [[0.7, "Slow"], [1, "Normal"], [1.5, "Fast"], [2, "Very fast"]], s.rate, v => { set("rate", v); voice("This is the voice speed."); }),
    options("Text size", "size", [["", "Normal"], ["large", "Large"], ["xlarge", "Extra large"]], s.size, v => set("size", v)),
    options("Colors", "theme", [["", "Standard"], ["dark", "White on black"], ["light", "Black on white"], ["yellow", "Yellow on black"]], s.theme, v => set("theme", v)),
    para("Changes are saved right away. In a game with a keyboard, press 1, 2 or 3 to choose an answer. Escape goes back.")
  ]);
}
signIn();
