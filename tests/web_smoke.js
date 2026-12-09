// SPDX-License-Identifier: GPL-3.0-or-later
// Plays every game in the Android and Windows app. Needs a (hidden) display:
//   electron tests/web_smoke.js
const { app, BrowserWindow, ipcMain } = require("electron");
const fs = require("fs"), os = require("os"), path = require("path"), W = path.join(__dirname, "..", "mobile", "www");
app.setPath("userData", fs.mkdtempSync(path.join(os.tmpdir(), "sonakids-")));
ipcMain.on("reader", e => { e.returnValue = true; });
app.whenReady().then(async () => {
  const win = new BrowserWindow({ width: 400, height: 800, webPreferences: { preload: path.join(__dirname, "../windows/app/preload.js") } });
  const errors = [];
  win.webContents.on("console-message", e => { if (e.level === "error" || e.level === "warning") errors.push(e.message); });
  const helpers = `
      const btns = () => [...document.querySelectorAll("#main button")].filter(b => !b.hidden);
      const find = t => btns().find(b => b.firstChild.textContent === t);
      const go = t => { const b = find(t); if (!b) throw new Error("no button " + t + " on " + document.title); b.click(); };
      const ok = (c, m) => { if (!c) throw new Error(m); };
      const tick = ms => new Promise(r => setTimeout(r, ms));
      const until = async f => { for (let n = 0; n < 100 && !f(); n++) await tick(50); ok(f(), "waited too long on " + document.title); };
      const box = n => document.querySelectorAll("#main input")[n];
      const lum = c => { const v = c.match(/[\\d.]+/g).slice(0, 3).map(x => { x /= 255; return x <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
      const back = e => { for (; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; if (!/^rgba.*, 0\\)$/.test(c)) return c; } return "rgb(255,255,255)"; };
      const looks = () => { for (const e of document.querySelectorAll("#main button,#main p,#main h1,#main legend,#main label,#main input")) {
        if (!e.offsetParent) continue;
        const [x, y] = [lum(getComputedStyle(e).color), lum(back(e))].sort((m, n) => n - m);
        ok((x + .05) / (y + .05) >= 7, "low contrast " + document.title + " " + e.outerHTML.slice(0, 60));
        if (e.matches("button,label.opt,input[type=text],input[type=password]")) ok(e.getBoundingClientRect().height >= 48, "too small " + e.outerHTML.slice(0, 60));
      } };
      let pages = 0, quizzes = 0;
      const seen = () => { pages++; ok(["H1", "INPUT"].includes(document.activeElement.tagName), "focus " + document.title);
        ok(document.documentElement.scrollWidth <= innerWidth + 1, "too wide: " + document.title);
        for (const i of document.querySelectorAll("input")) ok(i.closest("label"), "no label"); looks(); };
      const type = x => { box(0).value = x; box(0).dispatchEvent(new Event("input")); };
      const answer = (c, g, right) => {
        const h = document.querySelector("h1").textContent;
        if (g.kind === "quiz" || g.kind === "find") {
          const bs = btns().filter(b => /^\\d\\. /.test([...b.childNodes].find(n => n.nodeType === 3)?.textContent || ""));
          ok(bs.length === (g.little ? 2 : 3), "choices " + h);
          const texts = bs.map(b => [...b.childNodes].find(n => n.nodeType === 3).textContent.slice(3));
          const q = g.pool.find(q => q.q === h && texts.includes(q.c[q.a]) && q.c.every(x => texts.includes(x))); ok(q, "question " + h);
          if (g.kind === "find") ok(bs.every(b => b.querySelector("svg") && b.querySelector("svg").childNodes.length), "picture");
          const n = texts.indexOf(q.c[q.a]); bs[right ? n : (n + 1) % bs.length].click();
        } else if (g.kind === "keys") { ok(document.activeElement === box(0), "key focus"); type(right ? h.match(/(\\w+)\\.$/)[1].toLowerCase() : "?"); }
        else if (g.kind === "spell") { ok(document.activeElement === box(0), "spell focus"); for (const x of right ? h.slice(6, -1) : "?") type(x); }
        else { const n = +h.match(/\\d+/)[0] + (right ? 0 : 1); ok(document.activeElement === find("Count"), "count focus"); for (let k = 0; k < n; k++) go("Count"); go("I am done"); }
        if (g.kind === "count") ok(document.querySelector("#main .dots[aria-hidden=true]"), "dots hidden");
        // A wrong answer is shown on screen too, not only spoken.
        if (!right) ok([...document.querySelectorAll("#main p")].some(p => !p.hidden && /^(Not |That was |You counted to )/.test(p.textContent)), "wrong shown " + h);
        ok(getComputedStyle($("status")).position === "sticky", "status stays in view");
        const nx = find("Next") || find("See my stars"); ok(!!nx === right, "right " + h + g.kind); if (right) ok(document.activeElement === nx, "focus next");
      };
      const seen2 = () => { if (["BUTTON"].includes(document.activeElement.tagName)) { pages++; looks(); ok(document.documentElement.scrollWidth <= innerWidth + 1, "wide " + document.title); } else seen(); };
      const gameButton = g => (g.little ? "Ages 2 to 5: " : "Game: ") + g.title;`;
  const run = code => win.webContents.executeJavaScript("(async () => {" + helpers + code + "})()");
  let out;
  try {
    await win.loadFile(path.join(W, "index.html"));
    // Stand in for a phone's voices, and check who says what.
    await run(`const said = []; let cleared = 0; const nat = window.AppNative;
      const story = CONTENT.categories.find(c => c.name === "Story Time").books[0];
      ok(story.parts.length === story.pages.length, "parts"); ok(story.parts[2].some(p => p[0] === "w"), "wolf"); ok(story.parts.flat().every(p => ROLES[p[0]] && p[1]), "roles");`);
    await run(`seen(); go("Create a new profile"); box(0).value = "Sam"; box(1).value = box(2).value = "secret1"; go("Create profile"); await until(() => document.title.startsWith("Home")); seen();
      for (const [cn, gn] of [["Letters", 3], ["Letters", 4], ["Numbers", 3], ["Sound It Out", 3], ["Shapes", 1]]) {
        const c = CONTENT.categories.find(c => c.name === cn), g = c.games[gn];
        go(cn); go(gameButton(g)); answer(c, g, false); answer(c, g, true); go("Next"); seen2(); go("Save and leave"); ok(document.body.textContent.includes("Keep playing at question 2"), "place"); go("Back"); }`);
    await win.loadFile(path.join(W, "index.html"));
    out = await run(`go("Sign in as Sam"); box(0).value = "secret1"; go("Sign in"); await until(() => document.title.startsWith("Home"));
      go("My stars"); seen(); ok(document.body.textContent.includes("you are at question 2"), "saved"); go("Back");
      for (const c of CONTENT.categories) { go(c.name); seen();
        for (const b of c.books) { go((b.kind && !c.cards.length ? b.kind + ": " : "") + b.t); seen2(); ok(document.querySelector("svg").textContent, "picture"); for (let n = 1; n < b.pages.length; n++) { go("Next page"); ok(document.activeElement === find(n + 1 < b.pages.length ? "Next page" : "Start the book again"), "book focus"); ok(document.body.textContent.includes(b.pages[n][1]), "page"); }
          if (b.game) { const g = c.games.find(g => g.title === b.game); go("Answer questions, and earn stars"); for (;;) { seen2(); answer(c, g, true); const last = find("See my stars"); (last || find("Next")).click(); if (last) break; } ok(document.body.textContent.includes("3 stars"), "book stars"); quizzes++; go("Back"); seen2(); }
          go("Back"); }
        if (!c.cards.length) { go("Back"); continue; }
        go("Learn: " + c.learn); for (const k of c.cards) { ok(document.activeElement === find("Next"), "stay on next"); ok(document.querySelector("h2").textContent === k.t && document.querySelector("svg").childNodes.length, k.t); seen2(); go("Next"); } await tick(200); ok($("status").textContent.includes(c.cards[0].x), "announce"); go("Back");
        for (const g of c.games) { go(gameButton(g));
          if (g.kind === "any") { seen2(); const s = new Set(); for (let n = 1; n < c.cards.length; n++) { go("Press me"); s.add(document.querySelector("h2").textContent); } ok(s.size === c.cards.length - 1, "any");
            if (c.name === "Letters") { $("main").dispatchEvent(new KeyboardEvent("keydown", { key: "m" })); ok(document.querySelector("h2").textContent.includes("letter M"), "key m"); }
            go("Back"); continue; }
          if (find("Save and leave") && me.unfinished[c.name + ": " + g.title]) { delete me.unfinished[c.name + ": " + g.title]; go("Save and leave"); go(gameButton(g)); }
          let n = 0; for (;;) { seen2(); answer(c, g, true); n++; const last = find("See my stars"); (last || find("Next")).click(); if (last) break; }
          ok(n === Math.min(g.rounds, g.pool.length), "rounds " + n + g.title); ok(document.body.textContent.includes("3 stars"), "stars " + g.title); seen(); go("Back"); quizzes++; }
        go("Back"); }
      go("My stars"); seen(); ok(document.querySelectorAll("li").length === quizzes, "lines"); ok(document.body.textContent.includes(3 * quizzes + " stars in all"), "sum"); go("Back");
      go("Settings"); ok(document.querySelector("select").closest("label").textContent.startsWith("Voice"), "voice"); document.querySelector("input[name=size][value=xlarge]").click(); for (const t of ["dark", "light", "", "yellow"]) { document.querySelector("input[name=theme][value='" + t + "']").click(); looks(); } go("Back");
      go("Shapes"); seen(); go("Ages 2 to 5: Find it"); seen2(); go("Save and leave"); go("Back"); go("Sign out");
      return "OK: " + pages + " pages, " + quizzes + " games";`);
  } catch (e) { out = "FAIL " + e.message; }
  console.log(out, errors.filter(e => !/frame-ancestors/.test(e)));
  app.exit(out.startsWith("OK") ? 0 : 1);
});
