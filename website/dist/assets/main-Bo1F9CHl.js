(function(){const i=document.createElement("link").relList;if(i&&i.supports&&i.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))o(a);new MutationObserver(a=>{for(const r of a)if(r.type==="childList")for(const c of r.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&o(c)}).observe(document,{childList:!0,subtree:!0});function s(a){const r={};return a.integrity&&(r.integrity=a.integrity),a.referrerPolicy&&(r.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?r.credentials="include":a.crossOrigin==="anonymous"?r.credentials="omit":r.credentials="same-origin",r}function o(a){if(a.ep)return;a.ep=!0;const r=s(a);fetch(a.href,r)}})();async function G(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const i=await t.json();if(i.schema!==1||!Array.isArray(i.claims)||!Array.isArray(i.cells)||!Array.isArray(i.grid)||i.cells.length===0)throw new Error("unexpected data shape");return i}function J(t,i,s,o){const a={schema:1,package_version:s.package_version,data_sha256:s.data_sha256,claim_ids:o,exported_at:new Date().toISOString(),...i},r=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(r),c.download=t,c.click(),URL.revokeObjectURL(c.href)}const j=window.matchMedia("(prefers-reduced-motion: reduce)");class V{constructor(i,s,o,a){this.steps=i,this.intervalMs=s,this.onStep=o,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(j.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(i){this.step=Math.max(0,Math.min(i,this.steps-1)),this.onStep(this.step)}stop(i){window.clearInterval(this.timer),this.timer=void 0,this.onState(i)}}function W(t,i){try{const s=localStorage.getItem(t);if(!s)return i;const o=JSON.parse(s);return typeof o=="object"&&o!==null?{...i,...o}:i}catch{return i}}function Y(t,i){try{localStorage.setItem(t,JSON.stringify(i))}catch{}}const I=720,_=150,N=700,p=44,v=34,O=88,q=44,K="http://www.w3.org/2000/svg";function d(t,i,s){const o=document.createElementNS(K,t);for(const[a,r]of Object.entries(i))o.setAttribute(a,String(r));return s!==void 0&&(o.textContent=s),o}function Q(t,i,s){const o=d("g",{class:"bm",transform:`translate(${t} ${i})`}),a=s,r=s*.9;return o.append(d("path",{d:`M ${-r/2} 0 H ${r/2} M 0 0 V ${a} M 0 ${a*.08} L ${-r*.38} ${a} M 0 ${a*.08} L ${r*.38} ${a}`,fill:"none"})),o}function D(t){return`<svg class="bm-inline" viewBox="-8 -2 16 16" width="16" height="16" role="img" aria-label="${t}"><path d="M -7 0 H 7 M 0 0 V 13 M 0 1 L -5.3 13 M 0 1 L 5.3 13" fill="none"/></svg>`}function Z(t,i,s,o,a){const r=i.filter(e=>e.gap>0).map(e=>e.gap),c=Math.floor(Math.log10(Math.min(...r))),y=Math.ceil(Math.log10(Math.max(o,...r))),h=e=>_+(Math.log10(e)-c)/(y-c)*(N-_),b=p+s.length*v+46,T=i.filter(e=>e.gap<=0).length,u=d("svg",{viewBox:`0 0 ${I} ${b}`,width:I,height:b,role:"img","aria-label":`Promised minus delivered worst-case public opinion for ${i.length} cells on a log scale. Every positive gap is far left of the margin line. ${T} gaps at or below zero are drawn in the tray at the left.`}),n=d("g",{class:"r-grid"});for(let e=c;e<=y;e++)n.append(d("line",{x1:h(10**e),x2:h(10**e),y1:p-6,y2:p+s.length*v,class:"r-decade"})),((e-c)%2===0||e===y)&&n.append(d("text",{x:h(10**e),y:p+s.length*v+18,class:"r-tick","text-anchor":"middle"},`1e${e}`));n.append(d("text",{x:O+q/2,y:p+s.length*v+18,class:"r-tick","text-anchor":"middle"},"≤ 0")),n.append(d("text",{x:(_+N)/2,y:p+s.length*v+38,class:"r-axis","text-anchor":"middle"},"promised minus delivered (log scale)")),n.append(d("rect",{x:O,y:p-6,width:q,height:s.length*v+6,class:"r-tray",rx:4})),u.append(n);const w=h(a),x=h(o);u.append(d("line",{x1:w,x2:w,y1:p-6,y2:p+s.length*v,class:"r-err"})),u.append(d("text",{x:w-6,y:p-10,class:"r-note","text-anchor":"end"},"1% error cost")),u.append(d("line",{x1:x,x2:x,y1:p-6,y2:p+s.length*v,class:"r-margin"})),u.append(Q(x,p-20,12)),u.append(d("text",{x:x-10,y:p-26,class:"r-note r-note-accent","text-anchor":"end"},"margin"));const S=new Map;s.forEach((e,m)=>{const l=p+m*v+v/2;u.append(d("text",{x:8,y:l+4,class:"r-lane"},`Seed ${e}`)),u.append(d("line",{x1:_-8,x2:N,y1:l,y2:l,class:"r-baseline"}));let $=0;for(const M of i.filter(R=>R.seed===e)){const R=M.gap>0?h(M.gap):O+10+12*$++;u.append(d("line",{x1:R,x2:R,y1:l-8,y2:l+8,class:"r-mark"}));const P=d("circle",{cx:R,cy:l,r:7,class:"r-ring"});P.setAttribute("visibility","hidden"),u.append(P),S.set(`${M.seed}:${M.grid_index}`,P)}}),t.replaceChildren(u);let f;return(e,m)=>{f?.setAttribute("visibility","hidden"),f=S.get(`${e}:${m}`),f?.setAttribute("visibility","visible")}}const L=document.querySelector("#status"),F=document.querySelector("#error"),g=document.querySelector("#app"),B="robust-opinion-maximization.case",C={seed:43,grid:1},ee=["C1","C2","C5","C15"],U=t=>t.replace(/[&<>"']/g,i=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[i]),A=t=>t.toLocaleString("en-US",{maximumFractionDigits:2}),k=t=>t.toFixed(6),E=t=>t.toExponential(1).replace("e+","e"),z=t=>Math.round(t).toLocaleString("en-US"),te=t=>(t>0?"+":"")+E(t);function se(t,i){const s=t.get(i);if(!s)throw new Error(`claim ${i} missing`);return`<p class="claim" data-claim="${s.id}">${U(s.text)} <span class="label">${U(s.label)}</span></p>`}function H(t){return t.case==="full reliance"?"full reliance on 1 node":`equalization over ${z(t.support)} nodes`}function ie(t){const i=new Map(t.claims.map(e=>[e.id,e])),s=e=>se(i,e),o=(e,m)=>t.cells.find(l=>l.seed===e&&l.grid_index===m),a=o(C.seed,C.grid),r=t.levels.map(e=>`<tr><th scope="row">${A(e.gamma)}</th><td>${e.reading.toFixed(2)}</td><td>${e.mean.toFixed(4)}</td></tr>`).join("");g.innerHTML=`
  <section class="first" aria-labelledby="result-h">
    <div class="first-text">
      <h2 id="result-h">Result in the Figure 1 (a) setting on Epinions, 6 draws</h2>
      ${s("C1")}
      ${s("C2")}
      <h2 id="control-h" class="h-small">Control in the same setting: the paper's Nominal and Initial baselines</h2>
      ${s("C7")}
    </div>
    <aside class="saved card" aria-labelledby="saved-h">
      <h2 id="saved-h">Saved case: the largest gap of the 48</h2>
      <p class="saved-where">Seed ${a.seed}, noise budget gamma ${A(a.gamma)}, ${H(a)}</p>
      <dl class="levels">
        <div><dt>${D("Promised level")} Promised by the Step 1 target</dt><dd>${k(a.robust)}</dd></div>
        <div><dt>Delivered by the Step 2 stubbornness</dt><dd>${k(a.realized)}</dd></div>
        <div class="levels-gap"><dt>Difference, against a margin of ${t.margin}</dt><dd>${E(a.gap)}</dd></div>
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
        <tbody>${r}</tbody>
      </table>
    </div>
    ${s("C8")}
    ${s("C15")}
    <details class="inline-more">
      <summary>The graph behind both halves</summary>
      ${s("C4")}
    </details>
  </section>

  <section aria-labelledby="ext-h">
    <h2 id="ext-h">Added: does Step 2 deliver the target? Figure 1 (a) setting, seeds 42 to 47</h2>
    <div class="prose">
      <p>RQ1 in the paper scores the Step 1 target directly. For every cell I built the Step 2 stubbornness (LSMR at atol = btol = 1e-6, as in the public code), solved the equilibrium, let the adversary reply, and compared that worst case with the promised one. The margin was sealed before the run.</p>
    </div>
    <figure class="ruler-figure">
      <div class="scroll-region" role="region" aria-label="Gap ruler, scrolls sideways on narrow screens" tabindex="0"><div id="ruler"></div></div>
      <figcaption>One tick per cell (one draw at one noise budget): promised minus delivered worst case, log scale. Green line with the bench mark: the ${t.margin} margin. Dashed line: the largest cost of a 1% random stubbornness error. Ring: the case open in the inspector.</figcaption>
    </figure>
    <details class="inline-more">
      <summary>Size of the gap per draw, where it comes from, and the odd cells</summary>
      ${s("C3")}
      ${s("C9")}
      ${s("C10")}
      ${s("C12")}
    </details>
    <h3>How this relates to the paper's Theorem 1</h3>
    ${s("C16")}
  </section>

  <section id="inspector" aria-labelledby="inspector-h" class="inspector">
    <h2 id="inspector-h" tabindex="-1">Case inspector: one saved cell of the delivery check</h2>
    <p class="prose">Pick a draw and a noise budget. Every value comes from the saved seed files.</p>
    <div class="controls card">
      <fieldset class="seeds">
        <legend>Draw (seed)</legend>
        <div class="seed-row">${t.seeds.map(e=>`<button type="button" data-seed="${e}" aria-pressed="false" aria-label="Seed ${e}">${e}</button>`).join("")}</div>
      </fieldset>
      <div class="budget">
        <label for="budget">Noise budget gamma</label>
        <select id="budget">${t.grid.map((e,m)=>`<option value="${m}">${A(e)}</option>`).join("")}</select>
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
        <dt>${D("Promised level")} Promised worst case, Step 1 target</dt><dd id="case-robust" class="num"></dd>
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
      ${s("C13")}
      ${s("C14")}
    </details>
    <details>
      <summary>Evidence for the delivery check, seeds 42 to 47</summary>
      ${s("C5")}
      ${s("C6")}
      ${s("C11")}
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
      ${s("C17")}
    </details>
  </section>`;const c=Z(g.querySelector("#ruler"),t.cells,t.seeds,t.margin,t.max_implementation_noise_loss),y=W(B,C);let h=t.seeds.includes(y.seed)?y.seed:C.seed,b=Number.isInteger(y.grid)&&y.grid>=0&&y.grid<t.grid.length?y.grid:C.grid;const T=g.querySelector("#budget"),u=[...g.querySelectorAll("[data-seed]")],n=(e,m)=>{g.querySelector(`#${e}`).textContent=m};function w(){const e=o(h,b);u.forEach(l=>l.setAttribute("aria-pressed",String(Number(l.dataset.seed)===h))),T.value=String(b),n("case-title",`Seed ${e.seed}, noise budget gamma ${A(e.gamma)}`),n("case-kind",H(e)),n("case-robust",k(e.robust)),n("case-closed",k(e.robust_closed_form)),n("case-realized",k(e.realized)),n("case-gap",E(e.gap)),n("case-verdict",e.gap<t.margin?`below the ${t.margin} margin`:`at or above the ${t.margin} margin`),n("case-l1",E(e.realized_l1_error)),n("case-residual",E(e.realized_residual)),n("case-lsmr",`code ${e.lsmr_istop}, ${z(e.lsmr_iterations)} iterations`),n("case-eta",z(e.eta)),n("case-amin",E(e.a_min_support));const m=[["Robust, Step 1 target",e.robust],["Robust, delivered by Step 2",e.realized],["Robust with a 1% stubbornness error",e.perturbed],["Robust-N, scored with no noise",e.robust_n],["Nominal",e.nominal],["Initial",e.initial]];g.querySelector("#compare tbody").innerHTML=m.map(([l,$],M)=>`<tr${M===0?' class="is-target"':""}><th scope="row">${l}</th><td class="num">${k($)}</td><td class="num">${M===0?"":te($-e.robust)}</td></tr>`).join(""),n("export-status",""),c(h,b),Y(B,{seed:h,grid:b})}const x=g.querySelector("#play");let S=!1;const f=new V(t.grid.length,900,e=>{b=e,w()},e=>{S=e==="playing",n("playstate",S?"Playing":e==="paused"?"Paused":"Done, all budgets shown"),x.textContent=S?"Pause":"Step through the budgets"});j.matches&&(x.hidden=!0),x.addEventListener("click",()=>{if(S){f.pause();return}f.jump(b>=t.grid.length-1?0:b),f.play()}),u.forEach(e=>e.addEventListener("click",()=>{f.pause(),h=Number(e.dataset.seed),w()})),T.addEventListener("change",()=>{f.pause(),b=Number(T.value),w()}),g.querySelector("#open-case").addEventListener("click",()=>{f.pause(),h=C.seed,b=C.grid,w();const e=g.querySelector("#inspector-h");e.scrollIntoView({behavior:j.matches?"auto":"smooth",block:"start"}),e.focus({preventScroll:!0})}),g.querySelector("#export").addEventListener("click",()=>{const e=o(h,b),m=e.robust-e.realized,l=Object.fromEntries(["realized","perturbed","robust_n","nominal","initial"].map($=>[$,e[$]-e.robust]));J(`robust-opinion-maximization-case-seed${e.seed}-budget${e.grid_index}.json`,{study:"Robust Opinion Maximization, Step 2 delivery check, Figure 1 (a) setting on Epinions",case:e,derived:{gap_recomputed:m,margin:t.margin,within_margin:m<t.margin,minus_robust:l}},t,ee),n("export-status",`Downloaded the record for seed ${e.seed}, noise budget gamma ${A(e.gamma)}.`)}),w()}async function X(){L.setAttribute("aria-busy","true"),L.textContent="Loading saved results",F.hidden=!0;try{const t=await G();ie(t),g.hidden=!1,g.setAttribute("data-ready",""),L.setAttribute("aria-busy","false"),L.textContent="Saved results loaded"}catch{g.hidden=!0,g.replaceChildren(),L.setAttribute("aria-busy","false"),L.textContent="",F.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{X()});X();
