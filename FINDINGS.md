# Phase & Proof: inspectable stopping for an Ark oscillator solver

We extended Ark's oscillator-based Max-Cut example with a small combinatorial certificate and a stopping wrapper. On a separately registered eight-vertex holdout, an incumbent-retaining wrapper reached the exact optimum in 240/256 cases, compared with 237 for fixed integration followed by the same greedy improvement and 164 for the same greedy improvement at initialization. It used 193,721 actual integration RHS evaluations versus 311,546 for fixed integration: 37.82% fewer evaluations.

These are small, authored software-simulation results. They do not establish a hardware speedup, energy saving, large-graph result or general solution to Max-Cut. Ordinary greedy search is a strong control here and receives explicit credit.

## Paper and executed implementation

Related paper: Yu-Neng Wang, Glenn Cowan, Ulrich Rührmair and Sara Achour, *Design of Novel Analog Compute Paradigms with Ark*, arXiv:2309.08774v3. We read its full 13-page preprint, including compiler/validator algorithms, three case studies, figures and references. This does not claim reading the 18-page published ACM version.

The paper already demonstrates that relaxing phase-decoding tolerance can recover solver success under mismatch. We do not claim that observation as our extension. Our experiment adds inspectable optimal-cut certificates, actual integration stopping, a strong initialization control, and a prospective incumbent-retention holdout.

Executed source: WangYuNeng/Ark at `b7c92449685b4e4be2abc4f50157dd766304ccf2`. We used its unchanged OBC specification, ArkCompiler and compiled SciPy integration program. The current implementation's coefficients, normalized phase units and tolerance implementation differ from the preprint. Consequently this is a current-source extension, not a reproduction of Table 1. No compiler patch was applied. JAX was installed for CPU imports, but the scored trajectories used the native SciPy backend.

## Original registered study: 896 cases

Inputs were frozen before scoring: every labelled four-vertex graph, 48 hash-selected connected six-vertex graphs, four initial states, and zero or 1% relative coupling-offset variation. Matched arms share each graph, start and sampled native attributes. Fixed integration runs for five oscillator cycles. The certificate wrapper checks at initialization and after each of 20 actual native integration chunks.

| Measure | Initialization greedy | Fixed integration + greedy | Certificate wrapper |
|---|---:|---:|---:|
| Exact optimum reached | 794 / 896 | 837 / 896 | 857 / 896 |
| Optimality certificate obtained | 762 / 896 | Not used for stopping | 825 / 896 |
| Actual ODE RHS evaluations | 0 | 758,215 | 101,910 |

The wrapper returned 20 better cuts than fixed integration, 876 ties and no worse cuts. It obtained 63 certificates beyond those available to initialization-greedy. Every certificate was valid. Many cases needed no integration because the ordinary greedy control already reached the bound.

The first candidate nevertheless had **one regression versus initialization-greedy**: case 557 started with cut 6 and returned cut 5. Its bound was 7 while the true optimum was 6, so no certificate was available. The candidate discarded an earlier best cut as the dynamics evolved. This failure remains in the original records and motivated the separate holdout; the first results were not rewritten.

## Prospective eight-vertex holdout: 256 cases

After the first study, we registered a bookkeeping correction that retains the best cut encountered, including initialization. This is conventional incumbent retention, not a novel search algorithm. We froze 32 new connected eight-vertex graphs, four starts and two offset conditions before evaluating them. Their graph size is disjoint from the original population.

The guarded and unguarded wrappers share the same actual chunked execution because retaining an incumbent does not change the certificate stopping condition. Only the returned incumbent differs. The exact optimum is computed for evaluation and never consulted by the wrapper.

| Measure | Initialization greedy | Fixed + greedy | Unguarded wrapper | Incumbent-retaining wrapper |
|---|---:|---:|---:|---:|
| Exact optimum reached | 164 / 256 | 237 / 256 | 238 / 256 | 240 / 256 |
| Actual RHS evaluations | 0 | 311,546 | 193,721 | 193,721 |

The guarded wrapper returned three better cuts than fixed integration and 253 ties, with no worse cuts. Against initialization-greedy, it returned 76 better cuts and 180 ties. Against the unguarded wrapper it improved two cuts and tied 254. Dominance over its retained incumbents follows by construction; the empirical findings concern the new graph behavior and evaluation counts.

Only 135/256 holdout cases obtained certificates, compared with 86 at initialization. The odd-cycle bound was loose in 120/256 cases. Of the 240 optimal outcomes, 105 were optimal according to exhaustive evaluation but could not be certified by this bound. Absence of a certificate is therefore not proof of a bad cut. Sixteen holdout cases remained suboptimal.

## What the certificate proves

A simple odd cycle must leave at least one edge uncut. Our upper bound subtracts the number of edge-disjoint odd cycles in a deterministic packing from the graph's edge count. If a proposed cut equals that bound, the cut is optimal. A separate checker validates the cycles, edge disjointness, graph membership and cut value.

The packing is deliberately cheap and can be loose. This bound is not claimed new. The application contribution is to make its stopping decision and supporting evidence inspectable beside the analog trajectory.

## Secondary decoder audit

Adding an integer number of full periods leaves physical phases unchanged. In the original population, the released default decoder accepted 597 cases without a lift, but 893 and 892 after minus/plus 16 periods. Its relative-tolerance term grows with the unwrapped phase. A fixed angular-distance decoder accepted 818 cases under each representation. On the holdout, its corresponding acceptance was 180 under all three representations, while the source default varied from 102 to 253/249.

These lifted representations were evaluated on recorded final phases, not physically simulated as additional trajectories. Higher acceptance does not mean better cut quality. The audit is separate from the certificate experiment and is not a claim about the paper's reported decoder results.

## Independent verification and reproduction

Independent checks reconstruct both input selections, all 576 starts, exact optima, cut values, odd-cycle certificates, greedy paths, chunk/RHS accounting, lifted decoders and every summary field. There were zero false certificates.

A separately written mathematical RHS and tighter RK45 integration checked all 896 original and 256 holdout fixed trajectories against native compiled DOP853. All final greedy cut values agreed. Maximum absolute normalized-phase differences were approximately 3.65e-6 and 2.56e-6 respectively. This supports the tested numerical results; it does not prove all possible solver settings equivalent.

Fresh native subprocesses reproduced all five artifacts byte for byte in each population, including full traces, records, journal, summary and completion record. See FRESH_REPRODUCTION.json and HOLDOUT_FRESH_REPRODUCTION.json. The independent dynamics checks cover fixed trajectories; native chunk traces additionally have fresh-run equality, policy reconstruction and combinatorial certificate checks, rather than a separate solver reconstruction of every chunk.

Protocol `4fb1f0c`, bridge/algorithms `28b76df`, and full harness/checker `66bb6a9` preceded original scoring. The holdout protocol, inputs and guard were committed at `db46595` before its first execution. First executions completed successfully; their original logs and records remain retained.

## Limits and provenance

Only 4-, 6- and 8-vertex authored unweighted graphs were tested, with one model family, two offset conditions and a fixed five-cycle budget. The greedy control, small finite oracle and simple bound are central limitations. RHS evaluations omit compilation, certificate construction and other wrapper costs; they are not wall-clock speedup or analog-energy measurements. The authors' default solver settings and published benchmark were not reproduced.

The current upstream tree has no root license declaration; its fetched implementation is retained privately and is not vendored or redistributed. Public work can contain our wrapper/checkers and authored numerical records with pinned acquisition instructions and source attribution. Source reading is recorded precisely; the entire 156-entry repository was not read or executed.
