# Raw-six scalar result: rejected

The one fixed six-raw-current graph fails partial eligibility and every exact mechanism flag. It will not be built or rendered. Positive controls passed, public Darwin RNE was verified, all 11 histories completed, and all model/source pins remained unchanged.

## Partial eligibility

| Guard | Result |
| --- | --- |
| all4_direct_b0_errors_nonincrease_vs_current209 | FAIL |
| direct_C1_strict_improvement_OR_new_C25_structural_history_capability | PASS |
| no_new_b0_loopwalk | FAIL |
| all_trajectory_and_fixed_skipped_states_finite_and_Jury_stable | FAIL |

The OR branch passes only because all three fixed C25 cold/silent emitted-vector pairs differ while the current209 baseline pairs are bit-identical. This is structural history capability, not measured reference agreement or sonic improvement. No C1 anchor strictly improves.

## Direct C1 anchors at fixed frame480000

| History | Observed b0 word | Baseline word | Candidate word | Baseline error | Candidate error |
| --- | ---: | ---: | ---: | ---: | ---: |
| C1_immediate_no_loop | 1067434512 | 1067434524 | 1067434575 | 12 | 63 |
| C1_delayed_no_loop | 1067434509 | 1067434524 | 1067434524 | 15 | 15 |
| C1_immediate_one_loop | 1067434512 | 1067434524 | 1067434361 | 12 | 151 |
| C1_immediate_four_loops | 1067434512 | 1067434524 | 1067433720 | 12 | 792 |

Observed and baseline b0 loop walks are zero. Candidate one/four-loop walks are 214/855 ordered Float words. All four-b0 exact, conditional cold-five-word exact and observed zero-loop-walk flags fail; none is relabeled as passing.

## C25 held source diagnostics

| Rate | Cold N0/D0 in2^-24 units | Cold ratio | Silent-eight N0/D0 units | Silent ratio |
| --- | ---: | ---: | ---: | ---: |
| 44100 | 4535/4407 | 1.02904470161 | 4619/4617 | 1.00043318172 |
| 48000 | 3598/3599 | 0.99972214504 | 3901/3901 | 1 |
| 96000 | -395/-362 | 1.09116022099 | 980/980 | 1 |

These are coefficient diagnostics, not measured DC or sonic scores. The 96 kHz cold held denominator DC margin is negative: −362*2^-24. Its positive N0/D0 ratio does not make that denominator stable.

## Trajectory safety

| History with failed Jury checks | Unsafe evaluated frames | First failed frame |
| --- | ---: | ---: |
| C1_immediate_one_loop | 4529 | 436271 |
| C1_immediate_four_loops | 6433 | 292271 |
| C25_96000_cold | 7203 | 276 |
| C25_96000_silent8 | 7187 | 278 |

There are 25,352 failed **evaluated-frame** Jury checks among 213,200 evaluated candidate frames, plus 5,160,111 frames skipped only under fixed-state proofs. The unsafe-frame count is not a count of every repeated skipped frame. All states remained finite; all baseline evaluated/fixed states were stable. A failed instantaneous Jury condition is the declared coefficient-safety failure, not a measured output-growth claim. Every unsafe evaluated-frame state is retained, producing a94.7MB SCALAR-RESULTS.json.

## Containment

The prepared C++ source has been reviewed for matching arithmetic/order and remains unbuilt. No new scalar variant, normalization, threshold, target, history, fit or gate rescue was attempted. No actual reference/candidate audio, plugin/device installation, production/UI/wrapper/Git change followed. Existing exact failures remain failed.
