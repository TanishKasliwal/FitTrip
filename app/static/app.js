"use strict";

/* ---------- helpers ---------- */
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
const nf = n => Math.round(n).toLocaleString();
const iso = d => d.toLocaleDateString("en-CA");
const today = () => iso(new Date());
const parse = s => new Date(s + "T00:00:00");
const short = s => parse(s).toLocaleDateString(undefined, { day: "numeric", month: "short" });
const store = {
  get(k) { try { return localStorage.getItem(k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch {} },
  del(k) { try { localStorage.removeItem(k); } catch {} },
};
const reduced = () => window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

const state = { id: Number(store.get("fittrip_user")) || null, view: "today", day: today(), foods: [], summary: null, weights: [] };
const view = $("#view");

async function api(path, opts = {}) {
  const res = await fetch(path, {
    method: opts.method || "GET",
    headers: { "Content-Type": "application/json" },
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  });
  let data = null;
  try { data = await res.json(); } catch {}
  if (!res.ok) {
    const err = new Error(data && typeof data.detail === "string" ? data.detail : "Please check the values you entered.");
    err.status = res.status;
    throw err;
  }
  return data;
}

let toastTimer;
function toast(msg, bad) {
  const t = $("#toast");
  t.textContent = msg;
  t.className = "show" + (bad ? " bad" : "");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.className = ""; }, 2800);
}

function countUp(el, to, dec = 0, ms = 1100) {
  const fmt = v => v.toLocaleString(undefined, { minimumFractionDigits: dec, maximumFractionDigits: dec });
  if (reduced()) { el.textContent = fmt(to); return; }
  const t0 = performance.now();
  (function step(t) {
    const p = Math.min((t - t0) / ms, 1), e = 1 - Math.pow(1 - p, 3);
    el.textContent = fmt(to * e);
    if (p < 1) requestAnimationFrame(step);
  })(t0);
}

/* ---------- gauges ---------- */
const pol = (cx, cy, r, a) => { const t = a * Math.PI / 180; return [cx + r * Math.sin(t), cy - r * Math.cos(t)]; };
const arc = (cx, cy, r, a0, a1) => {
  const [x0, y0] = pol(cx, cy, r, a0), [x1, y1] = pol(cx, cy, r, a1);
  return `M${x0.toFixed(1)} ${y0.toFixed(1)}A${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`;
};
const A0 = -120, A1 = 120;

function calorieGauge(eaten, target) {
  const max = target * 1.2, ang = v => A0 + (A1 - A0) * Math.min(Math.max(v, 0) / max, 1);
  const aT = ang(target), aE = ang(eaten), over = eaten > target;
  let ticks = "";
  for (let i = 0; i <= 12; i++) {
    const a = A0 + (A1 - A0) * i / 12, major = i % 5 === 0;
    const [x0, y0] = pol(150, 150, major ? 90 : 98, a), [x1, y1] = pol(150, 150, 108, a);
    ticks += `<line x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${x1.toFixed(1)}" y2="${y1.toFixed(1)}" stroke="${i > 10 ? "#ff5a47" : "#8fa3b3"}" stroke-width="${major ? 2.5 : 1.5}"/>`;
    if (major) { const [tx, ty] = pol(150, 150, 74, a); ticks += `<text class="tl" x="${tx.toFixed(1)}" y="${(ty + 4).toFixed(1)}" text-anchor="middle">${nf(i * target / 10)}</text>`; }
  }
  const left = Math.round(target - eaten);
  return `<svg viewBox="0 0 300 250" role="img" aria-label="${nf(eaten)} of ${nf(target)} calories eaten today">
    <path d="${arc(150, 150, 120, A0, aT)}" fill="none" stroke="#223a4b" stroke-width="10" stroke-linecap="round"/>
    <path d="${arc(150, 150, 120, aT, A1)}" fill="none" stroke="#4a2623" stroke-width="10" stroke-linecap="round"/>
    ${eaten > 0 ? `<path class="fill" pathLength="1" d="${arc(150, 150, 120, A0, Math.min(aE, aT))}" fill="none" stroke="#ffb21e" stroke-width="10" stroke-linecap="round"/>` : ""}
    ${over ? `<path class="fill" style="transition-delay:.9s" pathLength="1" d="${arc(150, 150, 120, aT, aE)}" fill="none" stroke="#ff5a47" stroke-width="10" stroke-linecap="round"/>` : ""}
    ${ticks}
    <g class="needle" data-a="${aE}" style="transform:rotate(${A0}deg)"><line x1="150" y1="156" x2="150" y2="50" stroke="#ffb21e" stroke-width="3" stroke-linecap="round"/></g>
    <circle cx="150" cy="150" r="10" fill="#ffb21e"/><circle cx="150" cy="150" r="4" fill="#0e1a24"/>
    <text class="gv" x="150" y="206" text-anchor="middle"><tspan class="cu" data-to="${Math.round(eaten)}">0</tspan></text>
    <text class="gt" x="150" y="224" text-anchor="middle">calories eaten</text>
    <text class="gt" x="150" y="242" text-anchor="middle" fill="${over ? "#ff5a47" : "#8fa3b3"}" style="${over ? "fill:#ff5a47" : ""}">${over ? nf(-left) + " over your " + nf(target) + " goal" : nf(left) + " left of " + nf(target)}</text>
  </svg>`;
}

function bmiGauge(bmi, cat) {
  const lo = 15, hi = 40, ang = v => A0 + (A1 - A0) * (Math.min(Math.max(v, lo), hi) - lo) / (hi - lo);
  const zones = [[lo, 18.5, "#4fb3ff"], [18.5, 25, "#35d6a8"], [25, 30, "#ffb21e"], [30, hi, "#ff5a47"]]
    .map(([a, b, c]) => `<path d="${arc(100, 100, 74, ang(a) + .8, ang(b) - .8)}" fill="none" stroke="${c}" stroke-width="9"/>`).join("");
  return `<svg viewBox="0 0 200 190" role="img" aria-label="BMI ${bmi}, ${cat}">
    ${zones}
    <g class="needle sm" data-a="${ang(bmi)}" style="transform:rotate(${A0}deg)"><line x1="100" y1="104" x2="100" y2="40" stroke="#e9eef2" stroke-width="2.5" stroke-linecap="round"/></g>
    <circle cx="100" cy="100" r="7" fill="#e9eef2"/><circle cx="100" cy="100" r="3" fill="#0e1a24"/>
    <text class="gv" style="font-size:34px" x="100" y="150" text-anchor="middle"><tspan class="cu" data-dec="1" data-to="${bmi}">0</tspan></text>
    <text class="gt" x="100" y="170" text-anchor="middle">BMI, ${esc(cat.toLowerCase())}</text>
  </svg>`;
}

function tube(label, eaten, target, color) {
  const p = Math.min(eaten / Math.max(target, 1), 1) * 100;
  return `<div class="tube"><div class="bar" aria-hidden="true"><i style="--h:${p.toFixed(1)}%;background:${color}"></i></div>
    <strong class="num">${nf(eaten)} g</strong><span>${label}</span><small>of ${nf(target)} g</small></div>`;
}

/* ---------- weight chart ---------- */
function geo(ws) {
  const W = 600, H = 230, L = 40, R = 14, T = 16, B = 28, ys = ws.map(w => w.weight_kg);
  let lo = Math.min(...ys), hi = Math.max(...ys);
  if (hi - lo < 1) { lo -= .5; hi += .5; }
  const pad = (hi - lo) * .2; lo -= pad; hi += pad;
  return { W, H, L, R, T, B, lo, hi,
    X: i => L + i / (ws.length - 1) * (W - L - R),
    Y: v => T + (1 - (v - lo) / (hi - lo)) * (H - T - B) };
}

function chart(ws) {
  if (ws.length < 2) return `<p class="empty">Log your weight on two different days to see a trend.</p>`;
  const g = geo(ws), pts = ws.map((w, i) => [g.X(i), g.Y(w.weight_kg)]);
  const line = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join("");
  const base = g.H - g.B;
  let grid = "";
  for (let k = 0; k <= 3; k++) {
    const v = g.lo + (g.hi - g.lo) * k / 3, y = g.Y(v);
    grid += `<line class="gl" x1="${g.L}" x2="${g.W - g.R}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}"/><text class="ax" x="${g.L - 6}" y="${(y + 4).toFixed(1)}" text-anchor="end">${v.toFixed(1)}</text>`;
  }
  return `<div class="chart"><svg viewBox="0 0 ${g.W} ${g.H}" role="img" aria-label="Weight over time">
    <defs><linearGradient id="wf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb21e" stop-opacity=".35"/><stop offset="1" stop-color="#ffb21e" stop-opacity="0"/></linearGradient></defs>
    ${grid}
    <path d="${line}L${pts.at(-1)[0].toFixed(1)} ${base}L${g.L} ${base}Z" fill="url(#wf)"/>
    <path class="draw" pathLength="1" d="${line}" fill="none" stroke="#ffb21e" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
    <text class="ax" x="${g.L}" y="${g.H - 8}">${short(ws[0].logged_on)}</text>
    <text class="ax" x="${g.W - g.R}" y="${g.H - 8}" text-anchor="end">${short(ws.at(-1).logged_on)}</text>
    <g class="cross"><line y1="${g.T}" y2="${base}" stroke="#8fa3b3" stroke-dasharray="3 4"/><circle r="5" fill="#ffb21e" stroke="#0e1a24" stroke-width="2"/></g>
  </svg><div class="tip"></div></div>`;
}

function bindChart(ws) {
  const box = $(".chart", view);
  if (!box) return;
  const g = geo(ws), svg = $("svg", box), cross = $(".cross", box), tip = $(".tip", box);
  const ln = $("line", cross), dot = $("circle", cross);
  const move = e => {
    const r = svg.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * g.W;
    let best = 0, bd = Infinity;
    ws.forEach((_, i) => { const d = Math.abs(g.X(i) - x); if (d < bd) { bd = d; best = i; } });
    const px = g.X(best), py = g.Y(ws[best].weight_kg);
    ln.setAttribute("x1", px); ln.setAttribute("x2", px);
    dot.setAttribute("cx", px); dot.setAttribute("cy", py);
    cross.style.opacity = 1;
    tip.textContent = `${ws[best].weight_kg} kg on ${short(ws[best].logged_on)}`;
    tip.style.left = px / g.W * r.width + "px";
    tip.style.top = py / g.H * r.height + "px";
    tip.style.opacity = 1;
  };
  box.addEventListener("pointermove", move);
  box.addEventListener("pointerdown", move);
  box.addEventListener("pointerleave", () => { cross.style.opacity = 0; tip.style.opacity = 0; });
}

/* ---------- views ---------- */
const greet = () => { const h = new Date().getHours(); return h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening"; };
const mealRow = m => `<div class="row"><span>${esc(cap(m.food_name))} <small>${nf(m.grams)} g</small></span><strong class="num">${nf(m.calories)} kcal</strong></div>`;

async function viewToday() {
  const s = state.summary, d = await api(`/users/${state.id}/daily?day=${today()}`);
  const first = s.name.split(" ")[0];
  view.innerHTML = `
    <header class="head"><div><h1>${greet()}, ${esc(first)}</h1><p class="sub">${new Date().toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" })}</p></div>
      <div class="acts"><button class="ghost" data-story>Play your story</button><button class="btn" data-go="meals">Log a meal</button></div></header>
    <section class="cluster" aria-label="Today at a glance">
      <div>${bmiGauge(s.bmi, s.bmi_category)}</div>
      <div class="g-main">${calorieGauge(d.eaten.calories, d.target.calories)}</div>
      <div class="tubes">${tube("Protein", d.eaten.protein_g, d.target.protein_g, "#4fb3ff")}${tube("Carbs", d.eaten.carbs_g, d.target.carbs_g, "#35d6a8")}${tube("Fat", d.eaten.fat_g, d.target.fat_g, "#ffd166")}</div>
    </section>
    <div class="cols">
      <section class="panel"><h2>Weight over time</h2>${chart(state.weights)}</section>
      <section class="panel"><h2>Today's meals</h2>${d.meals.length ? d.meals.map(mealRow).join("") : `<p class="empty">Nothing logged yet. Add your first meal to move the needle.</p>`}</section>
    </div>`;
  bindChart(state.weights);
}

async function viewMeals() {
  const d = await api(`/users/${state.id}/daily?day=${state.day}`), isToday = state.day === today();
  const e = d.eaten.calories, t = d.target.calories, pct = Math.min(e / t * 100, 100);
  const label = isToday ? "Today" : parse(state.day).toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" });
  view.innerHTML = `
    <header class="head"><h1>Meals</h1>
      <div class="day"><button class="ghost" data-day="-1" aria-label="Previous day">&lsaquo;</button><strong>${label}</strong><button class="ghost" data-day="1" aria-label="Next day" ${isToday ? "disabled" : ""}>&rsaquo;</button></div></header>
    <div class="stack">
      <section class="panel"><h2>Add a meal</h2>
        <form id="meal" class="addform">
          <label>Food<select name="food">${state.foods.map(f => `<option value="${esc(f)}">${esc(cap(f))}</option>`).join("")}</select></label>
          <label>Amount (grams)<input name="grams" type="number" min="1" max="5000" step="1" value="100" required inputmode="numeric"></label>
          <button class="btn" type="submit">Add meal</button>
        </form>
        <div class="chips" aria-label="Quick amounts">${[50, 100, 150, 200, 300].map(g => `<button type="button" data-g="${g}">${g} g</button>`).join("")}</div>
      </section>
      <section class="panel"><h2>${isToday ? "Eaten today" : "Eaten on " + label}</h2>
        <div class="row"><span class="num"><strong>${nf(e)}</strong> of ${nf(t)} kcal</span><span class="${t - e < 0 ? "up" : ""}">${t - e < 0 ? nf(e - t) + " over" : nf(t - e) + " left"}</span></div>
        <div class="meter ${e > t ? "over" : ""}"><i style="width:${pct.toFixed(1)}%"></i></div>
        ${d.meals.length ? d.meals.map(mealRow).join("") : `<p class="empty" style="margin-top:10px">No meals logged for this day.</p>`}
      </section>
    </div>`;
}

async function viewWeight() {
  const ws = state.weights, latest = ws.at(-1).weight_kg;
  const rows = ws.map((w, i) => {
    const d = i ? w.weight_kg - ws[i - 1].weight_kg : null;
    const delta = d === null || Math.abs(d) < 0.05 ? "" : `<small class="${d > 0 ? "up" : "down"}">${d > 0 ? "+" : "-"}${Math.abs(d).toFixed(1)} kg</small>`;
    return `<div class="row"><span>${parse(w.logged_on).toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" })}</span><span><strong class="num">${w.weight_kg} kg</strong> ${delta}</span></div>`;
  }).reverse().join("");
  view.innerHTML = `
    <header class="head"><h1>Weight</h1></header>
    <div class="stack">
      <section class="panel"><h2>Weight over time</h2>${chart(ws)}</section>
      <section class="panel"><h2>Log your weight</h2>
        <form id="wlog" class="addform">
          <label>Weight (kg)<input name="w" type="number" min="25" max="300" step="0.1" value="${latest}" required inputmode="decimal"></label>
          <label>Date<input name="d" type="date" value="${today()}" max="${today()}" required></label>
          <button class="btn" type="submit">Save weight</button>
        </form></section>
      <section class="panel"><h2>History</h2>${rows}</section>
    </div>`;
  bindChart(ws);
}

async function viewProfile() {
  const s = state.summary;
  view.innerHTML = `
    <header class="head"><h1>${esc(s.name)}</h1></header>
    <div class="cols">
      <section class="panel"><h2>Your numbers</h2>
        <div class="row"><span>Current weight</span><strong class="num">${s.weight_kg} kg</strong></div>
        <div class="row"><span>BMI</span><strong class="num">${s.bmi} (${esc(s.bmi_category)})</strong></div>
        <div class="row"><span>Resting burn (BMR)</span><strong class="num">${nf(s.bmr)} kcal</strong></div>
        <div class="row"><span>Daily burn (TDEE)</span><strong class="num">${nf(s.tdee)} kcal</strong></div>
        <div class="row"><span>Daily calorie target</span><strong class="num">${nf(s.calorie_target)} kcal</strong></div>
        <div class="row"><span>Protein, carbs, fat</span><strong class="num">${s.macros.protein_g}, ${s.macros.carbs_g}, ${s.macros.fat_g} g</strong></div>
      </section>
      <section class="panel"><h2>How your targets work</h2>
        <p class="sub">We estimate the calories your body burns at rest, scale that by how active you are, then adjust for your goal. Protein is set by body weight, fat takes a quarter of your calories, and carbs fill the rest.</p>
        <p class="sub" style="margin-top:12px">These are estimates for general fitness, not medical advice.</p>
        <button class="ghost" id="reset" style="margin-top:18px">Start over with a new profile</button>
      </section>
    </div>`;
}

const views = { today: viewToday, meals: viewMeals, weight: viewWeight, profile: viewProfile };

let ignited = false;
function animate() {
  const needles = view.querySelectorAll(".needle");
  const settle = () => needles.forEach(n => { n.style.transform = `rotate(${n.dataset.a}deg)`; });
  requestAnimationFrame(() => requestAnimationFrame(() => {
    view.classList.add("go");
    view.querySelectorAll(".fill,.draw").forEach(p => { p.style.strokeDashoffset = 0; });
    if (!ignited && needles.length && !reduced()) {
      ignited = true;   // like a car starting up: needles sweep to the top, then settle
      needles.forEach(n => { n.style.transform = `rotate(${A1}deg)`; });
      setTimeout(settle, 1000);
    } else settle();
  }));
  view.querySelectorAll(".cu").forEach(el => countUp(el, Number(el.dataset.to), Number(el.dataset.dec || 0)));
}

async function render() {
  document.querySelectorAll(".rail button[data-view]").forEach(b => b.classList.toggle("on", b.dataset.view === state.view));
  try {
    [state.summary, state.weights] = await Promise.all([api(`/users/${state.id}/summary`), api(`/users/${state.id}/weights`)]);
    view.classList.remove("go");
    await views[state.view]();
    animate();
  } catch (err) {
    if (err.status === 404) { resetProfile("We could not find your profile. Please set it up again."); }
    else toast(err.message, true);
  }
}

function resetProfile(msg) {
  store.del("fittrip_user"); state.id = null;
  $("#app").hidden = true; $("#onboard").hidden = false;
  if (msg) toast(msg, true);
}

/* ---------- events ---------- */
document.querySelectorAll(".rail button[data-view]").forEach(b => b.addEventListener("click", () => {
  state.view = b.dataset.view; render(); view.focus({ preventScroll: true });
}));

view.addEventListener("click", e => {
  const go = e.target.closest("[data-go]"), dayBtn = e.target.closest("[data-day]"), chip = e.target.closest("[data-g]");
  if (go) { state.view = go.dataset.go; render(); }
  if (dayBtn && !dayBtn.disabled) { const d = parse(state.day); d.setDate(d.getDate() + Number(dayBtn.dataset.day)); state.day = iso(d); render(); }
  if (chip) { $("input[name=grams]", view).value = chip.dataset.g; }
  if (e.target.closest("[data-story]")) openStory();
  if (e.target.id === "reset" && confirm("Start over? Your current profile will be disconnected from this device.")) resetProfile();
});

view.addEventListener("submit", async e => {
  e.preventDefault();
  const f = new FormData(e.target), btn = $("button[type=submit]", e.target);
  btn.disabled = true;
  try {
    if (e.target.id === "meal") {
      const m = await api(`/users/${state.id}/meals`, { method: "POST", body: { food_name: f.get("food"), grams: Number(f.get("grams")), eaten_on: state.day } });
      toast(`${cap(m.food_name)} added: ${nf(m.calories)} kcal`);
    } else if (e.target.id === "wlog") {
      await api(`/users/${state.id}/weights`, { method: "POST", body: { weight_kg: Number(f.get("w")), logged_on: f.get("d") } });
      toast("Weight saved");
    }
    await render();
  } catch (err) { toast(err.message, true); btn.disabled = false; }
});

$("#ob").addEventListener("submit", async e => {
  e.preventDefault();
  const f = Object.fromEntries(new FormData(e.target)), btn = $("button[type=submit]", e.target);
  btn.disabled = true;
  try {
    const u = await api("/users", { method: "POST", body: { name: f.name.trim(), sex: f.sex, age: Number(f.age), height_cm: Number(f.height_cm), activity_level: f.activity_level, goal: f.goal } });
    await api(`/users/${u.id}/weights`, { method: "POST", body: { weight_kg: Number(f.weight_kg), logged_on: today() } });
    state.id = u.id; store.set("fittrip_user", u.id);
    state.view = "today"; state.day = today();
    $("#onboard").hidden = true; $("#app").hidden = false;
    render();
  } catch (err) { toast(err.message, true); }
  finally { btn.disabled = false; }
});

(async function boot() {
  try { state.foods = await api("/foods"); } catch {}
  if (state.id) { $("#app").hidden = false; render(); } else { $("#onboard").hidden = false; }
})();
