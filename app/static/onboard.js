"use strict";
/* Three-step setup with a live gauge that previews the daily calorie target. */
(function () {
  const form = $("#ob"), steps = [...form.querySelectorAll(".step")], segs = form.querySelectorAll(".steps span");
  const MIN = 1000, MAX = 4000;
  const MULT = { sedentary: 1.2, light: 1.375, moderate: 1.55, active: 1.725, very_active: 1.9 };
  const ADJ = { lose: -500, maintain: 0, gain: 300 };
  const GOAL = { lose: "lose about half a kilo a week", maintain: "stay where you are", gain: "gain steadily" };
  const defaults = steps.map(s => [$("h1", s).textContent, $(".sub", s) ? $(".sub", s).textContent : null]);
  let cur = 0, shown = 0, raf = 0;

  // same formulas as the server (Mifflin-St Jeor); the server stays the source of truth
  function estimate(f) {
    const age = +f.age, h = +f.height_cm, w = +f.weight_kg;
    if (!(age > 0 && h > 0 && w > 0)) return null;
    const bmr = 10 * w + 6.25 * h - 5 * age + (f.sex === "male" ? 5 : -161);
    return Math.max(Math.round(bmr * MULT[f.activity_level]) + ADJ[f.goal], f.sex === "male" ? 1500 : 1200);
  }

  $("#onboard").classList.add("go");
  $("#dialbox").innerHTML = ringSVG(0, `<text class="gv" id="dnum" x="130" y="140" text-anchor="middle">--</text><text class="gt" x="130" y="164" text-anchor="middle">calories a day</text>`, false, 4);
  const segEls = [...$("#dialbox").querySelectorAll(".seg")];

  function tween(to) {
    cancelAnimationFrame(raf);
    const from = shown, t0 = performance.now(), ms = reduced() ? 0 : 600;
    (function s(t) {
      const p = ms ? Math.min((t - t0) / ms, 1) : 1;
      shown = from + (to - from) * (1 - Math.pow(1 - p, 3));
      $("#dnum").textContent = to ? nf(shown) : "--";
      if (p < 1) raf = requestAnimationFrame(s);
    })(t0);
  }

  function update() {
    const f = Object.fromEntries(new FormData(form)), t = estimate(f);
    const frac = t ? Math.min(Math.max((t - MIN) / (MAX - MIN), 0), 1) : 0;
    const lit = t ? Math.round(frac * segEls.length) : 0;
    segEls.forEach((el, k) => el.classList.toggle("on", k < lit));
    tween(t || 0);
    $("#dialnote").textContent = t ? `About ${nf(t)} calories a day to ${GOAL[f.goal]}.` : "Fill in your details and watch your daily target appear.";
  }

  const stepOk = k => [...steps[k].querySelectorAll("input")].every(i => i.type === "radio" || i.checkValidity());
  function check(k) {
    const bad = [...steps[k].querySelectorAll("input")].find(i => i.type !== "radio" && !i.checkValidity());
    if (bad) { bad.reportValidity(); return false; }
    return true;
  }
  function show(n) {
    cur = n;
    steps.forEach((s, k) => { s.hidden = k !== n; });
    segs.forEach((s, k) => s.classList.toggle("on", k <= n));
    const inp = steps[n].querySelector("input:not([type=radio])");
    if (inp) inp.focus({ preventScroll: true });
  }
  function next() {
    if (!check(cur)) return;
    if (cur === 0) {
      const first = form.elements.name.value.trim().split(" ")[0];
      $("h1", steps[1]).textContent = `Nice to meet you, ${first}`;
    }
    show(cur + 1);
  }

  async function startDemo(btn) {
    btn.disabled = true;
    try {
      const u = await api("/demo", { method: "POST" });
      state.id = u.id; store.set("fittrip_user", u.id);
      state.view = "today"; state.day = today();
      $("#onboard").hidden = true; $("#app").hidden = false;
      render();
    } catch (err) { toast(err.message, true); btn.disabled = false; }
  }

  form.addEventListener("click", e => {
    if (e.target.closest("[data-demo]")) startDemo(e.target.closest("[data-demo]"));
    else if (e.target.closest("[data-next]")) next();
    else if (e.target.closest("[data-back]")) show(cur - 1);
  });
  form.addEventListener("keydown", e => {
    if (e.key === "Enter" && cur < steps.length - 1 && e.target.tagName === "INPUT") { e.preventDefault(); next(); }
  });
  form.addEventListener("input", update);
  form.addEventListener("change", update);
  form.addEventListener("submit", e => {          // capture phase: stop before app.js if something is missing
    const bad = steps.findIndex((_, k) => !stepOk(k));
    if (bad >= 0) { e.preventDefault(); e.stopImmediatePropagation(); show(bad); check(bad); }
  }, true);

  window.resetOnboard = () => {
    form.reset();
    steps.forEach((s, k) => { $("h1", s).textContent = defaults[k][0]; });
    show(0); update();
  };
  update();
})();
