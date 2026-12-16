# Unchanged current-corrector replay: pass

The unchanged V12 `double_target_minus_float_current` program reproduced every original result object for all11 histories, including41 coefficient/control inspections and65 fixed-state skip intervals, bit-for-bit. Original public-math positive-control objects also matched exactly. Public Darwin rounding mode was FE_TONEAREST before and after execution.

The observer found zero nonfinite states and zero failed Jury margins across 213,164 evaluated frames and 5,160,147 frames covered by explicit fixed-state proofs. No new coefficient program, H0 replay, fit, target or arithmetic variant was introduced.

| Exact Jury margin | Global minimum | Decimal |
| --- | ---: | ---: |
| 1+a1+a2 | 47/8388608 | 5.60283660889e-6 |
| 1−a1+a2 | 1 | 1 |
| 1−abs(a2) | 119/32768 | .00363159179688 |

The smallest first/third margins occur in the immediate four-loop C1 history. Safety covers the eleven original histories, not every possible input/parameter path. Original exact C1 mismatches remain failed; the replay does not establish the reference's hidden architecture or sonic accuracy.

This satisfies the safety/equivalence prerequisite for considering the already prepared one current209 coefficient-state candidate. Its C++ source order has separately been reviewed. A native build still requires Root's source/build approval, followed by complete930-record audio regression and strict measured low-Color improvement gates. A surviving known-data audio trial still needs genuinely fresh actual-plugin and latency validation.

No compiler, DSP/audio renderer, actual plugin, Git, production source, UI/wrapper, device or deployment operation ran in this replay. All sources, operands, positive controls, complete result objects, proofs and Root authorization are retained with hashes.
