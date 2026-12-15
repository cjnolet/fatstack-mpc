# Frozen idle-gate regression

The unchanged native baseline is bitwise equal to the actual frozen 0.2.4 VST3
on all 616 recordings: 441 matrix audio cases, 49 matrix silence controls,
108 reused additional audio cases, and 18 additional silence controls. This
includes the odd-frame automated case. `baseline-equivalence.json` records every
comparison. The reusable native bridge mirrors OfflineRender: it applies an event
at its exact offset, processes `min(block, nextEvent-offset)` samples, then starts
a new host block after the event.

Both frozen gate hypotheses are private native prototypes. They leave every one
of the 490 matrix recordings bitwise unchanged and introduce zero RMS or maximum
error regressions on either reused cohort. The only changed additional cases are
the 18 activity/idle/reentry recordings; all 18 improve RMS.

| Cohort | Audio cases | Baseline mean RMS | Keep-state mean RMS | Baseline / keep worst sample |
|---|---:|---:|---:|---:|
| Matrix | 441 | .000214291277 | .000214291277 | .049160421 / .049160421 |
| Reused additional | 108 | .000587333918 | .000586426381 | .256154478 / .256154478 |
| Reentry subset | 18 | .000060127250 | .000054682032 | .006954819 / .006954819 |

All 549 audio cases still fail the 1e-6 raw maximum-sample tolerance. All 67 silence
controls pass. Full recordings are scored without alignment, trimming, output gain
fitting, or removal of idle samples. Per-rate summaries, passes, unchanged cases,
and every regression are retained in `results.json`, `keep-results.json`, and
`reset-results.json`; `REPORT.md` contains the table.

The keep-state source is selected using complete-recording mean RMS on the
already reused reentry subset. Its mean is 5.4682032e-5 versus reset's 5.4683999e-5.
That advantage is small: keep wins 8 individual cases and reset wins 10. This does
not establish universally correct reset behavior. `SELECTION.json` freezes keep
SHA256 `4836ac1768d8f9986d45696f58b5a53e910cb2687810883bfd506b053ece3c40`
before the separately generated fresh validation. No reference outputs from that
fresh validation were used here.

Prototype sources, production source, header and bridge hashes remain unchanged.
No fitting, product/core/skin edits, Git actions, installations, or device actions
occurred. These native checks must be followed by the separate fresh validation
and actual rebuilt-plugin checks before treating the hypothesis as a release.

Reusable APIs are in `tools/validate_idle_gate_regression_v5.py`:
`compile_models(sources, build_directory)` returns renderers;
`render_audio(renderer, audio, rate, block, normalized_parameters, events=[])`
returns complete stereo float32 output. Parameter names are Output, Fatness,
Color, Gain, all normalized to 0..1. Event dictionaries match OfflineRender.
