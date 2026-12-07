import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type Method = "feddyn" | "prox50" | "fedavg";
interface MethodRun { rounds_to_target_avg: number; rounds_to_target_server: number; acc_avg: number[]; source: string }
interface SeedRun { seed: number; methods: Record<Method, MethodRun>; d_prox50_minus_feddyn: number }
interface Data extends StudyData { target: number; claim_ids: string[]; seeds: SeedRun[] }

const METHODS: Method[] = ["feddyn", "prox50", "fedavg"];
const LABEL: Record<Method, string> = { feddyn: "FedDyn", prox50: "prox50 (no linear term)", fedavg: "FedAvg" };
const PREFS_KEY = "feddyn-ablation-prefs";
const SVGNS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const W = 640, H = 320, L = 16, R = 16, T = 28, B = 28;
const X_MAX = 90, Y_MIN = 0.9, Y_MAX = 0.98;
const x = (round: number) => L + ((round - 1) / (X_MAX - 1)) * (W - L - R);
const y = (acc: number) => T + (1 - (Math.max(Y_MIN, Math.min(Y_MAX, acc)) - Y_MIN) / (Y_MAX - Y_MIN)) * (H - T - B);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function render(data: Data): void {
  const prefs = readPrefs(PREFS_KEY, { seed: 1 });
  let current = data.seeds.find((s) => s.seed === prefs.seed) ?? data.seeds[0];
  app.replaceChildren();

  const group = el("div", { class: "seeds", role: "radiogroup", "aria-labelledby": "seed-legend" });
  group.append(el("p", { id: "seed-legend", class: "legend-label" }, "Cohort seed"));
  const buttons = data.seeds.map((s) => {
    const b = el("button", { type: "button", class: "seed", role: "radio", "data-seed": String(s.seed) }, `Seed ${s.seed}`);
    b.addEventListener("click", () => select(s));
    b.addEventListener("keydown", (e) => {
      const i = data.seeds.indexOf(s);
      const step = e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 0;
      if (!step) return;
      e.preventDefault();
      const next = data.seeds[(i + step + data.seeds.length) % data.seeds.length];
      select(next);
      buttons[data.seeds.indexOf(next)].focus();
    });
    return b;
  });
  group.append(...buttons);

  const bench = el("div", { class: "workbench" });
  const chartCol = el("div");
  const wrap = el("div", { class: "chart-wrap scroll-region", role: "region", "aria-label": "Accuracy per round chart", tabindex: "0" });
  const chart = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-desc" }) as SVGSVGElement;
  wrap.append(chart);
  const caption = el("p", { id: "chart-desc", class: "chart-caption" });
  const legend = el("ul", { class: "legend" });
  for (const m of METHODS) {
    const li = el("li");
    li.append(el("span", { class: `swatch ${m}`, "aria-hidden": "true" }), document.createTextNode(LABEL[m]));
    legend.append(li);
  }
  const controls = el("div", { class: "controls" });
  const play = el("button", { id: "play", type: "button", class: "quiet" }, "Replay rounds");
  const pause = el("button", { id: "pause", type: "button", class: "quiet" }, "Pause");
  const playstate = el("p", { id: "playstate", role: "status" }, "paused");
  if (reducedMotion.matches) { play.hidden = true; pause.hidden = true; playstate.textContent = "Replay is off because reduced motion is on; the full traces are shown"; }
  controls.append(play, pause, playstate);
  chartCol.append(wrap, legend, caption, controls);

  const evidence = el("div", { class: "evidence" });
  bench.append(chartCol, evidence);
  app.append(group, bench);

  let shown = 0;
  const playback = new Playback(X_MAX, 40, (i) => { shown = i + 1; draw(); }, (s) => { playstate.textContent = s; });
  play.addEventListener("click", () => { if (shown >= maxRound()) playback.reset(); playback.play(); });
  pause.addEventListener("click", () => playback.pause());

  function maxRound(): number { return Math.max(...METHODS.map((m) => current.methods[m].rounds_to_target_avg)); }

  function draw(): void {
    chart.replaceChildren();
    chart.append(svg("rect", { x: 0, y: 0, width: W, height: H, fill: "none" }));
    chart.append(svg("line", { x1: L, x2: W - R, y1: H - B, y2: H - B, stroke: "currentColor", "stroke-opacity": 0.25 }));
    const ty = y(data.target);
    chart.append(svg("line", { x1: L, x2: W - R, y1: ty, y2: ty, stroke: "currentColor", "stroke-opacity": 0.45, "stroke-dasharray": "2 4" }));
    chart.append(svg("text", { x: L, y: ty - 8, "font-size": 13, fill: "currentColor", "font-family": "Menlo, monospace" }, "97.2% target"));
    chart.append(svg("text", { x: W - R, y: H - 8, "font-size": 13, fill: "currentColor", "text-anchor": "end", "font-family": "Gill Sans, sans-serif" }, "rounds"));
    const order: Method[] = ["fedavg", "prox50", "feddyn"];
    for (const m of order) {
      const run = current.methods[m];
      const upto = Math.min(shown, run.rounds_to_target_avg);
      const pts = run.acc_avg.slice(0, upto).map((a, i) => `${x(i + 1).toFixed(1)},${y(a).toFixed(1)}`).join(" ");
      const color = m === "feddyn" ? "var(--accent)" : m === "prox50" ? "var(--prox)" : "var(--avg)";
      if (upto > 1) chart.append(svg("polyline", { points: pts, fill: "none", stroke: color, "stroke-width": m === "feddyn" ? 2.5 : 1.75, "stroke-dasharray": m === "prox50" ? "6 4" : "none", "stroke-linejoin": "round" }));
      if (shown >= run.rounds_to_target_avg) {
        const cx = x(run.rounds_to_target_avg);
        chart.append(svg("line", { x1: cx, x2: cx, y1: ty - 9, y2: ty + 9, stroke: color, "stroke-width": 3 }));
        const below = m === "prox50";
        chart.append(svg("text", { x: cx, y: below ? ty + 24 : ty - 14, "text-anchor": "middle", "font-size": 13, fill: color, "font-family": "Menlo, monospace" }, String(run.rounds_to_target_avg)));
      }
    }
  }

  function select(s: SeedRun): void {
    playback.pause();
    current = s;
    writePrefs(PREFS_KEY, { seed: s.seed });
    buttons.forEach((b, i) => { const on = data.seeds[i] === s; b.setAttribute("aria-checked", String(on)); b.tabIndex = on ? 0 : -1; });
    shown = X_MAX;
    draw();
    const r = (m: Method) => s.methods[m].rounds_to_target_avg;
    caption.textContent = `Seed ${s.seed}: test accuracy of the active-client average model per round, y axis clipped to the top of the range. Each trace stops at a cut on the 97.2% line, the round it first reached the target.`;
    evidence.replaceChildren();
    evidence.append(el("h3", {}, `Seed ${s.seed}, rounds to 97.2%`));
    const summary = el("p", { id: "summary" }, `Seed ${s.seed}: FedDyn ${r("feddyn")} rounds, prox50 ${r("prox50")}, FedAvg ${r("fedavg")}`);
    const dl = el("dl", { class: "pair-list" });
    const pair = (k: string, v: string, cut = false) => { dl.append(el("dt", {}, k), el("dd", cut ? { class: "cut" } : {}, v)); };
    pair("FedDyn", `${r("feddyn")} rounds`, true);
    pair("prox50 (no linear term)", `${r("prox50")} rounds`);
    pair("FedAvg", `${r("fedavg")} rounds`);
    pair("prox50 minus FedDyn", `${s.d_prox50_minus_feddyn} rounds`);
    pair("FedAvg minus FedDyn", `${r("fedavg") - r("feddyn")} rounds`);
    const srv = s.methods.feddyn.rounds_to_target_server;
    pair("FedDyn server model", srv === r("feddyn") ? `${srv} rounds, same as the average` : `${srv} rounds, average ${r("feddyn")}`);
    const sources = el("ul", { class: "sources", "aria-label": "Saved progress files for this seed" });
    for (const m of METHODS) sources.append(el("li", {}, s.methods[m].source));
    const exportBtn = el("button", { id: "export", type: "button" }, "Export this comparison");
    const exportState = el("p", { id: "exportstate", role: "status" });
    exportBtn.addEventListener("click", () => {
      const name = `feddyn-ablation-seed-${s.seed}.json`;
      downloadJson(name, {
        seed: s.seed,
        setting: "MNIST, 100 clients, 10% participation, Dirichlet 0.3, target 97.2% test accuracy, active-client average model",
        rounds_to_target: { feddyn: r("feddyn"), prox50: r("prox50"), fedavg: r("fedavg") },
        d_prox50_minus_feddyn: s.d_prox50_minus_feddyn,
        fedavg_minus_feddyn: r("fedavg") - r("feddyn"),
        feddyn_server_rounds: srv,
        sources: METHODS.map((m) => s.methods[m].source),
        checker: "python3 website/tools/check_export.py <this file>, run from the package folder",
      }, data, data.claim_ids);
      exportState.textContent = `Saved ${name}`;
    });
    const exportRow = el("div", { class: "controls" });
    exportRow.append(exportBtn, exportState);
    evidence.append(summary, dl, sources, exportRow);
    playstate.textContent = reducedMotion.matches ? playstate.textContent : "paused";
  }

  select(current);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.seeds) || data.seeds.length === 0) throw new Error("no seeds in data");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
