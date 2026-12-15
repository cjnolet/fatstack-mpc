# Color scheduling and dynamic biquad realization

Retain the global 32-sample coefficient phase and DFI implementation for now.
Neither a phase reset at each host call nor another tested biquad form resolves
the dynamic Color residual. No production DSP was changed by this study.

The test uses the existing automation suite's three input files at96 kHz,
Fatness0/Gain0, and a Color .86->.04 step. Aligned and odd event frames are
107264 (mod32=0, mod64=0) and107239 (mod32=7, mod64=39). The host uses128-frame
blocks and splits exactly at each event. A constant Color0 reference has the
same event boundary in each case. These two baseline recordings are bitwise
equal for all three probes. All first64-frame input chunks exceed the measured
activation threshold. Maximum target amplitude is below .437 FS, so compressor
and limiter nonlinearities do not confound the isolated Color comparison.

Predictions take the separately rounded Color0 output as their input, retain
the existing coefficient formula and measured bandwidth1.893, and use the
public fastapprox center plus exact float FMA/snap frequency/gain smoothing.
The only scheduling change is global frame phase versus phase relative to
each host process call. No coefficients, gains, delays, or other parameters
were fitted. No holdout input was used.

## Scheduling result

The first20ms after the odd event is most discriminating:

| Probe | Global max / RMS | Per-host-call max / RMS |
| --- | --- | --- |
| Quiet noise | 7.24e-9 /1.31e-9 | 2.59e-7 /9.99e-9 |
| Noise | 2.50e-5 /4.57e-6 | 9.06e-4 /3.50e-5 |
| Stereo tones | 1.118e-4 /3.129e-5 | 1.122e-4 /3.150e-5 |

In the full250ms window, larger later modeling residuals mask the schedule
difference. Both scheduling modes have identical maximum error there: .0013582
FS on odd noise and .0086811 FS on odd stereo tones. Their noise RMS values
are .00026691 and .00026709, respectively. At the aligned event the scheduling
predictions are identical. The per-host-call reset is actively worse at the
odd-event onset and does not explain the large combined-control residual.

## Time-varying realization result

The same reference recordings were used to compare DFI, transposed DFII, and
canonical DFII. Double variants use existing double coefficients and states;
float variants round each current coefficient to float and use explicit float
arithmetic/state. Fast math and implicit contraction are disabled, while the
parameter smoother explicitly uses FMA. The table shows the odd event's
first250ms with global phase:

| Realization | Noise max / RMS | Tones max / RMS |
| --- | --- | --- |
| DFI double | .00135817 /.000266909 | .00868113 /.00137766 |
| TDFII double | .00135814 /.000270575 | .00867763 /.00140733 |
| DFII double | .00176665 /.000286408 | .00867578 /.00149107 |
| DFI float | .00135359 /.000269729 | .00863063 /.00137399 |
| TDFII float | .00132901 /.000264475 | .00861037 /.00140237 |
| DFII float | .00176668 /.000287328 | .00869375 /.00149110 |

Canonical DFII and double TDFII consistently worsen RMS across aligned/odd
noise and tone cases. Float forms have mixed small changes rather than a
consistent solution. This supports keeping the current realization while
investigating target coefficient arithmetic and interpolation. It does not
establish that the retained form is the original implementation or achieves
sample accuracy. The Color0 input is independently rounded, and these reused
automation files are regression data, not a globally unseen benchmark.

## Reproduction

From the repository root:

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_color_schedule.py --render --analyze
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python tools/research_sample_color_schedule.py --analyze --realizations
```

Reference rendering requires a fresh `reference-96000` destination and never
overwrites recordings. Analysis verifies the frozen plan and records source,
input, public math header, and plan hashes. `results.json` contains scheduling
metrics; `results-realizations.json` contains all six forms with both schedules,
all three probes, and full/pre-event/20ms/250ms/late windows. There is no gain
normalization, time alignment, or exclusion of boundaries from the full metrics.

`plan-candidate.json` maps the same cases to FATSTACK's parameter names for a
compiled follow-up. Use input directory
`measurements/sample-accuracy-2026-12-14/automation/suite/input-96000`, sample
rate96000, and block size128. The public helper is compiled temporarily from
the source embedded in the persistent research script.
