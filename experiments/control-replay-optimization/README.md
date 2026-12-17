# Exact control replay: CPU optimization experiment

**Experimental; the overall real-time acceptance gate still fails.** This directory contains a complete, tested control-replay candidate. It is separate from the default processor and is not an MPC release or installation.

The work preserves experimental H3's short-silence correction while reducing the cost of rebuilding control states when audio wakes. H3 still has sonic differences from Sausage Fattener; preserving H3 output does not establish identity with that plugin.

## What changed

- Reuse a live control state only when exact target-word history and that stage's frame count prove equivalence.
- Return the target only when a conservative finite-time certificate proves the original recurrence has already reached it.
- Share independent replay operations in Float2/Float4 lanes, with exact stagnation repair at batch boundaries. Speculative compressor states are consumed only after its own actual wake; otherwise they are discarded.
- Use an exact integer-distance recurrence and constant-stride run skipping where the original Float32 arithmetic permits it. An inexpensive exact warmup helps the separate Gain/Fatness paths.

The final hybrid retains the conservative shared-replay stopping policy. An earlier candidate stopped shared work sooner; that helped single-control paths but slowed several combined-control cases. Its complete measured results remain in [BASELINE-WARMUP-RESULTS.json](BASELINE-WARMUP-RESULTS.json). Other intermediate results are retained alongside it. No response approximation, added delay, Color change or removed oversampling option is introduced. See [PROOF.md](PROOF.md) for the arithmetic and scope.

## Validation

- **1,042 complete recordings / 1,394,256,824 Float32 words** match original H3 exactly.
- **300 adversarial wake cases / 31,817,712 words per role** match the original, optimized and instrumented processors. Coverage includes 135 consumed partial compressor replays and 96 discarded partials.
- Full processors also pass AddressSanitizer/UndefinedBehaviorSanitizer with distinct original/optimized class names. Published construction checks include rounding ties, signed zeros, changed targets and empty histories.
- Native, ARM32 Cortex-A17 and ARM64 Cortex-A55 builds succeed. Official ARM ELF checks report zero errors and warnings. The native raw build retains unused-symbol warnings; this is not package/skin or hardware validation.

## Callback timing and remaining failures

All timings measure complete `processReplacing` callbacks on a native ARM Mac. A callback must meet `frames / host rate` and retain half the observed H2 baseline headroom. All measured maxima are retained. No signal alignment, normalization, fitted delay or timing allowance for plugin latency is used. Raw latency remains 0 samples and the wrapper remains 32 samples.

| Measured panel | Deadline pass | Half-headroom / full gate |
|---|---:|---:|
| Initial wake, active and lifecycle panel | 71/71 | 70/71 full gate |
| Combined late-control changes, 5–250 ms quiet | 32/42 | 31/42 |
| Gain-only / Fatness-only changes | 23/24 | 22/24 |

The documented **44.1 kHz MPC profiles pass** the tested short-prefix and single-control timing checks, including 1× and 8×. These are Mac proxies, not measurements on MPC hardware. MPC's SDK documents a fixed 44.1 kHz host rate, usually 128-frame blocks and a 32-frame minimum. The 48 kHz wrapper is a compatibility test; 192/384 kHz profiles are desktop/stress coverage. The 384 kHz ×8 profile is an extreme diagnostic, not an MPC mode.

At raw 384 kHz / 32 frames the deadline is **83.333 µs**. Selected worst complete-callback times from the isolated-control panel are:

| Change | Original H3 | Candidate | Deadline |
|---|---:|---:|---|
| Gain Only, 180 ms quiet | 468.791 µs | 34.459 µs | Pass |
| Fatness Only, 80 ms quiet | 379.333 µs | 86.333 µs | **Fail** |
| Fatness Only, 180 ms quiet | 460.083 µs | 81.833 µs | Pass |


The remaining failures are listed individually in [RESULTS.json](RESULTS.json), along with source hashes and immutable local receipt hashes. Passing some startup fixtures does not prove general real-time safety. The default plugin still starts new instances/factory programs at **1×**, retains the higher modes and preserves saved choices; this experiment does not replace that processor.

## Reproduce the portable checks

With Python 3 and a C++17 compiler:

```sh
python3 experiments/control-replay-optimization/run_checks.py
python3 experiments/control-replay-optimization/run_checks.py --sanitizers --cases 4000
```

The runner verifies that the tested helper bodies match `model.cpp`. It compares certificates, history predicates, paired/vector replay and integer-distance kernels with literal replay. These checks do not load a commercial plugin.

Full synthetic processor comparisons additionally require the MPC plugin SDK headers:

```sh
python3 experiments/control-replay-optimization/run_processor_checks.py \
  --sdk /path/to/mpc-plugin-builder-sdk --sanitizers
```

That runner reconstructs original H3 by reversing the included patch inside its build directory, verifies its source hash, and checks 300 complete processor cases. Construction/processor equivalence checks are separate from timing acceptance. Raw recordings, complete timing captures and build binaries remain local; their hashes are recorded in RESULTS.json. No MPC installation or restart was performed.
