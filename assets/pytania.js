/* Filtrowanie na stronie zbiorczej z pytaniami. */
(function () {
  var items = Array.prototype.slice.call(document.querySelectorAll(".qlist details"));
  if (!items.length) return;
  var secs = Array.prototype.slice.call(document.querySelectorAll("section.lec"));
  var chips = Array.prototype.slice.call(document.querySelectorAll(".chip"));
  var search = document.getElementById("search");
  var clearBtn = document.getElementById("clear");
  var countEl = document.getElementById("count");
  var emptyEl = document.getElementById("empty");
  var resetEl = document.getElementById("reset");
  var total = items.length;

  var state = { set: "", lecture: "", type: "", q: "" };

  // "ą" -> "a" itd., żeby szukanie działało bez polskich znaków
  var FROM = "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ";
  var TO = "acelnoszzACELNOSZZ";
  function norm(s) {
    s = s.toLowerCase();
    var out = "";
    for (var i = 0; i < s.length; i++) {
      var j = FROM.indexOf(s[i]);
      out += j < 0 ? s[i] : TO[j];
    }
    return out;
  }

  items.forEach(function (d) {
    // textContent łapie treść pytania, warianty i odpowiedź — także w zwiniętym <details>
    d.dataset.text = norm(d.textContent.replace(/\s+/g, " "));
  });

  function apply() {
    var n = 0;
    items.forEach(function (d) {
      var ok =
        (!state.set || (" " + d.dataset.sets + " ").indexOf(" " + state.set + " ") >= 0) &&
        (!state.lecture || d.dataset.lecture === state.lecture) &&
        (!state.type || d.dataset.type === state.type) &&
        (!state.q || d.dataset.text.indexOf(state.q) >= 0);
      d.hidden = !ok;
      if (ok) n++;
    });
    secs.forEach(function (s) {
      s.hidden = !s.querySelector("details:not([hidden])");
    });
    countEl.textContent =
      n === total ? "Wszystkie " + total + " pytań" : "Pokazano " + n + " z " + total;
    emptyEl.hidden = n > 0;
    var filtered = !!(state.set || state.lecture || state.type || state.q);
    if (resetEl) resetEl.hidden = !filtered;
    if (clearBtn) clearBtn.hidden = !state.q;
  }

  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      var g = c.dataset.group;
      state[g] = c.dataset.value;
      chips.forEach(function (o) {
        if (o.dataset.group === g) o.setAttribute("aria-pressed", o === c ? "true" : "false");
      });
      apply();
    });
  });

  function setChip(group, value) {
    var hit = chips.filter(function (c) {
      return c.dataset.group === group && c.dataset.value === value;
    })[0];
    if (hit) hit.click();
  }

  if (search) {
    search.addEventListener("input", function () {
      state.q = norm(search.value.trim());
      apply();
    });
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      search.value = "";
      state.q = "";
      search.focus();
      apply();
    });
  }

  function resetAll() {
    if (search) search.value = "";
    state = { set: "", lecture: "", type: "", q: "" };
    chips.forEach(function (c) {
      c.setAttribute("aria-pressed", c.dataset.value === "" ? "true" : "false");
    });
    apply();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  ["reset", "reset2"].forEach(function (id) {
    var b = document.getElementById(id);
    if (b) b.addEventListener("click", resetAll);
  });

  var ex = document.getElementById("expand");
  if (ex)
    ex.addEventListener("click", function () {
      items.forEach(function (d) {
        if (!d.hidden) d.open = true;
      });
    });
  var col = document.getElementById("collapse");
  if (col)
    col.addEventListener("click", function () {
      items.forEach(function (d) {
        d.open = false;
      });
    });

  // pytania.html?w=3  /  ?z=2016  — wejście z konkretnego wykładu
  var p = new URLSearchParams(location.search);
  if (p.get("w")) setChip("lecture", p.get("w"));
  if (p.get("z")) setChip("set", p.get("z"));
  apply();
})();
