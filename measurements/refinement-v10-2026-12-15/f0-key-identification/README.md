# Prepared F0/C0 linked-envelope identification

This study is prepared for root review. No DSP/native output or actual-plugin output has been generated. Do not create ROOT-GO.json or run output stages without root's approval of the frozen study.

Twelve conditions per role combine 44.1/48/96 kHz, Gain0/+36 dB, and strong/low-key companions. Each file has an eight-second rounded positive-zero prefix, two live seconds, and a quarter-second positive-zero tail. Controls are fixed before preparation; there are no parameter events, host warmup cycles or latency compensation. The complete raw stereo recording is always the primary comparison.

Strong and low inputs have identical left-channel bytes. Low right is exact strong right divided by32. The strong right key rises at live .4s and returns at .6s. Right carrier is period4 `++--`; left carrier is period8 `++-+--+-`. The frozen protocol specifies both Gain-specific power-of-two amplitudes.

The existing raw209/H2 source, native predictor and actual ARM64 plugin are unchanged. The existing public generic host and installed reference are pinned by hashes. source-snapshot preserves the owned DSP/bridge/helpers/SDK/license text. No new build or proprietary binary inspection is part of preparation; reference bundle access is limited to hashes and future normal public-plugin interaction.

PROTOCOL.json locks fixed phase windows, headroom/activity/denominator/scaling guards and future query points before outputs. A native guard failure stops before actual audio and retains its outputs/failure. Actual H2 must reproduce all native float32 words before reference. A reference guard failure retains every raw score and marks conditional inference invalid. Do not adjust the waveform or guard after output inspection.

The low-companion uncompressed inference is conditional on the accepted feed-forward peak topology and the declared public headroom/scaling checks. Strong right may compress and clip. It is never inverted. No constant high-pass output magnitude is assumed. Quiet-left strong/low gain intervals propagate strict final-float rounding cells and keep all fixed queries, including failed/near-unity ones. Existing evidence shows intermediate rounding can defeat an exact shared-scalar/final-round-only inverse; no interval is widened. Exact power/reciprocal inversion and attack/release fitting require a separately frozen existing-data analysis.

The native and actual stages use a fresh instance per input with matching controls/history. Prefix alignment is a multiple of256 frames, hence an even number of128-frame calls. The host's existing fresh-file instance behavior is unchanged. Metadata checks require its pinned identity/version, parameter IDs, normalized readback words, rates, frames, zero warmup/events and zero latency.

Use the existing SDK Python environment, not system python3:

```text
/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python
```

Preparation commands are `prepare.py`, `driver.py preflight` and `freeze.py`. They only prepare/read input WAVs, owned source snapshots, plans, protocol and hash bindings.

After review, root may add ROOT-GO.json with `frozen_before_sha256` equal to FROZEN-BEFORE.json's SHA-256 and `stages` containing the explicitly authorized stages. The locked order is:

1. `driver.py native` writes twelve native predictions and NATIVE-PREDICTIONS-FROZEN.json, before any actual output.
2. `driver.py render --role h2-arm64` writes twelve actual H2 outputs and requires bitwise native parity.
3. `driver.py render --role reference` writes twelve reference outputs.
4. `analyze.py` reports complete raw stereo, full left witness, all fixed phases, all guards and conditional scalar-gain queries.

A ROOT-GO.json that authorizes all stages would contain stage names `native`, `h2-arm64`, `reference`, `analyze`. The file is intentionally absent from the prepared study. Partial outputs/failures are never overwritten or rerendered.

This is identification, not independent candidate-promotion validation. No source fit, product promotion, Intel requirement, Git change, MPC operation or network work is included.

