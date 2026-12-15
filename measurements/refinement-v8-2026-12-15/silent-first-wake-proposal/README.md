# Silent first wake: prior audit and existing-data reuse

Silent first wake is partly covered by existing evidence. The v6 `color-history` study recorded fixed Color .04 at 96 kHz after genuine never-active silence. The pulse input first becomes nonzero at 1.75 or 2.75 seconds; no-pulse controls first become nonzero at 2.091333 or 3.091333 seconds. Both channels are exact zero before those onsets. Actual manifests confirm zero warmup, Color .04 from creation, and only matched Fatness0 no-ops for the selected static cases. No previous audio or changed Color request occurs in those cases.

The prior v6 report already concluded that never-active static/up/down endpoints match at each wait, whereas prior-active histories can retain different responses. It did not select a coefficient law. The v7 `first-color-wake` study is distinct: its right guard begins at frame0 and its recordings last only 4,113 frames.

`INPUT-PREFIX-AUDIT.json` scans 860 v4–v7 WAVs in input-named directories or schedules, including generated input copies. It finds 29 all-zero controls and no nonzero file with at least eight seconds of initial digital silence. This directory-based scan is explicitly bounded; it is not a claim to enumerate every nonstandard fixture path. Relevant Color drivers, declarations, and reports were also searched. The only input-named files with at least .25 seconds before first audio belong to the v6 Color-history study and the .75-second delayed C1 closed-loop study. The latter is high Color rather than the requested low-Color condition.

## Existing reference contrast

The original reference data quantitatively support a different first-wake/history response at fixed .04, while leaving intended static targets unresolved:

- At the long timeline, the C0 paired clean32,768-sample impulse responses for never-active versus prior-active gap are exactly equal.
- The corresponding fixed .04 responses differ by maximum 5.993962986e-6 FS and RMS 5.572824201e-7 FS. Their first left impulse increments differ by 1.788139343e-7 FS.
- The left first-feedthrough ratio .04/C0 is 1.0000680256 after never-active silence and 1.0000688777 after a prior-active gap, at both wait lengths. C0 is an independently rounded proxy, so these ratios are not exact b0 words.

These are diagnostic paired pulse-minus-no-pulse contrasts at the declared sample positions. They do not replace any complete raw model/reference score or prove an exact internal signal node.

## Unchanged native mechanisms

No previous H0/H1/OLD-RAMP native scoring of these exact never-active inputs was found in the searched scripts/reports. The original driver performed reference-history comparisons. This reuse froze the existing input/reference hashes, plans, manifests, source/library/SDK evidence, fixed scoring windows and descriptive fit method before 72 native outputs. It created no new actual recording or model source.

The selection contains 24 existing reference recordings: two waits, C0/fixed .04, never-active/prior-active-gap/continuous families, and pulse/no-pulse controls. H0 is frozen core207; H1 is the rejected float-target/double-state/absolute-interpolation model; OLD-RAMP is the rejected float-target/float-state/accumulation model. All remain unchanged.

| Fixed .04 family | H0 mean full raw RMS | H1 mean full raw RMS | OLD-RAMP mean full raw RMS |
| --- | ---: | ---: | ---: |
| Never active before probe | 1.53776e-6 | 1.86821e-6 | 2.05217e-6 |
| Prior-active gap | 8.29854e-6 | 7.94303e-6 | 7.01095e-6 |
| Continuous | 9.64322e-6 | 8.89283e-6 | 9.31718e-6 |

The never-active full-record worst maxima are 1.25091e-5, 1.66341e-5, and 1.81645e-5 FS respectively. H0 is closest on this narrow complete-record first-wake selection; none is exact. Narrow rankings do not override earlier broad rejections. All primary scores include complete raw silence, input history, startup, probe/tail, and noise, without fitted gain, alignment, shift, or removal.

## Cancellation sums remain unidentified here

The attempted clean paired-impulse transfer is a failed coefficient instrument for the reference under the declared generic LTI model. Its 28-frequency fit has complex RMS about .0763 and hits the 5 Hz/Q10 bounds. OLD-RAMP's corresponding fit is also poor (about .0558), while H0/H1 are approximately 1e-7. State arithmetic, gates, host splits, the independently rounded C0 proxy, and their interactions remain possible causes. These fits cannot provide a defensible new literal cancellation-sum estimate or intended coefficient target. Every failed fit, bound and raw residual remains in `RESULTS.json`.

This strengthens the case for a genuinely distinct dense silent-first extension, focused on fixed .11 at 48/96 kHz with C0 controls. `PROPOSAL.md` describes 16 possible actual recordings and is not an execution declaration. No fresh input, actual output, reserved C=.067 output, coefficient law, LUT, endpoint policy, production source, Git, or device state was created or changed.
