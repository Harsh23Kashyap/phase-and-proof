export const labels = {
  guarded: "Incumbent-retaining wrapper",
  candidate: "Original certificate wrapper",
  fixed: "Fixed integration + greedy",
  initial_greedy: "Initialization greedy",
};
export function cut(edges, bits) {
  return edges.reduce((s, [a, b]) => s + Number(bits[a] !== bits[b]), 0);
}
export function verify(graph, cycles, bits) {
  const edges = new Set(graph.edges.map((e) => e.join(","))),
    used = new Set();
  let valid = bits.length === graph.n && bits.every((v) => v === 0 || v === 1);
  for (const c of cycles) {
    if (![3, 5].includes(c.length) || new Set(c).size !== c.length)
      valid = false;
    for (let i = 0; i < c.length; i++) {
      const e = [c[i], c[(i + 1) % c.length]].sort((a, b) => a - b).join(",");
      if (!edges.has(e) || used.has(e)) valid = false;
      used.add(e);
    }
  }
  const bound = graph.edges.length - cycles.length,
    value = cut(graph.edges, bits);
  return {
    valid,
    bound,
    value,
    certified: valid && value === bound,
    uncut: graph.edges.length - value,
  };
}
export function find(group, start, offset) {
  return group.cases.find(
    (r) => r.start_id === Number(start) && r.offset_rstd === Number(offset),
  );
}
export function phases(record, frame) {
  return record.fixed_trace.map((a) => a[frame]);
}
export function cutCsv(graph, bits) {
  return (
    "source,target,is_cut\n" +
    graph.edges
      .map(([a, b]) => [a, b, Number(bits[a] !== bits[b])].join(","))
      .join("\n") +
    "\n"
  );
}
export function historyCsv(record) {
  return (
    "chunk,cycles,cut,rhs_evaluations\n" +
    record.candidate.history
      .map((h) => [h.chunk, h.cycles, h.cut, h.nfev].join(","))
      .join("\n") +
    "\n"
  );
}
