# Exact replay and stereo-filter CPU experiment

**Experimental; the overall real-time acceptance gate still fails.** This complete candidate is separate from the default processor. It is not an MPC release or installation.

The new change processes independent LEFT/RIGHT filter states together while preserving each original multiply/FMA, signed-zero unity shortcut and per-channel nonfinite reset. It retains the earlier exact control-replay optimizations. [PROOF.md](PROOF.md) describes both. The canonical raw processor and installed MPC are unchanged.

## Measured CPU improvement

A fresh paired comparison alternates the previous hybrid and stereo candidate in independent native ARM Mac processes. All complete audio outputs match. The table shows median **whole active callbacks** after 0.75 seconds of real quiet input; units are microseconds. Every measured maximum and the shorter-prefix results remain in [RESULTS.json](RESULTS.json), including cases where a candidate maximum is higher. These medians do not replace the deadline/headroom gates.

| Profile | Previous µs | Stereo µs | Less processing time |
|---|---:|---:|---:|
| 44.1 kHz / 1× / 32 frames | 3.333 | 2.250 | 32.5% |
| 44.1 kHz / 1× / 128 frames | 11.875 | 7.334 | 38.2% |
| 44.1 kHz / 8× / 32 frames | 38.416 | 31.292 | 18.5% |
| Raw 192 kHz / 32 frames | 1.750 | 1.000 | 42.9% |
| Raw 384 kHz / 32 frames | 1.750 | 1.000 | 42.9% |
| Extreme 384 kHz / 8× / 32 frames | 36.875 | 31.270 | 15.2% |


These are Mac proxies, **not MPC hardware timings or channel-count guarantees**. The documented MPC host rate is fixed at 44.1 kHz, usually 128 frames with a 32-frame minimum. The 48 kHz wrapper is compatibility coverage. Raw 192/384 kHz and extreme 384 kHz ×8 are desktop/stress coverage; the latter is not an MPC operating mode.

## Exact audio and validation

- **1,042 complete recordings / 1,394,256,824 Float32 words** remain identical to original experimental H3. This preserves H3's known short-silence improvements and its remaining differences from Sausage Fattener; it is not identity with the commercial plugin.
- **300 adversarial wake cases / 31,817,712 words per role** match original, optimized and instrumented processors. The public reconstructed-original comparison also passes ASan/UBSan with distinct class names.
- **20,000 native kernel cases / 5,083,128 output words**, including complete state objects, match scalar filters under default and denormal-flushing modes. Another 8,000 kernel cases pass sanitizers.
- Native/ARM32/ARM64 builds succeed. Official ARM ELF validation reports zero errors/warnings; the native raw build retains its unused-symbol warnings. No ARM32 audio execution or MPC hardware validation is claimed.

## Remaining timing failures

A complete callback must meet `frames / host rate` and retain half the observed H2 headroom. Maxima retain every outlier. Raw latency stays 0 samples; the MPC wrapper stays 32 samples. No signal shift, fitted gain, normalization or extra callback time is granted for latency.

| Measured panel | Deadline pass | Full/headroom gate |
|---|---:|---:|
| Initial wake, active and lifecycle | 71/71 | 71/71 |
| Combined late-control changes, 5–250 ms quiet | 37/42 | 31/42 |
| Gain-only / Fatness-only changes | 24/24 | 22/24 |

The measured 44.1 kHz MPC-rate profiles pass. In these panels the remaining deadline misses are confined to the extreme 384 kHz ×8 diagnostic; some raw 384 kHz conditions still fail the stricter headroom test. No failed row is removed or attributed to scheduling without proof. A bounded screen does not establish general real-time safety.

[BASELINE-HYBRID-RESULTS.json](BASELINE-HYBRID-RESULTS.json) preserves the previously pushed candidate; older baselines remain alongside it. Rejected/unfinished arithmetic prototypes remain separate. The shipping processor still defaults new instances/factory programs to **1×**, retains optional higher modes and preserves saved choices. No plugin version, source/default wrapper or device operation changes here.

## Color research

Two new independent arithmetic hypotheses were tested against six complete known reference recordings, after freshly reproducing every H2 baseline word and score. Float amplitude conversion leaves the large Color-25% error essentially unchanged. Float coefficient targets improve those errors by less than 0.2% while worsening some Color-100% results. Both fail their fixed screen and are rejected. Neither is included in this DSP. [Full results and patches](../color-arithmetic-screens/README.md) retain all channels/windows and failures; no reserved data or new reference capture was used.

## Reproduce the checks

With Python 3 and Clang supporting C++17/elementwise FMA:

```sh
python3 experiments/control-replay-optimization/run_checks.py
python3 experiments/control-replay-optimization/run_checks.py --sanitizers --cases 4000
```

The runner verifies helper bodies and the independent scalar oracle against `model.cpp`, then checks literal replay and stereo transitions. It does not load a commercial plugin.

Full synthetic processor comparisons additionally need the MPC plugin SDK:

```sh
python3 experiments/control-replay-optimization/run_processor_checks.py \
  --sdk /path/to/mpc-plugin-builder-sdk --sanitizers
```

The runner reverses the included patch inside its build directory to reconstruct original H3 and verifies its source hash. All retained raw recordings, callback captures and binaries stay local with hashes in RESULTS.json. No MPC installation/restart occurred.
