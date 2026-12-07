import "./base.css";
import "./site.css";
import { loadData, type Cell, type Claim, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { benchMarkSvg, drawRuler } from "./ruler";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const PREFS_KEY = "robust-opinion-maximization.case";
const SAVED_CASE = { seed: 43, grid: 1 };
const EXPORT_CLAIMS = ["C1", "C2", "C5", "C15"];

const esc = (s: string) => s.replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]!);
const fmtGamma = (g: number) => g.toLocaleString("en-US", { maximumFractionDigits: 2 });
const fmtLevel = (v: number) => v.toFixed(6);
const fmtSmall = (v: number) => v.toExponential(1).replace("e+", "e");
const fmtCount = (v: number) => Math.round(v).toLocaleString("en-US");
const fmtDelta = (v: number) => (v > 0 ? "+" : "") + fmtSmall(v);

function claimBlock(claims: Map<string, Claim>, id: string): string {
  const c = claims.get(id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `<p class="claim" data-claim="${c.id}">${esc(c.text)} <span class="label">${esc(c.label)}</span></p>`;
}

function caseName(c: Cell): string {
  return c.case === "full reliance" ? "full reliance on 1 node" : `equalization over ${fmtCount(c.support)} nodes`;
}

function render(data: StudyData): void {
  const claims = new Map(data.claims.map((c) => [c.id, c]));
  const claim = (id: string) => claimBlock(claims, id);
  const cellAt = (seed: number, grid: number) => data.cells.find((c) => c.seed === seed && c.grid_index === grid);
  const saved = cellAt(SAVED_CASE.seed, SAVED_CASE.grid)!;
  const levelRows = data.levels.map((lv) => `<tr><th scope="row">${fmtGamma(lv.gamma)}</th><td>${lv.reading.toFixed(2)}</td><td>${lv.mean.toFixed(4)}</td></tr>`).join("");

  app.innerHTML = `
  <section class="first" aria-labelledby="result-h">
    <div class="first-text">
      <h2 id="result-h">Result in the Figure 1 (a) setting on Epinions, 6 draws</h2>
      ${claim("C1")}
      ${claim("C2")}
      <h2 id="control-h" class="h-small">Control in the same setting: the paper's Nominal and Initial baselines</h2>
      ${claim("C7")}
    </div>
    <aside class="saved card" aria-labelledby="saved-h">
      <h2 id="saved-h">Saved case: the largest gap of the 48</h2>
      <p class="saved-where">Seed ${saved.seed}, noise budget gamma ${fmtGamma(saved.gamma)}, ${caseName(saved)}</p>
      <dl class="levels">
        <div><dt>${benchMarkSvg("Promised level")} Promised by the Step 1 target</dt><dd>${fmtLevel(saved.robust)}</dd></div>
        <div><dt>Delivered by the Step 2 stubbornness</dt><dd>${fmtLevel(saved.realized)}</dd></div>
        <div class="levels-gap"><dt>Difference, against a margin of ${data.margin}</dt><dd>${fmtSmall(saved.gap)}</dd></div>
      </dl>
      <button id="open-case" type="button" class="primary">Open this case in the inspector</button>
    </aside>
  </section>

  <section aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: what it set out to do</h2>
    <div class="prose">
      <p>Robust Opinion Maximization (Theologis, Pitoura, Terzi and Tsaparas, <a href="https://arxiv.org/abs/2610.41418">arXiv 2610.41418v1</a>) uses the Friedkin-Johnsen model, where each person's expressed opinion settles at a mix of their inner opinion and the opinions of the people they listen to, weighted by their stubbornness. An adversary may lower inner opinions within a noise budget gamma. The paper asks for the stubbornness that keeps the worst-case average, the worst-case public opinion, as high as possible.</p>
    </div>
    <details class="inline-more">
    <summary>Its method in plain terms</summary>
    <p class="prose">Changing stubbornness changes how much each inner opinion counts toward the average. The paper calls that share a node's influence.</p>
    <ol class="steps prose">
      <li><span class="step-name">Step 1 picks a target influence for every node</span>, the best worst case over all ways of splitting influence. Under polyhedral noise, Lemma 2 gives it in closed form: either all influence on 1 node (full reliance) or influence spread over the nodes with the highest inner opinions (equalization). The adversary's best reply is a fractional knapsack.</li>
      <li><span class="step-name">Step 2 turns the target into stubbornness values</span>. Theorem 1 shows that on a strongly connected graph any target can be reached, and gives the values through one sparse linear system, which the public code solves with LSMR.</li>
      <li><span class="step-name">Figure 1 (a) compares Robust with two baselines</span>: Nominal, which ignores the noise and puts all influence on the node with the highest inner opinion, and Initial, the network with its starting stubbornness and no intervention. Robust-N is the Robust choice scored with no noise.</li>
    </ol>
    </details>
  </section>

  <section aria-labelledby="repro-h">
    <h2 id="repro-h">Reproduced: Figure 1 (a), polyhedral noise, no intervention budget, Epinions</h2>
    <div class="scroll-region" role="region" aria-labelledby="levels-cap" tabindex="0">
      <table class="levels-table">
        <caption id="levels-cap">Robust worst-case public opinion: my readings of the paper's plot beside the mean of my 6 draws</caption>
        <thead><tr><th scope="col">Noise budget gamma</th><th scope="col">Paper, read from the plot</th><th scope="col">This study, mean of 6 draws</th></tr></thead>
        <tbody>${levelRows}</tbody>
      </table>
    </div>
    ${claim("C8")}
    ${claim("C15")}
    <details class="inline-more">
      <summary>The graph behind both halves</summary>
      ${claim("C4")}
    </details>
  </section>

  <section aria-labelledby="ext-h">
    <h2 id="ext-h">Added: does Step 2 deliver the target? Figure 1 (a) setting, seeds 42 to 47</h2>
    <div class="prose">
      <p>RQ1 in the paper scores the Step 1 target directly. For every cell I built the Step 2 stubbornness (LSMR at atol = btol = 1e-6, as in the public code), solved the equilibrium, let the adversary reply, and compared that worst case with the promised one. The margin was sealed before the run.</p>
    </div>
    <figure class="ruler-figure">
      <div class="scroll-region" role="region" aria-label="Gap ruler, scrolls sideways on narrow screens" tabindex="0"><div id="ruler"></div></div>
      <figcaption>One tick per cell (one draw at one noise budget): promised minus delivered worst case, log scale. Green line with the bench mark: the ${data.margin} margin. Dashed line: the largest cost of a 1% random stubbornness error. Ring: the case open in the inspector.</figcaption>
    </figure>
    <details class="inline-more">
      <summary>Size of the gap per draw, where it comes from, and the odd cells</summary>
      ${claim("C3")}
      ${claim("C9")}
      ${claim("C10")}
      ${claim("C12")}
    </details>
    <h3>How this relates to the paper's Theorem 1</h3>
    ${claim("C16")}
  </section>

  <section id="inspector" aria-labelledby="inspector-h" class="inspector">
    <h2 id="inspector-h" tabindex="-1">Case inspector: one saved cell of the delivery check</h2>
    <p class="prose">Pick a draw and a noise budget. Every value comes from the saved seed files.</p>
    <div class="controls card">
      <fieldset class="seeds">
        <legend>Draw (seed)</legend>
        <div class="seed-row">${data.seeds.map((s) => `<button type="button" data-seed="${s}" aria-pressed="false" aria-label="Seed ${s}">${s}</button>`).join("")}</div>
      </fieldset>
      <div class="budget">
        <label for="budget">Noise budget gamma</label>
        <select id="budget">${data.grid.map((g, i) => `<option value="${i}">${fmtGamma(g)}</option>`).join("")}</select>
      </div>
      <div class="play">
        <button id="play" type="button">Step through the budgets</button>
        <p id="playstate" class="muted" aria-live="polite">Stopped</p>
      </div>
    </div>
    <div class="case card">
      <h3 id="case-title"></h3>
      <dl class="pair-list evidence">
        <dt>Lemma 2 case</dt><dd id="case-kind"></dd>
        <dt>${benchMarkSvg("Promised level")} Promised worst case, Step 1 target</dt><dd id="case-robust" class="num"></dd>
        <dt>Delivered worst case, Step 2 applied</dt><dd id="case-realized" class="num"></dd>
        <dt>Promised minus delivered</dt><dd class="num"><span id="case-gap"></span> <span id="case-verdict" class="muted"></span></dd>
      </dl>
      <details class="inline-more">
      <summary>Solver evidence for this cell</summary>
      <dl class="pair-list evidence">
        <dt>Promised, from the Lemma 2 closed form</dt><dd id="case-closed" class="num"></dd>
        <dt>L1 distance, delivered to target influence</dt><dd id="case-l1" class="num"></dd>
        <dt>Equilibrium residual</dt><dd id="case-residual" class="num"></dd>
        <dt>LSMR stop code and iterations</dt><dd id="case-lsmr" class="num"></dd>
        <dt>eta in Theorem 1</dt><dd id="case-eta" class="num"></dd>
        <dt>Smallest stubbornness on the support</dt><dd id="case-amin" class="num"></dd>
      </dl>
      </details>
      <div class="scroll-region" role="region" aria-labelledby="compare-cap" tabindex="0">
        <table id="compare" class="compare">
          <caption id="compare-cap">Compare: worst-case public opinion in this cell</caption>
          <thead><tr><th scope="col">Intervention</th><th scope="col">Worst case</th><th scope="col">Minus the Step 1 target</th></tr></thead>
          <tbody></tbody>
        </table>
      </div>
      <div class="export-row">
        <button id="export" type="button" class="primary">Download this case record</button>
        <p id="export-status" class="muted" aria-live="polite"></p>
      </div>
    </div>
    <details id="about-inspector">
      <summary>About the case inspector</summary>
      <div class="prose">
        <p>The inspector reads data.json, which the build writes only from the six validated seed files and checks field by field against them. The record you download contains the data file's sha256, the package version and the claim ids it supports, the cell exactly as saved, and the gap, margin test and comparison deltas recomputed from that cell.</p>
        <p>To check a record, run <code>python3 website/tools/check_export.py record.json</code> from the study folder. It accepts the record only if every copied value matches data.json and every derived value recomputes.</p>
      </div>
    </details>
  </section>

  <section aria-labelledby="more-h" class="disclosures">
    <h2 id="more-h">Methods, evidence and sources</h2>
    <details>
      <summary>Methods and limits in the Figure 1 (a) setting on Epinions</summary>
      <div class="prose">
        <p>Nodes, edges and the row-normalized weights come from the largest strongly connected component of SNAP soc-Epinions1. Inner opinions, starting stubbornness and noise bounds are synthetic draws, as in the paper. Step 1 is the Lemma 2 closed form with the knapsack adversary. Step 2 follows Theorem 1 with LSMR, and BiCGSTAB solves the equilibrium. My code is a fresh implementation written from the paper.</p>
        <p>Nominal is scored with the Lemma 2 form, while the paper's text gives a slightly different product. On these draws the plot cannot tell the two apart. Two budgets on the grid depend on a draw in the paper (seed 42), so I used their expected values. My readings of Figure 1 come from the plot, so the level checks test agreement with the plot only.</p>
      </div>
      ${claim("C13")}
      ${claim("C14")}
    </details>
    <details>
      <summary>Evidence for the delivery check, seeds 42 to 47</summary>
      ${claim("C5")}
      ${claim("C6")}
      ${claim("C11")}
      <ul class="prose muted label-key"><li>Actual local execution: run on this laptop under the sealed protocol.</li><li>Separately implemented local validation: recomputed by a validator that does not import the study's code.</li><li>Clean rerun: a second run from a clean state, which matched.</li><li>Locally frozen: fixed in the sealed protocol before the run.</li></ul>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <ul class="prose sources">
        <li>Paper: Theologis, Pitoura, Terzi and Tsaparas, Robust Opinion Maximization, <a href="https://arxiv.org/abs/2610.41418">arXiv 2610.41418v1</a>, under the arXiv non-exclusive distribution license.</li>
        <li>Data: <a href="https://snap.stanford.edu/data/soc-Epinions1.html">SNAP soc-Epinions1</a>. The page states no license and asks users to cite Richardson, Agrawal and Domingos, ISWC 2003.</li>
        <li>Code: a public repository for the paper exists but has no license, so none of it is used here. The study's code is a separate implementation.</li>
        <li>Design review: the Unslop checklist by Damir Sokolovsky, CC BY 4.0. The page uses the reader's system fonts and bundles none.</li>
      </ul>
    </details>
    <details>
      <summary>Not run in this study</summary>
      ${claim("C17")}
    </details>
  </section>`;

  const updateRing = drawRuler(app.querySelector<HTMLElement>("#ruler")!, data.cells, data.seeds, data.margin, data.max_implementation_noise_loss);

  const prefs = readPrefs(PREFS_KEY, SAVED_CASE);
  let seed = data.seeds.includes(prefs.seed) ? prefs.seed : SAVED_CASE.seed;
  let grid = Number.isInteger(prefs.grid) && prefs.grid >= 0 && prefs.grid < data.grid.length ? prefs.grid : SAVED_CASE.grid;

  const budget = app.querySelector<HTMLSelectElement>("#budget")!;
  const seedButtons = [...app.querySelectorAll<HTMLButtonElement>("[data-seed]")];
  const set = (id: string, text: string) => { app.querySelector<HTMLElement>(`#${id}`)!.textContent = text; };

  function show(): void {
    const c = cellAt(seed, grid)!;
    seedButtons.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === seed)));
    budget.value = String(grid);
    set("case-title", `Seed ${c.seed}, noise budget gamma ${fmtGamma(c.gamma)}`);
    set("case-kind", caseName(c));
    set("case-robust", fmtLevel(c.robust));
    set("case-closed", fmtLevel(c.robust_closed_form));
    set("case-realized", fmtLevel(c.realized));
    set("case-gap", fmtSmall(c.gap));
    set("case-verdict", c.gap < data.margin ? `below the ${data.margin} margin` : `at or above the ${data.margin} margin`);
    set("case-l1", fmtSmall(c.realized_l1_error));
    set("case-residual", fmtSmall(c.realized_residual));
    set("case-lsmr", `code ${c.lsmr_istop}, ${fmtCount(c.lsmr_iterations)} iterations`);
    set("case-eta", fmtCount(c.eta));
    set("case-amin", fmtSmall(c.a_min_support));
    const rows: [string, number][] = [
      ["Robust, Step 1 target", c.robust], ["Robust, delivered by Step 2", c.realized], ["Robust with a 1% stubbornness error", c.perturbed],
      ["Robust-N, scored with no noise", c.robust_n], ["Nominal", c.nominal], ["Initial", c.initial],
    ];
    app.querySelector("#compare tbody")!.innerHTML = rows.map(([name, v], i) =>
      `<tr${i === 0 ? ' class="is-target"' : ""}><th scope="row">${name}</th><td class="num">${fmtLevel(v)}</td><td class="num">${i === 0 ? "" : fmtDelta(v - c.robust)}</td></tr>`).join("");
    set("export-status", "");
    updateRing(seed, grid);
    writePrefs(PREFS_KEY, { seed, grid });
  }

  const playButton = app.querySelector<HTMLButtonElement>("#play")!;
  let playing = false;
  const playback = new Playback(data.grid.length, 900, (i) => { grid = i; show(); }, (state) => {
    playing = state === "playing";
    set("playstate", playing ? "Playing" : state === "paused" ? "Paused" : "Done, all budgets shown");
    playButton.textContent = playing ? "Pause" : "Step through the budgets";
  });
  if (reducedMotion.matches) playButton.hidden = true;
  playButton.addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    playback.jump(grid >= data.grid.length - 1 ? 0 : grid);
    playback.play();
  });

  seedButtons.forEach((b) => b.addEventListener("click", () => { playback.pause(); seed = Number(b.dataset.seed); show(); }));
  budget.addEventListener("change", () => { playback.pause(); grid = Number(budget.value); show(); });
  app.querySelector("#open-case")!.addEventListener("click", () => {
    playback.pause();
    seed = SAVED_CASE.seed; grid = SAVED_CASE.grid; show();
    const heading = app.querySelector<HTMLElement>("#inspector-h")!;
    heading.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth", block: "start" });
    heading.focus({ preventScroll: true });
  });
  app.querySelector("#export")!.addEventListener("click", () => {
    const c = cellAt(seed, grid)!;
    const gap = c.robust - c.realized;
    const minus_robust = Object.fromEntries((["realized", "perturbed", "robust_n", "nominal", "initial"] as const).map((k) => [k, c[k] - c.robust]));
    downloadJson(`robust-opinion-maximization-case-seed${c.seed}-budget${c.grid_index}.json`, {
      study: "Robust Opinion Maximization, Step 2 delivery check, Figure 1 (a) setting on Epinions",
      case: c,
      derived: { gap_recomputed: gap, margin: data.margin, within_margin: gap < data.margin, minus_robust },
    }, data, EXPORT_CLAIMS);
    set("export-status", `Downloaded the record for seed ${c.seed}, noise budget gamma ${fmtGamma(c.gamma)}.`);
  });
  show();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    app.hidden = true;
    app.replaceChildren();
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
