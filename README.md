# Phase & Proof

An oscillator-cut certificate review bench related to Wang, Cowan, Rührmair and Achour’s [Ark preprint](https://arxiv.org/abs/2309.08774v3).

[Interactive study](https://harsh23kashyap.github.io/phase-and-proof/)

The eight-vertex holdout wrapper reached the exact optimum in 240/256 authored cases, compared with 237 for fixed integration and 164 for initialization greedy. It used 37.82% fewer integration RHS evaluations; compilation, certificate costs, wall-clock speed and hardware energy are not established by that count. The bound certified only 135 outcomes. The original unguarded candidate’s regression remains in the records and explorer.

The application reviews all 1,152 saved cases, validates odd-cycle certificates, permits local partition edits, and exports review notes and edge-level cuts. Its fixed-run phase animation uses exact saved checkpoints, separately labelled from the chunked stopping path.

See [findings](FINDINGS.md), [original protocol](PROTOCOL.md), [prospective holdout](HOLDOUT_PROTOCOL.md), [reading scope](PAPER_READ_COVERAGE.json), and [QA](LOCAL_QA.md). Scientific records are sealed in EVIDENCE_SEAL.json. Full fixed trajectories are retained in results; fresh native runs reproduced both studies byte for byte.

## Check saved evidence

Use Python with NumPy 2.3.2 and Node 24. No upstream source or model is needed for these checks:

```sh
python study/check.py
python study/check_holdout.py
python study/check_inputs.py
python study/check_holdout_inputs.py
python study/check_policies.py
python study/check_site.py
python study/check_manifest.py
node study/check_engine.mjs
```

Serve `website/` with a local HTTP server. The source runner uses a separately acquired pinned Ark checkout; see SOURCE_HASHES.json, study/native_bridge.py and REPRODUCTION_ENVIRONMENT.txt. The full environment and source reading boundaries are recorded rather than claiming a package-wide reproduction.

## Attribution and redistribution

Tested upstream revision: WangYuNeng/Ark b7c92449685b4e4be2abc4f50157dd766304ccf2. We found no root license declaration at that revision. Upstream implementation and paper files are private local inputs under ignored sources/ and are not redistributed. This repository publishes our authored protocols, runners, independent checkers, numerical results and interface. The paper already studies decoder-tolerance recovery; the incumbent guard is ordinary search bookkeeping. Neither is claimed as a new optimization algorithm.
