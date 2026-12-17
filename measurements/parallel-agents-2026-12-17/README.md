# Five Fatstack matching experiments

All five agents completed real computational experiments. **No candidate is accepted for production.** Compressor interpolation yields a small isolated numerical improvement, and exact startup replay acceleration works at the tested extreme rate, but broader accuracy or ordinary-rate CPU regressions block adoption. Neither result establishes audible improvement or sonic equality with Sausage Fattener.

| Experiment | Tested mechanism | Measured result | Disposition |
| --- | --- | --- | --- |
| [Color targets](color-targets/REPORT.md) | Double Color target arithmetic with final normalized coefficients stored as Float32 | Color25 full RMS improves 0.074–0.080%; Color100 introduces peak/RMS regressions across six known records | Reject |
| [Dynamics precision](dynamics-precision/REPORT.md) | Interpolate neighboring public float-power results using the original double detector ratio | Isolated dynamics mean RMS improves 1.18–2.73%; broader 66 audio cases include 18 RMS regressions and one peak regression; worst errors and pass counts unchanged | Research only; reject general promotion |
| [Color scheduling](color-scheduling/REPORT.md) | Use previous-sample Color smoother values at the established coefficient update phase | Negligible Color25 benefit; Color100/Fatness100 peak error grows from 0.000103 to 0.000327 FS | Reject |
| [Limiter shaping](limiter-shaping/REPORT.md) | Float32 limiter scalar and table-interpolation arithmetic | Four tiny RMS regressions, two ties; all six maximum errors unchanged | Reject |
| [Startup recovery](startup-recovery/REPORT.md) | Exact Float32 recurrence acceleration by jumping constant-ULP plateaus | All 3,960 helper comparisons pass; all 24 accelerated complete outputs equal prior H3 exactly. Helper 3.39–6.86x faster at 3.072 MHz, but 1.5–7.3x slower at tested ordinary rates | Research only; CPU regressions block promotion |

The startup audio accuracy gains already belong to the prior V21 H3 candidate. This experiment preserves those exact words; it adds no new accuracy gain. Helper timings do not establish complete callback deadlines or MPC hardware performance. Compressor percentages describe reductions in very small numerical error, not sonic-similarity percentages.

## Baseline and execution

The requested repository `/Users/cnolet/fatstack-mpc` contains older research and existing modifications. Discovery identified the newer accepted H2 implementation in `/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK`, clean checkpoint `e5ca2137289f1c07e018ded9d94fc9cdd44d66e1`. All completed native experiments use its accepted raw H2 source SHA256 `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6` as the production baseline. The startup experiment additionally compares the previously rejected H3 with its accelerated H4 successor.

Full retained research/audio and existing executors live under `/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc`. Existing V23 work, old failed trials and reserved validation material remain untouched.

Five distinct agents ran in two overlapping waves because this session permits four active agents including the coordinator. Every worker owned a separate experiment directory and used shared sources/reference recordings read-only. Private source patches, reproducible code, compiler commands, freezes, metrics, and complete native output WAVs/arrays remain in the linked folders. No new reference captures were required.

## Verification

The coordinator separately reloaded and recomputed full stereo RMS/max for **322 complete native outputs** from the five experiments. All reported scores reproduced exactly. These are reused selection/regression recordings and controls, including silence, rather than 322 independent test conditions.

- [Color and limiter audit](COLOR-METRIC-AUDIT.json): 36 WAVs, frozen dependency hashes and all complete raw errors.
- [Dynamics audit](DYNAMICS-METRIC-AUDIT.json): 214 arrays, output/source/dependency hashes, every complete raw error and nine golden controls.
- [Startup audit](STARTUP-METRIC-AUDIT.json): 72 WAVs, all complete errors and hashes, 24 exact H4/H3 matches, 24 H2/H3 cache pairs, 1,960 retained construction rows and 140 helper timing observations. The additional 2,000 randomized outcomes are producer summaries, not independently rerun cases.
- [Independent accelerator source review](dynamics-precision/SOURCE-REVIEW.md): no counterexample found under the stated normal Float32 round-to-nearest environment; other floating-point environments require separate verification.
- [Source-preservation audit](SOURCE-AUDIT.json): 129 inventoried source/document files unchanged; requested and canonical Git HEAD/status unchanged. The older checkout's preexisting edits are preserved.

`audit_color.py`, `audit_dynamics.py` and `audit_startup.py` reproduce the coordinator metric checks. `session.py` checks the repository snapshot in `SESSION-BASELINE.json`. Audio and binaries remain local; `.gitignore` excludes generated payloads from accidental commits.

## Interpretation and next work

Primary scores retain complete raw stereo recordings, prefixes, transitions and tails. No fitted gain, normalization, alignment, latency compensation or trimming enters those scores. Diagnostic windows are explicitly separate. None of these experiments is independent fresh-reference validation or a blind listening study. All failures and regressions remain available, including the dynamics worker's excluded first attempt with incorrect old-range Gain normalization.

The latest reference-matching policy supersedes the old requirement that all control histories converge identically: a general causal mechanism may reproduce measured reference history effects, while per-recording or history-indexed correction tables remain excluded.

The larger unresolved target remains Color state/numerical behavior; the tested endpoint cast and one-sample control order do not explain it. Compressor interpolation preserves a useful precision observation but barely changes broad errors and needs a better general state/gain hypothesis. Exact plateau replay is a useful building block for further CPU research, but a revised strategy would need ordinary-rate nonregression, exact-word checks and complete callback timing before adoption.

Production DSP, installed plugins, device state and release artifacts are unchanged.
