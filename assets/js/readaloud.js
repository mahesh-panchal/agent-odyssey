/* Narrator: a "Narrate this" button under the page title that speaks the story and the lesson with the browser's own
   speech voices (Web Speech API; nothing leaves the machine). It skips code blocks, tests, bonus tasks,
   Lore, Related lessons and anything not showing (closed boxes, the other persona tabs). Not on the map. */
(function () {
  if (document.getElementById("ao-world") || !("speechSynthesis" in window)) return;
  var main = document.getElementById("quarto-document-content"), head = document.getElementById("title-block-header");
  if (!main || !head) return;
  var synth = window.speechSynthesis;
  var BLOCK = "h1,h2,h3,h4,p,li,blockquote,figcaption,dt,dd,td,th,summary";
  var NESTED = BLOCK + ",ul,ol,table,pre,div,details";
  var SKIP = "pre,.sourceCode,[data-ao-test],[data-ao-honour],.ao-lore,.ao-related,.ao-nextsteps,.ao-pager,.ao-readbar,.ao-footer,nav,script,style,svg,img,button,input,select,textarea,[hidden],[aria-hidden=true]";
  var RATE_KEY = "ao-read-rate";
  var queue = [], pos = 0, state = "idle", token = 0;

  var bar = document.createElement("div"); bar.className = "ao-readbar"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Narrator");
  bar.innerHTML = "<span class='ao-read-title'>Narrator</span><button type='button' class='ao-read-play' aria-pressed='false'>Narrate this</button>" +
    "<button type='button' class='ao-read-stop' hidden>Stop</button>" +
    "<label>Voice <select class='ao-read-voice'></select></label>" +
    "<label>Speed <select class='ao-read-rate'><option value='0.8'>0.8x</option><option value='1'>1x</option><option value='1.25'>1.25x</option><option value='1.5'>1.5x</option></select></label>" +
    "<span class='ao-read-status visually-hidden' aria-live='polite'></span>";
  head.insertAdjacentElement("afterend", bar);
  var play = bar.querySelector(".ao-read-play"), stop = bar.querySelector(".ao-read-stop"),
      rate = bar.querySelector(".ao-read-rate"), vsel = bar.querySelector(".ao-read-voice"), status = bar.querySelector(".ao-read-status");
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
  function mark(el) {
    var old = main.querySelector(".ao-reading"); if (old) old.classList.remove("ao-reading");
    if (el) { el.classList.add("ao-reading"); el.scrollIntoView({ block: "center", behavior: "smooth" }); }
  }
  function ui(s) {
    state = s;
    play.textContent = s === "playing" ? "Pause" : s === "paused" ? "Resume" : "Narrate this";
    play.setAttribute("aria-pressed", s === "playing" ? "true" : "false");
    stop.hidden = s === "idle";
    status.textContent = s === "playing" ? "Reading" : s === "paused" ? "Paused" : "Stopped";
  }
  function speak(i, my) {
    if (my !== token) return;
    if (i >= queue.length) { mark(null); ui("idle"); return; }
    pos = i; mark(queue[i].el);
    var pieces = chunks(queue[i].text), n = 0, v = voice();
    (function next() {
      if (my !== token) return;
      if (n >= pieces.length) { speak(i + 1, my); return; }
      var u = new SpeechSynthesisUtterance(pieces[n++]);
      u.rate = parseFloat(rate.value) || 1; u.lang = (v && v.lang) || "en-GB"; if (v) u.voice = v;
      u.onend = next;
      u.onerror = function (e) { if (e.error !== "interrupted" && e.error !== "canceled") next(); };
      synth.speak(u);
    })();
  }
  function start(from) {
    token++; synth.cancel();
    queue = collect(); if (!queue.length) { ui("idle"); return; }
    ui("playing"); speak(from || 0, token);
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
  ui("idle");
})();
