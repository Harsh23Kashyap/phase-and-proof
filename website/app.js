import {
  labels,
  cut,
  verify,
  find,
  phases,
  cutCsv,
  historyCsv,
} from "./engine.mjs";
const $ = (id) => document.getElementById(id);
const controls = ["study", "graph", "start", "offset", "policy"];
let index,
  group,
  current,
  bits = [],
  edited = false,
  cycle = -1,
  frame = 0,
  timer = null,
  nonce = 0,
  initEpoch = 0,
  loadedKey = "",
  snapshot = null;
const motion = matchMedia("(prefers-reduced-motion: reduce)");
const ready = () => Boolean(current && group && !$("work").hidden);
const cache = new Map();
const digest = async (b) =>
  Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", b)), (v) =>
    v.toString(16).padStart(2, "0"),
  ).join("");
function stop() {
  if (timer) clearInterval(timer);
  timer = null;
  $("play").textContent = motion.matches
    ? frame === 100
      ? "Restart phase trace"
      : "Next checkpoint"
    : "Play phase trace";
}
function busy(value, message = "") {
  controls.forEach((id) => ($(id).disabled = value));
  $("regression").disabled = value;
  ["json", "csv", "history-csv"].forEach((id) => ($(id).disabled = value));
  $("work").hidden = value;
  $("status").hidden = !value;
  if (message) $("status").textContent = message;
}
function fillGraphs() {
  const d = index.datasets[$("study").value];
  $("graph").innerHTML = d.graphs
    .map(
      (g) =>
        `<option value="${g.id}">Graph ${String(g.id + 1).padStart(3, "0")} · ${g.n} vertices</option>`,
    )
    .join("");
  fillPolicies();
}
function fillPolicies() {
  const keys =
    $("study").value === "holdout"
      ? ["guarded", "candidate", "fixed", "initial_greedy"]
      : ["candidate", "fixed", "initial_greedy"];
  $("policy").innerHTML = keys
    .map((k) => `<option value="${k}">${labels[k]}</option>`)
    .join("");
}
async function loadCase(preserve = false) {
  if (!index) return;
  if (ready())
    snapshot = { key: loadedKey, bits: bits.slice(), edited, cycle, frame };
  const id = ++nonce;
  stop();
  busy(true, "Loading and verifying the selected graph…");
  group = current = null;
  $("retry").hidden = true;
  try {
    const study = $("study").value,
      g = index.datasets[study].graphs.find(
        (g) => g.id === Number($("graph").value),
      );
    if (!g) throw Error("Graph absent");
    const key = study + ":" + g.id;
    let body = cache.get(key);
    if (!body) {
      const r = await fetch(g.file, { cache: "no-store" });
      if (!r.ok) throw Error("Case unavailable");
      const bytes = await r.arrayBuffer();
      if ((await digest(bytes)) !== g.sha256) throw Error("Case hash mismatch");
      body = JSON.parse(new TextDecoder().decode(bytes));
      cache.set(key, body);
    }
    if (id !== nonce) return;
    group = body;
    current = find(group, $("start").value, $("offset").value);
    if (!current) throw Error("Saved case absent");
    const reviewKey = [
      study,
      g.id,
      $("start").value,
      $("offset").value,
      $("policy").value,
    ].join(":");
    const retained = preserve && snapshot?.key === reviewKey ? snapshot : null;
    loadedKey = reviewKey;
    bits = retained
      ? retained.bits.slice()
      : current[$("policy").value].bits.slice();
    edited = retained?.edited || false;
    cycle = retained?.cycle ?? -1;
    frame = retained?.frame ?? 0;
    busy(false);
    render();
    if (preserve) $("graph").focus({ preventScroll: true });
  } catch {
    if (id !== nonce) return;
    group = current = null;
    busy(true);
    $("status").textContent =
      "Saved evidence could not be verified. Retry to open the certificate desk.";
    $("retry").hidden = false;
  }
}
function graph() {
  const g = group.graph,
    r = verify(g, current.cycles, bits),
    n = g.n;
  const width = Math.max(260, $("network").getBoundingClientRect().width),
    height = Math.min(420, Math.max(300, width * 0.7)),
    radius = Math.min(width / 2 - 32, height / 2 - 32);
  $("network").setAttribute("viewBox", `0 0 ${width} ${height}`);
  const p = Array.from({ length: n }, (_, i) => {
    const a = (2 * Math.PI * i) / n - Math.PI / 2;
    return [
      width / 2 + radius * Math.cos(a),
      height / 2 + radius * Math.sin(a),
    ];
  });
  const highlight = new Set(
    cycle < 0
      ? []
      : current.cycles[cycle].map((v, i, c) =>
          [v, c[(i + 1) % c.length]].sort((a, b) => a - b).join(","),
        ),
  );
  let svg = `<title id="netTitle">Reviewed partition on the selected ${n}-vertex graph</title><desc id="netDesc">Cut ${r.value}; upper bound ${r.bound}; ${r.certified ? "certified optimal" : "not certified by this bound"}. ${bits.map((b, i) => "Vertex " + i + " in part " + b).join(". ")}. Toggle a vertex using the buttons below.</desc>`;
  for (const [a, b] of g.edges) {
    const cutEdge = bits[a] !== bits[b],
      active = highlight.has([a, b].join(","));
    svg += `<line x1="${p[a][0]}" y1="${p[a][1]}" x2="${p[b][0]}" y2="${p[b][1]}" stroke="${active ? "#4e612d" : cutEdge ? "#a33d25" : "#8d8e80"}" stroke-width="${active ? 7 : cutEdge ? 2.5 : 1.5}" ${cutEdge ? "" : 'stroke-dasharray="5 5"'} opacity="${active ? 1 : cutEdge ? 0.85 : 0.7}"/>`;
  }
  for (let i = 0; i < n; i++) {
    const [x, y] = p[i];
    svg += bits[i]
      ? `<rect x="${x - 21}" y="${y - 21}" width="42" height="42" rx="3" fill="#e4c19f" stroke="#302f29" stroke-width="2"/>`
      : `<circle cx="${x}" cy="${y}" r="22" fill="#d4dac2" stroke="#302f29" stroke-width="2"/>`;
    svg += `<text x="${x}" y="${y + 6}" text-anchor="middle" font-size="16" font-weight="bold">${i}</text>`;
  }
  $("network").innerHTML = svg;
  if ($("vertices").children.length !== n) {
    $("vertices").replaceChildren();
    for (let i = 0; i < n; i++) {
      const button = document.createElement("button");
      button.onclick = () => {
        if (!ready()) return;
        stop();
        bits[i] = 1 - bits[i];
        edited = true;
        graph();
      };
      $("vertices").append(button);
    }
  }
  bits.forEach((b, i) => {
    const button = $("vertices").children[i];
    button.textContent = `${i}:${b}`;
    button.className = "part" + b;
    button.setAttribute("aria-label", `Vertex ${i}:${b}, part ${b}`);
    button.setAttribute("aria-pressed", String(b === 1));
  });
  $("cut").textContent = r.value;
  $("bound").textContent = r.bound;
  $("verdict").textContent = !r.valid
    ? "Witness failed validation."
    : r.certified
      ? "Certified optimal by this witness."
      : "Valid cut. This bound does not certify it.";
  $("argument").textContent =
    `${g.edges.length} edges − ${current.cycles.length} edge-disjoint odd cycles = upper bound ${r.bound}. This partition leaves ${r.uncut} edge(s) uncut.`;
  $("oracle").textContent =
    `Evaluation only: exhaustive optimum ${current.oracle}. ${r.value === current.oracle ? "This reviewed partition matches it." : `The reviewed cut is ${current.oracle - r.value} below it.`}`;
  $("edit-status").textContent = edited
    ? "Local review edit. The saved study result has not changed."
    : "Saved partition. Button labels show vertex:part; circles are part 0, squares part 1.";
  if ($("cycles").children.length !== current.cycles.length + 1) {
    $("cycles").replaceChildren();
    for (let i = -1; i < current.cycles.length; i++) {
      const button = document.createElement("button");
      button.onclick = () => {
        if (!ready()) return;
        stop();
        cycle = i;
        graph();
      };
      $("cycles").append(button);
    }
  }
  [...$("cycles").children].forEach((button, i) => {
    button.textContent =
      i === 0
        ? "No highlight"
        : `Cycle ${i} · ${current.cycles[i - 1].join("–")}`;
    button.setAttribute("aria-pressed", String(cycle === i - 1));
  });
  if ($("partition-table").open) {
    $("vertex-rows").innerHTML = bits
      .map((b, i) => `<tr><th scope="row">${i}</th><td>${b}</td></tr>`)
      .join("");
    $("edge-rows").innerHTML = g.edges
      .map(
        ([a, b]) =>
          `<tr><th scope="row">${a}–${b}</th><td>${bits[a] !== bits[b] ? "Cut" : "Uncut"}</td><td>${highlight.has([a, b].join(",")) ? "Highlighted witness" : "—"}</td></tr>`,
      )
      .join("");
  }
  $("cycle-detail").textContent =
    cycle < 0
      ? `${current.cycles.length} edge-disjoint odd-cycle witness(es), independently checked. Select one to highlight it.`
      : `Olive highlights cycle ${cycle + 1}. ${current.cycles[cycle].reduce((s, a, i, c) => s + Number(bits[a] === bits[c[(i + 1) % c.length]]), 0)} of its edges are uncut; every odd cycle needs at least one.`;
}
function dials() {
  if (!current) return;
  const state = phases(current, frame),
    n = current.n,
    width = Math.max(220, $("dials").getBoundingClientRect().width),
    cols = Math.min(n, Math.max(2, Math.floor(width / 80))),
    spacing = width / cols;
  $("dials").setAttribute(
    "viewBox",
    `0 0 ${width} ${Math.ceil(n / cols) * 110 + 5}`,
  );
  let svg = `<title id="dialTitle">Fixed-run oscillator phases at ${frame / 20} cycles</title><desc id="dialDesc">${state.map((v, i) => "Vertex " + i + ": " + v.toFixed(6) + " pi radians").join(". ")}. This is the separate fixed-horizon trace.</desc>`;
  state.forEach((v, i) => {
    const x = spacing * ((i % cols) + 0.5),
      y = 45 + Math.floor(i / cols) * 110;
    const a = v * Math.PI;
    svg += `<circle cx="${x}" cy="${y}" r="28" fill="#f4f0e5" stroke="#7d806c"/><line x1="${x}" y1="${y}" x2="${x + 23 * Math.sin(a)}" y2="${y - 23 * Math.cos(a)}" stroke="#a33d25" stroke-width="3"/><circle cx="${x}" cy="${y}" r="3" fill="#302f29"/><text x="${x}" y="${y + 51}" text-anchor="middle" font-size="14">v${i}</text>`;
  });
  $("dials").innerHTML = svg;
  $("frame").value = frame;
  $("frame").setAttribute(
    "aria-valuetext",
    `Checkpoint ${frame + 1} of101, ${(frame / 20).toFixed(2)} oscillator cycles`,
  );
  $("frame-value").textContent =
    `Checkpoint ${frame + 1}/101 · ${(frame / 20).toFixed(2)} of 5 oscillator cycles`;
  if (!timer) stop();
}
function decoder() {
  const lift = $("lift").value;
  $("decoder").textContent = ["default", "atol0.1", "fixed_angular"]
    .map(
      (k) =>
        `${{ default: "Released default", "atol0.1": "Released atol 0.1", fixed_angular: "Fixed angular tolerance" }[k]}: ${current.decoder[k][lift].cut === null ? "abstains" : "accepts cut " + current.decoder[k][lift].cut}`,
    )
    .join(" · ");
}
function render() {
  const study = $("study").value,
    policy = $("policy").value;
  const sum = index.datasets[study].summary;
  $("case-label").textContent =
    `${study === "holdout" ? "HOLDOUT" : "ORIGINAL"} CASE ${current.id + 1}/${sum.cases} · GRAPH ${group.graph.id + 1}`;
  $("origin").textContent =
    labels[policy] + " · saved cut " + current[policy].cut;
  $("initial-title").textContent =
    `Cut ${current.initial_greedy.cut} · no ODE work`;
  $("initial-detail").textContent = current.initial_greedy.certified
    ? "Initialization greedy already reaches the certificate bound here."
    : "Initialization greedy does not reach this certificate bound.";
  $("work-title").textContent =
    `${current.candidate.nfev.toLocaleString()} vs ${current.fixed.nfev.toLocaleString()} RHS evals`;
  $("work-detail").textContent =
    `Chunked wrapper vs fixed integration. The wrapper computed ${current.candidate.cycles} of 5 cycles. These counts do not include compilation or certificate costs.`;
  $("policy-rows").innerHTML = Object.keys(labels)
    .filter((k) => current[k])
    .map(
      (k) =>
        `<tr><th scope="row">${labels[k]}</th><td>${current[k].cut}</td><td>${k === "initial_greedy" ? 0 : current[k].nfev}</td><td>${verify(group.graph, current.cycles, current[k].bits).certified ? "Yes" : "No"}</td></tr>`,
    )
    .join("");
  $("history-rows").innerHTML = current.candidate.history
    .map(
      (h) =>
        `<tr><th scope="row">${h.chunk}</th><td>${h.cycles.toFixed(2)}</td><td>${h.cut}</td><td>${h.nfev}</td></tr>`,
    )
    .join("");
  graph();
  dials();
  decoder();
  phaseRows();
}
function phaseRows() {
  if (!ready() || !$("phase-table").open) return;
  $("phase-columns").innerHTML =
    '<th scope="col">Checkpoint</th><th scope="col">Cycles</th>' +
    Array.from(
      { length: current.n },
      (_, i) => `<th scope="col">Vertex ${i} (π rad)</th>`,
    ).join("");
  $("phase-rows").innerHTML = Array.from(
    { length: 101 },
    (_, i) =>
      `<tr><th scope="row">${i}</th><td>${i / 20}</td>${phases(current, i)
        .map((v) => `<td>${v}</td>`)
        .join("")}</tr>`,
  ).join("");
}
controls.forEach(
  (id) =>
    ($(id).onchange = () => {
      if (!index || $(id).disabled) return;
      if (id === "study") fillGraphs();
      loadCase();
    }),
);
$("reset").onclick = () => {
  if (!ready()) return;
  stop();
  bits = current[$("policy").value].bits.slice();
  edited = false;
  graph();
};
$("lift").onchange = () => {
  if (!ready()) return;
  stop();
  decoder();
};
$("frame").oninput = () => {
  if (!ready()) return;
  stop();
  frame = Number($("frame").value);
  dials();
};
$("play").onclick = () => {
  if (!ready()) return;
  if (timer) {
    stop();
    return;
  }
  if (motion.matches) {
    frame = frame === 100 ? 0 : frame + 1;
    dials();
    return;
  }
  frame = 0;
  dials();
  $("play").textContent = "Pause phase trace";
  const t = performance.now();
  timer = setInterval(() => {
    frame = Math.min(100, Math.floor((performance.now() - t) / 60));
    dials();
    if (frame === 100) stop();
  }, 50);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((e) => {
  if (!e[0].isIntersecting) stop();
}).observe($("dials"));
addEventListener("resize", () => {
  if (ready()) {
    graph();
    dials();
  }
  if (index && !$("budget").hasAttribute("hidden")) budget();
});
$("regression").onclick = async () => {
  if (!ready()) return;
  $("study").value = "original";
  fillGraphs();
  $("graph").value = "69";
  $("start").value = "1";
  $("offset").value = "0.01";
  $("policy").value = "candidate";
  await loadCase();
  if (!$("work").hidden) {
    $("bench").focus();
    $("bench").scrollIntoView({ block: "start" });
  }
};
try {
  $("note").value = localStorage.getItem("phase-proof-note") || "";
} catch {
  $("saved").textContent =
    "Device storage unavailable; download to keep your note.";
}
$("note").oninput = () => {
  stop();
  try {
    localStorage.setItem("phase-proof-note", $("note").value);
    $("saved").textContent = "Saved on this device.";
  } catch {
    $("saved").textContent =
      "Could not save locally. Download to keep your note.";
  }
};
function save(name, text, type) {
  const u = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement("a");
  a.href = u;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 1000);
}
$("json").onclick = () => {
  if (!ready()) return;
  stop();
  save(
    `phase-proof-${$("study").value}-case-${current.id + 1}-${$("policy").value}-review.json`,
    JSON.stringify(
      {
        source_revision: index.source_revision,
        study: $("study").value,
        graph: group.graph,
        case: current,
        selected_policy: $("policy").value,
        local_review: {
          edited,
          bits,
          verification: verify(group.graph, current.cycles, bits),
          note: $("note").value,
        },
        scope:
          "Saved small-graph software study; local edits are not recorded research outcomes",
      },
      null,
      2,
    ),
    "application/json",
  );
};
$("csv").onclick = () => {
  if (!ready()) return;
  stop();
  save(
    `phase-proof-${$("study").value}-case-${current.id + 1}-cut.csv`,
    cutCsv(group.graph, bits),
    "text/csv",
  );
};
$("history-csv").onclick = () => {
  if (!ready()) return;
  stop();
  save(
    `phase-proof-${$("study").value}-case-${current.id + 1}-history.csv`,
    historyCsv(current),
    "text/csv",
  );
};
function budget() {
  const s = index.datasets.holdout.summary;
  const max = s.actual_rhs_evaluations.fixed,
    width = Math.max(250, $("budget").getBoundingClientRect().width);
  $("budget").setAttribute("viewBox", `0 0 ${width} 180`);
  let svg =
    '<title id="budgetTitle">Actual RHS evaluation counts on the eight-vertex holdout</title><desc id="budgetDesc">Fixed integration 311546; wrapper 193721. Counts omit compilation and certificate costs.</desc>';
  [
    ["Fixed", max],
    ["Wrapper", s.actual_rhs_evaluations.candidate],
  ].forEach(([name, val], i) => {
    const y = 25 + i * 85;
    svg += `<text x="12" y="${y}" font-size="14">${name} · ${val.toLocaleString()} evaluations</text><rect x="12" y="${y + 13}" width="${(val / max) * (width - 24)}" height="22" fill="${i ? "#4e612d" : "#a33d25"}"/>`;
  });
  $("budget").innerHTML = svg;
}
async function init() {
  const epoch = ++initEpoch;
  ++nonce;
  index = group = current = null;
  $("budget").setAttribute("hidden", "");
  busy(true, "Loading and verifying the evidence index…");
  $("retry").hidden = true;
  try {
    const [r, p] = await Promise.all([
      fetch("index.json", { cache: "no-store" }),
      fetch("index-pin.json", { cache: "no-store" }),
    ]);
    if (!r.ok || !p.ok) throw Error("Index absent");
    const [b, pin] = await Promise.all([r.arrayBuffer(), p.json()]);
    if ((await digest(b)) !== pin.sha256) throw Error("Index mismatch");
    if (epoch !== initEpoch) return;
    index = JSON.parse(new TextDecoder().decode(b));
    fillGraphs();
    $("budget").removeAttribute("hidden");
    budget();
    await loadCase();
  } catch {
    if (epoch !== initEpoch) return;
    index = group = current = null;
    busy(true);
    $("status").textContent =
      "Evidence index unavailable. Retry to load verified cases.";
    $("retry").hidden = false;
  }
}
motion.addEventListener("change", stop);
$("note").addEventListener("focus", stop);
$("partition-table").addEventListener("toggle", () => {
  stop();
  if (ready()) graph();
});
$("phase-table").addEventListener("toggle", () => {
  stop();
  phaseRows();
});
for (const id of ["partition-table", "phase-table"])
  $(id).addEventListener("focusin", stop);
$("retry").onclick = () => (index ? loadCase(true) : init());
init();
