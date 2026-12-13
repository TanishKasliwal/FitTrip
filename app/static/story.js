"use strict";
/* Story mode: a tap-through recap of the user's trip. Uses helpers from app.js. */
(function () {
  const root = $("#story"), bars = $(".bars", root), stage = $(".stage", root), car = $(".car", root);
  const DUR = 6500;
  let slides = [], i = 0, elapsed = 0, last = 0, paused = false, raf = 0, opener = null, downAt = 0;

  const lastDays = n => Array.from({ length: n }, (_, k) => { const d = new Date(); d.setDate(d.getDate() - (n - 1 - k)); return iso(d); });

  function spark(ws) {
    const ys = ws.map(w => w.weight_kg); let lo = Math.min(...ys), hi = Math.max(...ys);
    if (hi - lo < .5) { lo -= .25; hi += .25; }
    const X = k => 8 + k / (ws.length - 1) * 284, Y = v => 10 + (1 - (v - lo) / (hi - lo)) * 90;
    const d = ws.map((w, k) => (k ? "L" : "M") + X(k).toFixed(1) + " " + Y(w.weight_kg).toFixed(1)).join("");
    return `<svg viewBox="0 0 300 110" class="spark" aria-hidden="true"><path class="draw" pathLength="1" d="${d}" fill="none" stroke="#ffb21e" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><circle cx="${X(ws.length - 1).toFixed(1)}" cy="${Y(ys.at(-1)).toFixed(1)}" r="5" fill="#ffb21e"/></svg>`;
  }

  function build(s, ws, week) {
    const first = s.name.split(" ")[0], w0 = ws[0], wN = ws.at(-1), delta = wN.weight_kg - w0.weight_kg;
    const dayN = Math.max(1, Math.round((parse(today()) - parse(w0.logged_on)) / 864e5) + 1);
    const t = week.at(-1), target = t.target.calories, logged = week.filter(d => d.meals.length);
    const avg = logged.length ? logged.reduce((a, d) => a + d.eaten.calories, 0) / logged.length : 0;
    return [
      () => `<div class="sl"><div class="big"><span class="cu" data-to="${dayN}">0</span></div><h2>${dayN === 1 ? "day into your trip" : "days into your trip"}</h2><p>${esc(first)}, you started at ${w0.weight_kg} kg on ${short(w0.logged_on)}. Tap to see where you are now.</p></div>`,

      () => ws.length < 2
        ? `<div class="sl"><h2>One weigh-in so far</h2><p>You are at ${wN.weight_kg} kg. Log again in a few days and your line will start to draw itself.</p></div>`
        : `<div class="sl"><div class="big"><span class="cu" data-dec="1" data-to="${Math.abs(delta).toFixed(1)}">0</span><small> kg</small></div><h2>${Math.abs(delta) < .05 ? "Holding steady" : delta < 0 ? "Down since you started" : "Up since you started"}</h2>${spark(ws)}<p>${w0.weight_kg} kg on ${short(w0.logged_on)}, ${wN.weight_kg} kg now.</p></div>`,

      () => `<div class="sl"><h2>${t.meals.length ? "Today's fuel" : "The tank is empty"}</h2><div class="gwrap">${calorieGauge(t.eaten.calories, target)}</div><p>${t.meals.length ? `${nf(t.eaten.calories)} of ${nf(target)} kcal so far, across ${t.meals.length} ${t.meals.length === 1 ? "meal" : "meals"}.` : "Nothing logged yet today. Your first meal moves the needle."}</p></div>`,

      () => {
        const cols = week.map(d => `<div class="wb ${d.date === today() ? "now" : ""}"><i style="--h:${(Math.min(d.eaten.calories / (target * 1.3), 1) * 100).toFixed(1)}%"></i><span>${parse(d.date).toLocaleDateString(undefined, { weekday: "narrow" })}</span></div>`).join("");
        return `<div class="sl">${logged.length ? `<div class="big"><span class="cu" data-to="${Math.round(avg)}">0</span><small> kcal a day</small></div><h2>Your average this week</h2>` : `<h2>A fresh week</h2>`}<div class="week">${cols}</div><p>${logged.length ? `You logged ${logged.length} of the last 7 days. The dashed line is your goal.` : "No meals logged in the last 7 days. Start today and this chart fills itself."}</p></div>`;
      },

      () => `<div class="sl"><h2>Your daily plan</h2><div class="gwrap sm">${bmiGauge(s.bmi, s.bmi_category)}</div><p>${nf(s.calorie_target)} kcal a day: ${s.macros.protein_g} g protein, ${s.macros.carbs_g} g carbs and ${s.macros.fat_g} g fat.</p></div>`,

      () => `<div class="sl"><h2>Keep the needle moving.</h2><p>Every meal you log and every weigh-in adds to this story.</p><div class="acts"><button class="btn" data-sact="meals">Log a meal</button><button class="ghost" data-sact="close">Close</button></div></div>`,
    ];
  }

  function play(sl) {
    sl.querySelectorAll(".needle").forEach(n => { n.style.transform = `rotate(${n.dataset.a}deg)`; });
    sl.querySelectorAll(".fill,.draw").forEach(p => { p.style.strokeDashoffset = 0; });
    sl.querySelectorAll(".cu").forEach(el => countUp(el, Number(el.dataset.to), Number(el.dataset.dec || 0)));
  }

  function go(n) {
    i = Math.max(0, Math.min(n, slides.length - 1)); elapsed = 0;
    [...bars.children].forEach((b, k) => { b.firstElementChild.style.width = k < i ? "100%" : "0"; });
    stage.innerHTML = slides[i]();
    const sl = stage.firstElementChild;
    requestAnimationFrame(() => requestAnimationFrame(() => { sl.classList.add("in"); play(sl); }));
  }

  function tick(now) {
    if (root.hidden) return;
    if (!paused) elapsed += now - last;
    last = now;
    const final = i === slides.length - 1, auto = !reduced();
    const p = final ? 1 : auto ? Math.min(elapsed / DUR, 1) : 0;
    bars.children[i].firstElementChild.style.width = p * 100 + "%";
    car.style.setProperty("--p", ((i + p) / slides.length).toFixed(4));
    if (!final && auto && p >= 1) go(i + 1);
    raf = requestAnimationFrame(tick);
  }

  async function open() {
    opener = document.activeElement;
    try {
      const week = await Promise.all(lastDays(7).map(d => api(`/users/${state.id}/daily?day=${d}`)));
      slides = build(state.summary, state.weights, week);
    } catch (err) { toast(err.message, true); return; }
    bars.innerHTML = slides.map(() => "<span><i></i></span>").join("");
    root.hidden = false; document.body.style.overflow = "hidden"; root.focus();
    go(0); last = performance.now(); raf = requestAnimationFrame(tick);
  }

  function close() {
    cancelAnimationFrame(raf); root.hidden = true; document.body.style.overflow = "";
    if (opener && opener.focus) opener.focus();
  }

  root.addEventListener("pointerdown", e => { if (e.target.closest("button")) return; paused = true; downAt = performance.now(); });
  root.addEventListener("pointerup", e => {
    if (e.target.closest("button")) return;
    paused = false;
    if (performance.now() - downAt < 250) go(e.clientX / window.innerWidth < .33 ? i - 1 : i + 1);
  });
  root.addEventListener("pointercancel", () => { paused = false; });
  root.addEventListener("click", e => {
    const a = e.target.closest("[data-sact]");
    if (!a) return;
    close();
    if (a.dataset.sact === "meals") { state.view = "meals"; render(); }
  });
  $(".x", root).addEventListener("click", close);
  document.addEventListener("keydown", e => {
    if (root.hidden) return;
    if (e.key === "Escape") close();
    if (e.key === "ArrowRight") go(i + 1);
    if (e.key === "ArrowLeft") go(i - 1);
  });

  window.openStory = open;
})();
