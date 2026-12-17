# Bounded prior coverage: retained identity initialization

No current-target or previous-target Float coefficient-current graph retaining its identity initialization through the first declared activation was identified in the named sources below. Resetting a vector to identity is not the same as retaining that vector instead of the first full-target snap.

| Named source | Exact initialization behavior |
| --- | --- |
| `tools/research_sample_linear_v3.py:63,73–75` | Float current starts at identity, then `i==0` unconditionally replaces full target/current with the just-calculated target. Activation0/1 do not remove that first snap. Activation2 adds another C0→nonzero snap. |
| V3 retained `ColorCoefficientCandidate.h:17–21,65–69` | Identity reset; full current/target snap on firstFrame OR firstAudioActivation OR Color activation. |
| V3 original-helper reconstruction at `research_sample_linear_v3.py:466–471` | The old no-activation-argument helper still has `if(i==0)` assigning state=target, not identity retention. This is source provenance, not a new reconstruction run. |
| V4 `color/source-snapshot.py:58,69–71` | Identity initialization; unconditional first-frame full-current target assignment, plus optional later Color activation. |
| V6 `color-ramp-whole-path/paired_hp_colour_ramp.cpp:142–165,386–389` | Identity current; at first own Color-stage wake, full current=calculate(current smoothed controls), delta=0. |
| V6 `color-target-delta-whole-path/paired_hp_colour_target_delta.cpp:142–166,387–390` | Identity current/previousTarget; first own wake replaces both with the full target and zeroes delta. |
| V12 `color-state-law/finite_controls.py:156–176` | Identity current/previous/intended; first activation overwrites T/P/current from the current smoothed target and clears delta, for both current- and previous-target graphs. |
| V16 current-corrector `SOURCE-DIFF.patch:36–43` | Measured-rate current origin changes, but full five-coordinate first-raw-activation snap and zero delta remain. |
| V18 `composition-prior-review/REVIEW.md:12–15,30` | Records the inherited V16 first-raw-activation snap in the rejected complete composition. |

The related V16 raw-six graph also snaps all six raw coordinates on activation (`color-raw-six/scalar.py:140–160`). It uses different retained coordinates and per-sample normalization, so it is not silently substituted for the requested normalized-five family.

A first target may numerically equal identity under an explicit zero-gain shortcut. That coincidence does not establish that a nonzero-Color graph omits its specified first snap. No new arithmetic was run to compare these cases.

These are bounded source-coverage findings, not a universal absence proof or an argument for a new implementation. Every previous rejection—including V16 and V18—remains a rejection of its exact recorded graph. No DC-ratio argument rescues them. No unbuilt initialization family is declared successful or rejected. Any next candidate requires new public evidence and its own prospective source review.

The executed six-record no-Color-control-snap screen and its files are untouched by this review. Source/metadata text only was read; no model/scalar calculation, compiler, PCM, render, reference, Git or device action occurred.
