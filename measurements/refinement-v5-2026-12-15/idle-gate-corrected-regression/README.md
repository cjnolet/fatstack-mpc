# Corrected frozen v0.2.5 derivative regression

The candidate source was locked at SHA256
`6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee` before
fresh reference rendering. It derives from the selected keep-state gate prototype
with the independently identified strict public -100 dB threshold, an exact
nominal Output=0 anchor, removed unused reset branch, and version metadata205.
This check makes no source changes and fits no parameters.

The native baseline again matches actual frozen 0.2.4 VST audio bytes on all
616 recordings, including automation. The reusable bridge and original reports
remain unchanged. All 549 audio cases still fail the raw 1e-6 maximum-sample
criterion; all 67 named-silence controls pass.

| Cohort | Audio cases | Mean RMS before | Mean RMS after | Worst sample before | Worst sample after |
|---|---:|---:|---:|---:|---:|
| Matrix | 441 | .000214291276979 | .000214291251921 | .049160420895 | .049160420895 |
| Reused additional | 108 | .000587333917627 | .000586426247488 | .256154477596 | .256154537201 |
| Both reused cohorts | 549 | .000287676714484 | .000287498136295 | .256154477596 | .256154537201 |

Every strict regression is counted. Across 549 audio cases, RMS improves in307
and regresses in242; maximum error improves in173, regresses in95, and ties281.
There are276 cases with a regression in at least one metric. None is omitted or
turned into a pass because its change is small.

Every corrected output is within **one audio float ULP** of the selected original
keep-state prototype, on every sample of all616 recordings. The largest absolute
change against that parent is5.9604645e-8 FS. These small differences accompany the
Output unity/threshold corrections; they do not erase the larger intentional
idle-tail differences between either gate model and baseline0.2.4. The worst
reference-error increase is also5.9604645e-8 FS.

| Rate | Audio cases across cohorts | RMS improved/regressed | Max improved/regressed | Mean RMS before→after |
|---|---:|---:|---:|---:|
| 44100 | 315 | 198/117 | 113/42 | .000246996106→.000246855693 |
| 48000 | 117 | 56/61 | 30/29 | .000165233331→.000164879913 |
| 96000 | 117 | 53/64 | 30/24 | .000519644812→.000519538323 |

`results.json` retains every raw metric and regression, per-rate and per-cohort
summaries, changed-sample counts and ULP distances against both baseline and
parent. `REPORT.md` includes silence and pass counts. `baseline-equivalence.json`
records the byte-level baseline proof; frozen-before/after manifests retain all
source/bridge/input/reference/baseline hashes. Earlier gate reports are preserved.

This reused regression check does not substitute for the separate locked fresh
validation or an actual rebuilt VST3 check. No fitting, production/core/skin edit,
Git action, hardware action, installation, or deployment occurred here.
