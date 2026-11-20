(function () {
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  // motyw
  var root = document.documentElement;
  var theme = store.get("theme");
  if (theme) root.setAttribute("data-theme", theme);
  var tbtn = document.getElementById("theme");
  if (tbtn) tbtn.addEventListener("click", function () {
    var dark = root.getAttribute("data-theme") === "dark" ||
      (!root.getAttribute("data-theme") && matchMedia("(prefers-color-scheme: dark)").matches);
    var next = dark ? "light" : "dark";
    root.setAttribute("data-theme", next); store.set("theme", next);
  });

  // tryb powtórki — tylko ⭐
  var rbtn = document.getElementById("review");
  if (rbtn) {
    var setReview = function (on) {
      document.body.classList.toggle("review", on);
      rbtn.setAttribute("aria-pressed", on ? "true" : "false");
      store.set("review", on ? "1" : "0");
    };
    setReview(store.get("review") === "1");
    rbtn.addEventListener("click", function () { setReview(!document.body.classList.contains("review")); });
  }

  // pasek postępu + aktywna pozycja spisu treści
  var bar = document.querySelector(".progress");
  var links = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
  var targets = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
  function onScroll() {
    var h = document.documentElement;
    if (bar) bar.style.width = (100 * h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight)) + "%";
    var cur = -1;
    targets.forEach(function (t, i) { if (t && t.offsetParent !== null && t.getBoundingClientRect().top < 120) cur = i; });
    links.forEach(function (a, i) { a.classList.toggle("active", i === cur); });
  }
  if (bar || links.length) { addEventListener("scroll", onScroll, { passive: true }); onScroll(); }
})();
