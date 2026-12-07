import type { Cell } from "./data";

// The gap ruler: one lane per draw, promised minus delivered on a log axis, the margin and the 1% error cost marked.
const W = 720, LEFT = 150, RIGHT = 700, TOP = 44, LANE = 34;
const TRAY_X = 88, TRAY_W = 44;
const NS = "http://www.w3.org/2000/svg";

function node(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  if (text !== undefined) el.textContent = text;
  return el;
}

export function benchMark(x: number, y: number, size: number): SVGElement {
  // Cut bench mark: a horizontal bar over a broad arrow pointing up to it.
  const g = node("g", { class: "bm", transform: `translate(${x} ${y})` });
  const h = size, w = size * 0.9;
  g.append(node("path", { d: `M ${-w / 2} 0 H ${w / 2} M 0 0 V ${h} M 0 ${h * 0.08} L ${-w * 0.38} ${h} M 0 ${h * 0.08} L ${w * 0.38} ${h}`, fill: "none" }));
  return g;
}

export function benchMarkSvg(label: string): string {
  return `<svg class="bm-inline" viewBox="-8 -2 16 16" width="16" height="16" role="img" aria-label="${label}"><path d="M -7 0 H 7 M 0 0 V 13 M 0 1 L -5.3 13 M 0 1 L 5.3 13" fill="none"/></svg>`;
}

export function drawRuler(host: HTMLElement, cells: Cell[], seeds: number[], margin: number, errCost: number): (seed: number, grid: number) => void {
  const positives = cells.filter((c) => c.gap > 0).map((c) => c.gap);
  const lo = Math.floor(Math.log10(Math.min(...positives)));
  const hi = Math.ceil(Math.log10(Math.max(margin, ...positives)));
  const x = (v: number) => LEFT + ((Math.log10(v) - lo) / (hi - lo)) * (RIGHT - LEFT);
  const height = TOP + seeds.length * LANE + 46;
  const nonPositive = cells.filter((c) => c.gap <= 0).length;
  const svg = node("svg", { viewBox: `0 0 ${W} ${height}`, width: W, height, role: "img",
    "aria-label": `Promised minus delivered worst-case public opinion for ${cells.length} cells on a log scale. Every positive gap is far left of the margin line. ${nonPositive} gaps at or below zero are drawn in the tray at the left.` });
  const grid = node("g", { class: "r-grid" });
  for (let d = lo; d <= hi; d++) {
    grid.append(node("line", { x1: x(10 ** d), x2: x(10 ** d), y1: TOP - 6, y2: TOP + seeds.length * LANE, class: "r-decade" }));
    if ((d - lo) % 2 === 0 || d === hi) grid.append(node("text", { x: x(10 ** d), y: TOP + seeds.length * LANE + 18, class: "r-tick", "text-anchor": "middle" }, `1e${d}`));
  }
  grid.append(node("text", { x: TRAY_X + TRAY_W / 2, y: TOP + seeds.length * LANE + 18, class: "r-tick", "text-anchor": "middle" }, "≤ 0"));
  grid.append(node("text", { x: (LEFT + RIGHT) / 2, y: TOP + seeds.length * LANE + 38, class: "r-axis", "text-anchor": "middle" }, "promised minus delivered (log scale)"));
  grid.append(node("rect", { x: TRAY_X, y: TOP - 6, width: TRAY_W, height: seeds.length * LANE + 6, class: "r-tray", rx: 4 }));
  svg.append(grid);

  const errX = x(errCost), marginX = x(margin);
  svg.append(node("line", { x1: errX, x2: errX, y1: TOP - 6, y2: TOP + seeds.length * LANE, class: "r-err" }));
  svg.append(node("text", { x: errX - 6, y: TOP - 10, class: "r-note", "text-anchor": "end" }, "1% error cost"));
  svg.append(node("line", { x1: marginX, x2: marginX, y1: TOP - 6, y2: TOP + seeds.length * LANE, class: "r-margin" }));
  svg.append(benchMark(marginX, TOP - 20, 12));
  svg.append(node("text", { x: marginX - 10, y: TOP - 26, class: "r-note r-note-accent", "text-anchor": "end" }, "margin"));

  const marks = new Map<string, SVGElement>();
  seeds.forEach((seed, i) => {
    const y = TOP + i * LANE + LANE / 2;
    svg.append(node("text", { x: 8, y: y + 4, class: "r-lane" }, `Seed ${seed}`));
    svg.append(node("line", { x1: LEFT - 8, x2: RIGHT, y1: y, y2: y, class: "r-baseline" }));
    let trayN = 0;
    for (const c of cells.filter((c) => c.seed === seed)) {
      const cx = c.gap > 0 ? x(c.gap) : TRAY_X + 10 + 12 * trayN++;
      svg.append(node("line", { x1: cx, x2: cx, y1: y - 8, y2: y + 8, class: "r-mark" }));
      const ring = node("circle", { cx, cy: y, r: 7, class: "r-ring" });
      ring.setAttribute("visibility", "hidden");
      svg.append(ring);
      marks.set(`${c.seed}:${c.grid_index}`, ring);
    }
  });
  host.replaceChildren(svg);
  let current: SVGElement | undefined;
  return (seed: number, gridIndex: number) => {
    current?.setAttribute("visibility", "hidden");
    current = marks.get(`${seed}:${gridIndex}`);
    current?.setAttribute("visibility", "visible");
  };
}
