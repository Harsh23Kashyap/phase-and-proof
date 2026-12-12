# Registered Ark cut-certificate study

Frozen before any scored OBC simulation. Related work: Wang, Cowan, Rührmair and Achour, *Design of Novel Analog Compute Paradigms with Ark*, arXiv2309.08774v3 (13pages, read in full). The tested implementation is WangYuNeng/Ark at b7c92449685b4e4be2abc4f50157dd766304ccf2.

## Scope and questions

We extend the OBC Max-Cut example with a reviewable cut certificate and a stopping rule. Does a sound graph upper bound let a wrapper terminate native oscillator integration without losing solution quality, and how much useful work does that add beyond ordinary greedy local search at initialization? We also audit the released phase decoder under integer-period lifts, a secondary representation-invariance diagnostic.

This does not reproduce Table1: the current released locking coefficient is1.2×795.8MHz, whereas the preprint uses1e9; source phases are normalized by pi and source tolerance implementation differs from the paper's prose. Current-source parameters and our graph census remain explicit. No hardware, analog energy, chip latency or cryptographic security claims.

## Frozen inputs

All64 labelled simple unweighted graphs on4vertices (including disconnected/empty). Add48 connected6vertex graphs chosen by lexicographically sorting SHA256('ark-cut-v1:'+decimal15bitgraphmask) among all connected6vertex graphs and taking the first48. Four starts per graph from numpy.default_rng(20261213+graph_index*4+start).uniform(-1,1,n), expressed in normalized phase units. Two coupling-offset conditions:0 or0.01relative standard deviation, sampled once per graph/start via the native CDG execution-data routine with seed100000+graph_index*4+start. Total896 graph/start/offset cases. Matched arms share exact graph, initial state and sampled attributes.

## Arms and fixed integration

Use the native OBC specification and native ArkCompiler SciPy program, without a source patch. Every graph has one negative k=-1 coupling per undirected edge and one k=1 self-lock edge per node. Read the native mappings to pass the same state and sampled attributes to both integration arms. CPU float64, SciPy DOP853, rtol1e-8, atol1e-10; five source oscillator cycles maximum.

A. Fixed native integration for five cycles. Decode final normalized phases by nearest binary phase and apply deterministic best-positive-single-flip local improvement (largest gain first, lowest vertex tie-break) to a local optimum.
B. Certificate wrapper: same greedy improvement at initialization and after each of20 equal native integration chunks. Stop only when the resulting cut equals the independently checkable upper bound below. If no certificate appears, complete all20chunks and return the final greedy cut. Store actual integration RHS evaluations and simulated cycles. This is actual chunked execution, not estimated replay savings.
C. Strong cheap control: the identical deterministic greedy algorithm at initialization, without any ODE integration. Also report certificate coverage for this arm. No claim of a new local-search algorithm.
D. Released phase_to_assignment is evaluated on fixed-arm final phases×pi using its default tolerance and atol0.1,rtol0.01; unknown output remains an abstention. Secondary: repeat after adding -16/0/+16 full periods, preserving all physical phases. Compare coverage/cut consistency with a fixed angular-distance decoder (tolerance0.1radian). No lifted trajectory is claimed physically simulated.

## Certificate, oracle and endpoints

Construct all simple odd cycles of lengths3and5, canonicalized by starting at the minimum vertex and choosing the smaller traversal direction. In lexicographic (length,vertex tuple) order, greedily retain edge-disjoint cycles. Upper bound U=number_of_edges-number_of_retained_cycles: every odd cycle leaves at least one of its edges uncut. The certificate contains each cycle plus the returned cut; a separate checker verifies disjointness, graph membership and cut equality to U.

The exact optimum is computed by enumerating2^(n-1)partitions for evaluation only; never used by the stopping wrapper. Primary endpoints over all896cases: certificate coverage, zero false optimality certificates, total and mean actual RHS evaluations versus fixed native integration, plus paired cut-size wins/ties/losses. The strong initialization-greedy control is reported alongside, including how many additional certified/optimal cases the oscillator wrapper adds. Do not hide graphs with loose bounds; U need not equal optimum.

Report full per-size/per-offset results and raw final states, chunk histories, RHS counts, graph masks, starts, sampled offsets and oracle values. No tuning, repeated-seed selection or dropping failures. CPU wall times may be saved but no general speedup claim is based on them.

## Independent checks and numerical sensitivity

Before interpreting results, independently verify graph selection, all exact optima, all cut values, every odd-cycle certificate and RHS accounting. Reconstruct the mathematical OBC dynamics from saved graph/offset values and compare native fixed-arm trajectories with an independent SciPy RK45 solve at tighter rtol1e-10/atol1e-12 for all896cases. Phase differences near decision boundaries must be reported; final cut agreement is not assumed. Certificate soundness is combinatorial and independent of ODE tolerance.

Save initial failures, unchanged-source hashes, execution versions and a fresh native run. Primary result publication requires independent checks and fresh artifact equality or an explicit numeric reproducibility limit. Do not regenerate inputs or alter constants after examining outcomes.

## Source distribution

The repository has no root license declaration in its current tree/setup metadata (only examples/cnn has a separate LICENSE). Keep fetched implementation private and do not vendor or redistribute it. Public deliverables may contain our own wrapper/checker, saved authored inputs/results, source hashes and acquisition instructions, with attribution and this limitation. No source-license grant is inferred.
