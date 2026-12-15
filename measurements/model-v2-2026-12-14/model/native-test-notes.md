# Native DSP regression checks

`tools/test_model_v2.py` compiles a frozen snapshot of the actual C++ DSP with AddressSanitizer and UndefinedBehaviorSanitizer, then tests the compiled processor. The source SHA-256 is recorded in `native-sanitizer.json` so the evidence can be tied to a specific candidate.

The final run passes 3,726,800 stress sample checks and 304,920 in-place/out-of-place comparison checks. It covers extreme/random controls, all four NaN parameters individually and together across reset, invalid and nonfinite sample rates, float-maximum and nonfinite audio inputs, 11 rate cases, six block sizes, mono/stereo processing, resets, and short/variable block sequences. Output is finite and bounded by the limiter with the permitted +6 dB output setting.

The table tests cover 200,001 values per lookup and adjacent floating-point values around exponent boundaries. Maximum errors are 3.58e-9 relative for the dB table, 1.27e-8 relative for compression, and 3.63e-8 absolute for the limiter.

## SDK host simulator in-place INFO

The SDK host simulator's in-place comparison reuses a Renderer instance with persistent `sinePhase` and `noiseRng` members (`tools/host-sim/host_sim.cpp`, around lines913–947). Its `run()` method does not reset those input-generator states between the out-of-place and in-place passes. Consequently, it compares different short waveforms even though the plugin is re-prepared. The reference-shaped startup/filter response can produce a level difference, reported as INFO rather than failure.

The permanent regression here compares two fresh actual DSP instances with identical initial parameters, sample rates, block sequences, input samples, parameter updates, and resets. One receives separate input/output buffers; the other receives aliased buffers. Across 304,920 compared samples, the maximum absolute difference is **exactly zero**, ruling out a buffer-aliasing defect in that tested candidate.

These checks validate stability and memory/numerical behavior. They do not establish sonic equivalence to the reference plugin or predict MPC hardware CPU usage.
