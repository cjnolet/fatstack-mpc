# Zero-gain Color target: bounded hypothesis rejected

Removing only the explicit `gainDb==0` identity-coefficient return from the
previously rejected float Color-ramp model **worsens the existing-data results**.
The one-line candidate remains private research. No fitting, new reference
audio, source promotion, original-repository, Git or device operation occurred.
Frozen c6f raw206, wrapper212 and the signed 0.2.6 artifact remain unchanged.

All earlier v6 `MeasuredColourRamp` sources retained this shortcut, so this exact
one-line hypothesis had not already been tested. The new source changes only
that return. BW1.893, public math, float DFI/FMA state, control smoothing,
first-wake behavior and the existing phase1 coefficient ramp remain unchanged.
The separate down-b0 study's increment changes at 33/65/97 are compatible with
the retained phase1 schedule; this study does not generalize that observation.

## Preflight and interpretation limit

Before audio validation, all three private sources and all 616 planned existing
recordings were frozen. The coefficient-only preflight confirms nontrivial C0
vectors: `b0=1`, `b1=a1`, `b2=a2`, with denominator poles below unity at all three
rates. These represent mathematical unit transfer, while their float DFI state
and rounding can still affect audio. They differ from the literal identity
vector `{1,0,0,0,0}`.

| Rate | C0 a1 | C0 a2 | Target maximum pole radius |
|---|---:|---:|---:|
| 44,100 | -1.99197387695 | .992006123066 | .995995042 |
| 48,000 | -1.99262595177 | .992653250694 | .996319854 |
| 96,000 | -1.99631309509 | .996319890022 | .998158249 |

The three literal first-32-add paths also pass strict pole/Jury checks; their
worst pole radius is .998158429. This is a fixed-C0 preflight, not a new target
grid or proof of stability over every possible control history. All subsequently
rendered outputs remain finite, with the preexisting numerical guard unchanged.

Crucially, the shortcut fires only when the **smoothed gain is exactly zero**.
After a high→zero request, that state can remain positive even when public-db
math rounds its amplitude to unity. A nontransparent down-history denominator
therefore does not by itself refute the shortcut. This bounded result likewise
does not prove that the shortcut is the reference's implementation.

## Complete existing-data results

The latest scope was restricted to the existing 616 complete selection
recordings: 549 audio cases plus 67 separate silence controls. There was no
isolated-data expansion or independent validation. Both the HP-pair baseline
and rejected old ramp reproduce all 616 of their prior audio hashes exactly.

| Private model | Audio mean complete RMS | Post-500ms mean RMS | Complete maximum | Raw 1e-6 passes |
|---|---:|---:|---:|---:|
| HP pair 431d | .000111921545 | .0000966753986 | .255929470 | 73 |
| Old ramp, identity shortcut | .000205581848 | .000206072338 | .266140878 | 73 |
| One-line RBJ-zero target | .000215224865 | .000215746723 | .266140878 | 1 |

Mean complete RMS worsens **4.69% versus the already rejected old ramp**.
The change affects 135/616 recordings; every changed recording regresses in at
least one complete raw metric. All affected changes are retained in
`only_change_containment` and the regression tables. All 67 silence controls
pass the 1e-6 criterion for each model.

Against the old ramp, RMS regresses in all 135 changed audio cases and improves
in none. Maximum error regresses in 132 and improves in three. The changed
recordings split 69/33/33 across 44.1/48/96 kHz. Against the HP-pair baseline,
453 audio cases regress in either raw metric.

| Rate | HP-pair mean RMS | Old-ramp mean RMS | One-line mean RMS | One-line maximum |
|---|---:|---:|---:|---:|
| 44,100 | .0000662659163 | .000171004922 | .000178919924 | .100585103 |
| 48,000 | .0000719874923 | .000161866368 | .000168686859 | .0686658621 |
| 96,000 | .000274774597 | .000342389050 | .000359506943 | .266140878 |

The original strict cohort/rate rule is retained: lower mean complete and
post-500ms RMS in each cohort/rate, with no cohort/rate complete-maximum
regression above 1e-6. The one-line source fails this rule both against the
HP-pair baseline and against the original v0.2.5 frozen metrics. All strict
per-case regressions are preserved without a small-error exemption. The result
provides no basis for replacing c6f or expanding this hypothesis on fresh audio.

## Frozen sources and evidence

- HP pair: `431d5f4838e39edb8b8137c0a046578de25eb4c29bc081546eb34538cc753dca`
- Old ramp: `3d5e852e5994944d3307d44ba8de03ee5f21d170c8abce1b2c75ed9d810f9fcc`
- One-line candidate: `5244af4a36dddf53775a118cca5a7bb174beb41a8b8bd08f6c79acf99512a92a`

`DECLARATION.json` freezes sources, old data and protected artifacts before
validation; `only-change.patch` shows the complete delta. `C0-PREFLIGHT.json`
retains coefficients, float bits and stability checks. `RESULTS.json` retains
all raw/settled rows, strict gates and regressions; `strict-regressions.csv`
quantifies each increase. `FINAL-AUDIT.json` rechecks all frozen dependencies.
Reproduction: `tools/trial_color_zero_target_v6.py prepare|evaluate`.
Generated preflight helper files and its dylib remain local artifacts.
