/* Overview: fills each <ul data-ao-group="..."> with a card per lesson (title, summary) from world.json, in story order. */
(function () {
  var lists = [].slice.call(document.querySelectorAll("ul[data-ao-group]"));
  if (!lists.length) return;
  function esc(t) { var d = document.createElement("div"); d.textContent = t == null ? "" : t; return d.innerHTML; }
  fetch(window.AO_BASE + "assets/data/world.json").then(function (r) { return r.json(); }).then(function (w) {
    function paint() {
      var done = (window.AO && AO.state && AO.state.passed) || {};
      lists.forEach(function (ul) {
        var g = (w.overview || []).filter(function (x) { return x.id === ul.getAttribute("data-ao-group"); })[0];
        if (!g) return;
        ul.innerHTML = g.quests.map(function (q) {
          return "<li><strong><a href='" + window.AO_BASE + esc(q.page) + "'>" + esc(q.title) + "</a></strong>" +
            (done[q.id] ? " <span class='ao-mark'>✔</span>" : "") + (q.optional ? " <span class='ao-tag'>optional</span>" : "") +
            "<p>" + esc(q.summary) + "</p></li>";
        }).join("");
      });
    }
    paint();
    if (window.AO && AO.hooks) AO.hooks.push(paint);
  });
})();
