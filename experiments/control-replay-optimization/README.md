# Exact control replay: CPU optimization experiment

**Experimental; the overall real-time acceptance gate still fails.** This directory preserves the complete candidate and its checks. It is not wired into the default plugin build, and it does not constitute a release or an MPC installation.

The candidate preserves the short-silence reference-matching correction studied in [V21](https://github.com/cjnolet/fatstack-mpc/blob/d5460f88308110b7e2b17388835e67e10063689a/measurements/refinement-v21-2026-12-16/README.md), while avoiding replay work in two provably equivalent cases:

1. Reuse the live control state when exact target-word history and frame counts prove it already equals the requested replay.
2. Return the exact target when a conservative finite-time bound proves the original Float32 recurrence has already absorbed it.

The independent makeup/threshold replays also run together in batches of eight. Otherwise the original replay executes. No approximate decay output, audio delay, settings-specific correction, oversampling-mode removal or change to Color is introduced. [PROOF.md](PROOF.md) explains the reasoning and its supported domain.

## Run the construction checks

With Python 3 and a C++17 compiler:

```sh
python3 experiments/control-replay-optimization/run_checks.py
```

For AddressSanitizer and UndefinedBehaviorSanitizer:

```sh
python3 experiments/control-replay-optimization/run_checks.py --sanitizers --cases 4000
```

The runner verifies that the tested helper excerpts match `model.cpp`, then checks the absorption certificate against literal replay and the history predicates against independently replayed states. The paired replay also receives 8,000 literal-replay comparisons. Tests cover signed zeros, changed/returning targets, empty histories, mismatched counts and counter overflow. They do not load Sausage Fattener.

`model.cpp` and `bridge.cpp` also preserve the complete native experimental processor/render interface. Building those requires the MPC plugin SDK headers (`mpc_plugin.h`); it is separate from the dependency-free checks above.

## Recorded results and remaining failures

- 1,042 complete retained recordings / 1,394,256,824 Float32 words match original H3 exactly. This preserves its remaining reference differences as well as its improvements.
- Native, ARM32 Cortex-A17 and ARM64 Cortex-A55 builds compile. ARM builds are not hardware timing measurements.
- In the original 0.75-second startup fixture, the extreme 384 kHz/8x/32-frame Mac proxy falls from 3.001375 ms to 0.049459 ms. All 34 initial-wake configurations, including four added late-target cases, pass their deadline and headroom checks.
- In the new complete initial/lifecycle/active panel, all optimized-candidate maxima meet their deadline and headroom limits. The overall screen remains 70/71 because an H2 baseline active callback misses its own deadline at the extreme 384 kHz/8x/32-frame diagnostic; this is retained as a baseline failure, not silently admitted as a valid comparison. The previous candidate's separate active headroom failure is retained in [BASELINE-CERTIFIED-RESULTS.json](BASELINE-CERTIFIED-RESULTS.json).
- A broader late-target sweep at shorter prefixes **still fails**: 15 of 28 first-wake conditions meet their deadline, and 12 retain the required headroom. Raw 192/384 kHz and extreme 384 kHz/8x cases remain too slow in several conditions. The 44.1 kHz/8x MPC wrapper proxy now meets both the deadline and headroom limits at all seven tested prefixes. These gains do not prove general real-time safety.

These are native ARM Mac timings, not real MPC scheduling evidence. The default MPC build starts at 1× and retains the optional higher modes; this experimental replay processor is not enabled in that build. [RESULTS.json](RESULTS.json) retains the measured maxima, source identities and failure status. Raw recordings, timing captures and build binaries remain local; their hashes are retained in the local experiment receipts.

The next task is an exact faster fallback for short, late-changing histories. General real-time safety and sample identity with Sausage Fattener remain unestablished.

For a concrete remaining short-prefix case at raw 192 kHz / 32 frames and 80 ms quiet, original H3 falls from 0.196292 ms to 0.129000 ms and now meets the 0.166667 ms deadline, while still missing its half-headroom target. At 120 ms quiet it remains 0.171625 ms against that deadline. All failures and full output hashes remain retained.
