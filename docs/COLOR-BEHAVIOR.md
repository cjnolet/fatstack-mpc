# What Color does

Color produces a broad peaking-EQ response at low levels. Turning it up moves
the boost toward higher frequencies and increases its strength. Existing
isolated measurements also show a Color-dependent clipping-softness control.

Fresh measurements against Sausage Fattener 1.4.1.0 used Fatness zero, the public
quarter-Gain setting (approximately −12.0413 dB), six Color positions, two input
levels, two startup histories and 44.1/48/96 kHz. All actual FATSTACK recordings
first matched the locked native model sample for sample. Complete recordings,
including startup and tails, remain the primary accuracy test.

At 48 kHz, immediate startup and the declared full input level, sampled reference
peaks in the final measured period were:

| Color | Sampled peak frequency | Boost relative to Color zero |
| ---: | ---: | ---: |
| 12.5% | 47.5 Hz | 1.00 dB |
| 25% | 120 Hz | 2.00 dB |
| 50% | 750 Hz | 4.00 dB |
| 75% | 2.70 kHz | 6.00 dB |
| 100% | 6.72 kHz | 8.00 dB |

These are measured grid points, not exact center-frequency constants. The
half-boost width brackets are approximately 1.70–2.04 octaves. Color-zero is
flat by definition in this relative measurement; the entire plugin still has
other filtering and gain stages.

The matched full/half-level responses agree within the declared limits at every
tested bin. The EQ also changes phase, so matching magnitude alone is insufficient.
Some 96 kHz absolute responses vary between late periods at 20–30 Hz: 400 of
27,648 stationarity-bin checks fail. These failures are retained. This is evidence
for an EQ-like component under the tested conditions, not proof of ideal LTI
behavior for arbitrary signals or access to the original implementation.

## Interaction with distortion

Measured topology places Color before the compression path, so a frequency boost
changes how strongly that region drives compression. Separate guarded linked-
channel limiter tests support a knee that hardens as Color increases, reaching
hard clipping at 100% in that reconstruction. Those tests have explicit shared-
gain and quiet-channel assumptions.

The fresh high-drive 1 kHz tests show approximately 5.07% THD at Color zero and
5.47% at Color 100% in the selected 48 kHz steady windows. This interaction
alone cannot distinguish EQ-driven level changes from direct clipping control;
the separate limiter-isolation evidence supports the latter.

## What remains to match

The broad EQ family already matches fairly closely at high Color. A post-hoc
comparison of the frozen tables localizes a larger remaining discrepancy at low
Color: immediate-start Color 25% at 96 kHz reaches about 0.258 dB magnitude error
and 1.516 degrees phase error in the measured Color/C0 response. Its maximum
magnitude error falls to about 0.0102 dB in the silent-first history. This points
the next investigation toward the low-Color numerical/state mechanism; it does
not identify its cause or justify a per-setting correction table.

Across all 84 fresh complete recordings, 49 pass a 1e−6 FS peak-error limit and
none is sample-identical. That count describes this particular probe set and is
not a sonic-similarity percentage. No replacement DSP is accepted: raw/Desktop
remains 0.2.9 and MPC remains 0.2.21.

See the [complete experiment and charts](../measurements/refinement-v14-2026-12-16/README.md),
[prior EQ/limiter evidence](../measurements/refinement-v14-2026-12-16/color-evidence-review/REPORT.md),
and [explicitly post-hoc error localization](../measurements/refinement-v14-2026-12-16/color-response-summary/REPORT.md).

## Follow-up arithmetic and latency checks

Iteration 15 retains the low-Color discrepancy. Switching the current Color
fallback to Float DFI/FMA while preserving exact unity fails eight of nine broad
gates across 930 complete recordings. In the declared 96 kHz immediate-start
targets, Color 25% improves slightly but Color 12.5% worsens. Overall RMS also
worsens, so the change is rejected. A separately validated exact
fixed-coefficient Float transposed-filter family also fails its necessary impulse
constraints. Neither result identifies the reference's private realization or
proves that its internal input is a literal unforced Float sequence.

Fresh latency tests at three rates, three block sizes, three Color positions and
two startup histories find zero signal-significant onset offset in all 54
conditions for both VST3s. Impulse peak timing and frequency-dependent EQ phase
are measured separately, with no fitted delay or sample shift in primary scores.
Primary comparisons remain unaligned; zero measured onset offset does not
establish equal frequency-dependent phase. See
[latency measurements](LATENCY-MEASUREMENTS.md) and the
[complete follow-up](../measurements/refinement-v15-2026-12-16/README.md).

## Held response versus transition motion

Iteration 16 compares pulses two seconds apart in one continuously guarded
96 kHz/Color 25% history. The isolated early/late relation is exactly equal;
reference LEFT pulse and matched-zero windows also match raw words. Tiny closure
carryover remains (maximum about 5.93e-21 FS). This supports a stable tested local
response, without proving a universally linear filter or static private state.

Two coefficient-state ideas receive no promotion. The raw-six model is unstable
on its declared trajectories. A normalized Float-current ramp is stable and
improves some old scalar comparisons, but fails all nine full audio gates. Its
worst low-Color magnitude error grows from 0.258 to 0.541 dB; the original error
was positive, so a source DC-ratio change did not establish the right correction
direction. No opposite-tilt retune follows. Full errors and failed exact tests
remain retained.

The next measurement targets the first-output trajectory immediately after a
Color change, including host buffer sizes 64/127/128. Identifying transition
motion takes priority over another endpoint guess. See the
[complete iteration and limits](../measurements/refinement-v16-2026-12-16/README.md).

## Direct transition measurements

Iteration 17 measures the first output from tiny pulses at 147 ages around a
96 kHz Color 25-to-100% change, with two gains, repeats and host blocks
64/127/128. Accepted native, actual FATSTACK and reference all pass the original
instrument controls; actual FATSTACK matches native exactly. The public
first-output proxy agrees across all tested buffers/gains/repeats within each
role. This is bounded sample-age invariance, not proof of global independence;
tiny matched-zero backgrounds still vary across host segmentations.

The reference advances in fixed raw Float word steps within the measured
32-sample spans, where FATSTACK sometimes alternates adjacent steps. Both evolve
for thousands of samples. Every sampled first-output proxy still differs between
FATSTACK and reference. This narrows the arithmetic discrepancy but does not
identify a full replacement coefficient/audio graph or rescue the previously
rejected Float-current ramp. No sonic improvement is accepted. An off-grid
Color-event phase with matched callback cuts is the next discriminator.

All measured significant pulse onsets remain zero, independently of the control
transition. Full original stereo scores use no fitted lag or delay. See the
[complete measurements, operational records and limits](../measurements/refinement-v17-2026-12-16/README.md).

The [all-setting spectrum gallery](../measurements/refinement-v17-2026-12-16/spectrum-charts/README.md)
shows the retained 20 Hz–20 kHz measurements at all six Color positions, three
sample rates, two histories and two quiet probe levels, including explicit
magnitude-error panels and separate phase errors. All 96 measured tones per
curve, both periods and the original stationarity failures remain visible or
exported. This is a visualization of the earlier accepted-core recordings, not
a new algorithm or validation pass.

## Combined rounding trial and waveform evidence

Iteration 18 combines the normalized coefficient ramp with the Float non-unity Color audio kernel while preserving exact unity handling and original stage guards. All nine predeclared broad gates fail across 930 complete recordings. Mean RMS error rises from 0.000299384 to 0.000552234 FS, with 349 per-record guard failures; all four mandatory low-Color targets worsen. The worst measured magnitude/phase errors grow to 0.540136 dB and 3.17854 degrees. This model is rejected and the accepted DSP remains unchanged.

The accepted-core waveform gallery shows a 96 kHz F50/C25/G0 case with peak/RMS error 0.059874/0.00793755 FS and a delayed 44.1 kHz rapid multi-control case with 0.967934/0.0181293 FS. These are synthetic stress examples selected after inspecting the full ranking, not listening-test evidence. Full stereo records and exact-sample zooms retain original levels and sample positions. Their residuals motivate separate static Color and automation investigations; neither is resolved. See the [complete trial](../measurements/refinement-v18-2026-12-16/README.md) and [waveform gallery](../measurements/refinement-v18-2026-12-16/waveform-charts/README.md).

## Held-control differences across sample rates

Iteration 19 confirms that the fixed F50/C25/G0 mismatch is largest at 96 kHz and also exists at 44.1/48 kHz. Immediate-history complete peak/RMS errors are 0.00313047/0.0000770377 FS at 44.1 kHz, 0.000838280/0.0000752262 at 48 kHz and 0.0598740/0.00793755 at 96 kHz. The 44.1 kHz post-100-ms window still has 0.000451088/0.0000532858 FS error. These are held controls with changing benchmark material, rather than a separate stationary-tone proof.

Matched signed/full/half pulses show a reference startup-history contrast that the accepted model does not reproduce. The reference quarter-Gain positive-full first word is 0x36002884 cold versus 0x36002894 silent-first, while FATSTACK is 0x36002898 in both histories. LEFT pulse-response and RIGHT background contrasts are reported separately. These public observations do not uniquely prove a coefficient bank, internal precision or topology. The independent audit checks every original tail and raw failure. No Color model is promoted; see [iteration 19](../measurements/refinement-v19-2026-12-16/README.md).
