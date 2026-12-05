/* Narrator: a "Narrate this" button under the page title that speaks the story and the lesson with the browser's own
   speech voices (Web Speech API; nothing leaves the machine). It skips code blocks, tests, bonus tasks,
   Lore, Related lessons and anything not showing (closed boxes, the other persona tabs). On the landing page it reads the welcome, the story and the party, and skips the map and its controls. */
(function () {
  if (!("speechSynthesis" in window)) return;
  var main = document.getElementById("quarto-document-content"), head = document.getElementById("title-block-header");
  if (!main || !head) return;
  var synth = window.speechSynthesis;
  var BLOCK = "h1,h2,h3,h4,p,li,blockquote,figcaption,dt,dd,td,th,summary";
  var NESTED = BLOCK + ",ul,ol,table,pre,div,details";
  var SKIP = "pre,.sourceCode,[data-ao-test],[data-ao-honour],.ao-lore,.ao-related,.ao-nextsteps,.ao-pager,.ao-readbar,.ao-footer,#ao-hud,#ao-log,#ao-next,#ao-caption,#ao-world,.ao-dpad,.ao-textlist,nav,script,style,svg,img,button,input,select,textarea,[hidden],[aria-hidden=true]";
  var RATE_KEY = "ao-read-rate";
  var queue = [], pos = 0, state = "idle", token = 0;

  var bar = document.createElement("div"); bar.className = "ao-readbar"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Narrator");
  bar.innerHTML = "<span class='ao-read-title'>Narrator</span><button type='button' class='ao-read-play' aria-pressed='false'>Narrate this</button>" +
    "<button type='button' class='ao-read-stop' hidden>Stop</button>" +
    "<label>Voice <select class='ao-read-voice'></select></label>" +
    "<label><input type='checkbox' class='ao-read-follow' checked> Follow along</label>" +
    "<label title='Reads sentence ends as short pauses; avoids a click some macOS voices make at a full stop'><input type='checkbox' class='ao-read-smooth' checked> Smooth pauses</label>" +
    "<label>Speed <select class='ao-read-rate'><option value='0.8'>0.8x</option><option value='1'>1x</option><option value='1.25'>1.25x</option><option value='1.5'>1.5x</option></select></label>" +
    "<span class='ao-read-status visually-hidden' aria-live='polite'></span>";
  head.insertAdjacentElement("afterend", bar);
  var play = bar.querySelector(".ao-read-play"), stop = bar.querySelector(".ao-read-stop"),
      rate = bar.querySelector(".ao-read-rate"), follow = bar.querySelector(".ao-read-follow"), smooth = bar.querySelector(".ao-read-smooth"), vsel = bar.querySelector(".ao-read-voice"), status = bar.querySelector(".ao-read-status");
  try { rate.value = localStorage.getItem(RATE_KEY) || "1"; } catch (e) {}
  if (!rate.value) rate.value = "1";

  function shown(el) { return el.getClientRects().length > 0; }
  function ownText(el) {
    var c = el.cloneNode(true);
    Array.prototype.forEach.call(c.querySelectorAll(NESTED + "," + SKIP), function (n) { n.remove(); });
    return c.textContent.replace(/\s+/g, " ").trim();
  }
  function collect() {
    var out = [];
    Array.prototype.forEach.call(main.querySelectorAll(BLOCK), function (el) {
      if (el.closest(SKIP) || !shown(el)) return;
      var t = ownText(el);
      if (/[A-Za-z0-9]/.test(t)) out.push({ el: el, text: t });
    });
    return out;
  }
  function chunks(text) {                         // short pieces: some browsers cut off a long utterance
    var parts = text.match(/[^.!?]+[.!?]*\s*/g) || [text], out = [], cur = "";
    parts.forEach(function (p) {
      if ((cur + p).length > 220 && cur) { out.push(cur); cur = p; } else cur += p;
    });
    if (cur.trim()) out.push(cur);
    return out;
  }
  var VOICE_KEY = "ao-read-voice";
  function fillVoices() {                         // English voices first; the list can arrive after page load
    var vs = synth.getVoices(), en = vs.filter(function (v) { return /^en/i.test(v.lang); });
    if (!vs.length) { vsel.hidden = true; vsel.parentNode.hidden = true; return; }
    vsel.parentNode.hidden = false; vsel.hidden = false;
    var list = en.length ? en : vs, keep = vsel.value, saved = "";
    try { saved = localStorage.getItem(VOICE_KEY) || ""; } catch (e) {}
    vsel.innerHTML = "";
    list.forEach(function (v) {
      var o = document.createElement("option"); o.value = v.voiceURI; o.textContent = v.name + " (" + v.lang + ")"; vsel.appendChild(o);
    });
    var pick = [keep, saved].filter(function (u) { return u && list.some(function (v) { return v.voiceURI === u; }); })[0];
    if (!pick) { var gb = list.filter(function (v) { return /^en[-_]GB/i.test(v.lang); })[0]; pick = (gb || list[0]).voiceURI; }
    vsel.value = pick;
  }
  function voice() {
    return synth.getVoices().filter(function (v) { return v.voiceURI === vsel.value; })[0] || null;
  }
  fillVoices();
  if (synth.addEventListener) synth.addEventListener("voiceschanged", fillVoices);
  vsel.addEventListener("change", function () {
    try { localStorage.setItem(VOICE_KEY, vsel.value); } catch (e) {}
    if (state !== "idle") start(pos);             // a new voice applies from the current block
  });
  var SMOOTH_KEY = "ao-read-smooth";
  try { smooth.checked = localStorage.getItem(SMOOTH_KEY) !== "0"; } catch (e) {}
  smooth.addEventListener("change", function () {
    try { localStorage.setItem(SMOOTH_KEY, smooth.checked ? "1" : "0"); } catch (e) {}
    if (state !== "idle") start(pos);             // applies from the current block
  });
  var FOLLOW_KEY = "ao-read-follow";
  try { follow.checked = localStorage.getItem(FOLLOW_KEY) !== "0"; } catch (e) {}
  follow.addEventListener("change", function () {
    try { localStorage.setItem(FOLLOW_KEY, follow.checked ? "1" : "0"); } catch (e) {}
    if (!follow.checked) { var o = main.querySelector(".ao-reading"); if (o) o.classList.remove("ao-reading"); }
  });
  /* Highlight the block being read. Scroll only when it is near the edge, and instantly: a smooth scroll on every
     block keeps the page busy while the OS voice is speaking, and "Follow along" off removes all of this work. */
  function mark(el) {
    var old = main.querySelector(".ao-reading"); if (old) old.classList.remove("ao-reading");
    if (!el || !follow.checked) return;
    el.classList.add("ao-reading");
    var r = el.getBoundingClientRect(), h = window.innerHeight || document.documentElement.clientHeight;
    if (r.top < 60 || r.bottom > h - 60) window.scrollTo({ top: window.scrollY + r.top - h / 3, behavior: "auto" });
  }
  function ui(s) {
    state = s;
    play.textContent = s === "playing" ? "Pause" : s === "paused" ? "Resume" : "Narrate this";
    play.setAttribute("aria-pressed", s === "playing" ? "true" : "false");
    stop.hidden = s === "idle";
    status.textContent = s === "playing" ? "Reading" : s === "paused" ? "Paused" : "Stopped";
  }
  /* One stream: the macOS speech engine clicks each time an utterance starts. A local voice gets the whole page as one
     utterance (the highlight follows its word-boundary events); a network voice gets short pieces because
     it cuts off long text. A few utterances stay queued so the engine keeps running. */
  var LOOKAHEAD = 2, SEGMENT = Infinity;        // Infinity: the whole page is one utterance, so the OS voice never restarts
  function dot(t) { return /[.!?:;]$/.test(t) ? t : t + "."; }
  /* Some macOS voices click at a full stop (seen with Firefox and the Daniel voice). A semicolon gives a similar pause. */
  function pace(t) { return smooth.checked ? t.replace(/\.(?=\s|$)/g, ";") : t; }
  function begin(from, my) {
    var v = voice(), local = !v || v.localService !== false, items = [], next = 0, ahead = 0, done = 0, cur = -1;
    if (local) {
      var seg = null;
      for (var b = from; b < queue.length; b++) {
        var t = pace(dot(queue[b].text));
        if (!seg || seg.text.length + t.length > SEGMENT) { seg = { text: "", blocks: [] }; items.push(seg); }
        seg.blocks.push({ b: b, start: seg.text.length }); seg.text += (seg.text ? " " : "") + t;
        seg.blocks[seg.blocks.length - 1].start = seg.text.length - t.length;
      }
      if (seg && smooth.checked) seg.text = seg.text.replace(/[;.]+$/, "");   // no final stop: the stream ends without one
    } else {
      for (var c = from; c < queue.length; c++) chunks(queue[c].text).forEach(function (x) { items.push({ text: x, blocks: [{ b: c, start: 0 }] }); });
    }
    function show(b) { if (my === token && b !== cur) { cur = b; pos = b; mark(queue[b].el); } }
    function finished() {
      if (my !== token) return;
      ahead--; done++;
      if (done >= items.length) { mark(null); ui("idle"); } else fill();
    }
    function fill() {
      while (ahead < LOOKAHEAD && next < items.length) {
        var it = items[next++], u = new SpeechSynthesisUtterance(it.text);
        u.rate = parseFloat(rate.value) || 1; u.lang = (v && v.lang) || "en-GB"; if (v) u.voice = v;
        u.onstart = (function (it) { return function () { show(it.blocks[0].b); }; })(it);
        u.onboundary = (function (it) { return function (e) {
          var hit = it.blocks[0].b;
          it.blocks.forEach(function (x) { if (x.start <= e.charIndex) hit = x.b; });
          show(hit);
        }; })(it);
        u.onend = finished;
        u.onerror = function (e) { if (e.error !== "interrupted" && e.error !== "canceled") finished(); };
        ahead++; synth.speak(u);
      }
    }
    if (!items.length) { ui("idle"); return; }
    pos = from; mark(queue[from].el); fill();
  }
  function start(from) {
    token++; synth.cancel();
    queue = collect(); if (!queue.length) { ui("idle"); return; }
    ui("playing"); begin(Math.min(from || 0, queue.length - 1), token);
  }
  function halt() { token++; synth.cancel(); mark(null); ui("idle"); }

  play.addEventListener("click", function () {
    if (state === "idle") start(0);
    else if (state === "playing") { synth.pause(); ui("paused"); }
    else { synth.resume(); ui("playing"); }
  });
  stop.addEventListener("click", halt);
  rate.addEventListener("change", function () {
    try { localStorage.setItem(RATE_KEY, rate.value); } catch (e) {}
    if (state !== "idle") start(pos);             // a new speed applies from the current block
  });
  window.addEventListener("pagehide", function () { synth.cancel(); });
  window.AO = window.AO || {};
  window.AO.narratorText = function () { return collect().map(function (b) { return dot(b.text); }).join(" "); };   // the text one utterance carries, for testing a voice
  ui("idle");
})();
