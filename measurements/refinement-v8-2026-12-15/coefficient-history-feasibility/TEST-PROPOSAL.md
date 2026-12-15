# One joint generator-and-runtime feasibility test

The user's current goal is to reproduce all measured reference behavior. A candidate may therefore reproduce a measured natural startup/control-history coefficient state. The earlier requirement for every held output to converge to FATSTACK's own cold/static response is superseded. Closed earlier declarations/results remain historical records; their acceptance rules must not be silently rewritten. Per-setting/history coefficient tables, endpoint patches and output corrections remain prohibited.

This is a proposal and operand inventory only. It does not create or select a target formula, source candidate, state recurrence, bandwidth constant, audio prediction, actual recording, or reserved .067 output.

## Existing reference accuracy operands

`REFERENCE-OPERANDS.json` pins 444 Color-history reference recordings and their exact inputs, requested parameters, events, host-block sizes and manifests:

| Group | Reference conditions | Information supplied |
| --- | ---: | --- |
| v6 Color history | 252 | Never-active versus prior-active gap versus continuous input; .04 static/up/down; short/long waits; same/no-op host splits and phase controls |
| v6 closed loops | 40 | C1 immediate/delayed first wake and one/four loops; exact public quarter/eighth Gain bins; zero/signed/full/half probes |
| v7 settled controls | 32 | Cold/fromlow/fromhigh/cycled at C0/.04/.11/1; both levels; matched2/10/20-second holds |
| v7 first Color wake | 70 | C0/.04/.11/.5/1 at48/96 kHz; signed/zero impulse levels and common audio-at0 guard |
| v8 dense LF | 42 | Cold dense and guarded impulses at three rates; extra .23 setting; full/half controls and failed isolation guards |
| v8 silent first wake | 8 | C0/.11 at48/96 kHz after8s before any audio; exact frozen live suffix and C0 timing controls |

The existing broad943-reference corpus is catalogued separately. The union contains1,387 distinct reference paths and996 distinct WAV hashes. These are conditions and repeated amplitude/history controls, not1,387 independent waveforms. The catalogue does not run a candidate or treat a copied identical recording as fresh validation.

Future candidates should predict each complete raw reference recording under its actual history. FATSTACK-versus-own-static differences can still explain behavior but are no longer reference-accuracy rejection gates. A candidate that reproduces a reference history difference must not fail solely for retaining that difference. Keep history/rate/family results separate so252 related v6 conditions cannot mask a failure elsewhere.

## Proposed feasibility question

Can one shared coefficient calculation graph and one shared runtime state-transition graph satisfy the measured canonical silent-first, cold, delayed, and loop constraints simultaneously, starting from one canonical reset state and using only the exact public input/control timelines?

The test should be one frozen floating-point operation/state-transition constraint system, evaluated without rendering audio. Its only design unknowns may be explicitly named global source constants or one globally defined operation/timing choice justified before the test. Intermediate coefficient/control states are variables constrained by that one program. They may not become free per-setting values, per-history initial states, empirical endpoints, correction curves, or production lookup data.

A complete graph must declare all of the following before execution: current-setting frequency/gain maps; scalar precision and stagnation behavior; target operation order and transcendental functions; coefficient precision; target/current/previous-target storage; update epoch and within32-frame application order; first-wake/ordinary-reentry behavior; whether a sleeping module advances each state; and signal-state arithmetic where it affects the interpretation of measured coefficients. Audio/state output cannot be injected as a fitted forcing trace.

Use interval or floating-point satisfiability constraints to test the graph's common feasible set. If a bandwidth is its only unknown scalar, constrain one common interval/root rather than rendering adjacent bandwidth candidates. Do not add a discrete normalization/trig grid after failure. An empty common feasible set rejects that entire declared graph. A surviving set establishes feasibility only; it does not select original words or justify a production change.

## Simultaneous observations

The low-Color constraints must include both histories, rather than renaming a cold endpoint as the target:

| Rate / first audio | .11 fitted D0 /2^-24 | .11 fitted N0 /2^-24 |
| --- | ---: | ---: |
| 48 kHz / immediate | 586.0126 | 618.0052 |
| 48 kHz / after8s silence | 591.9492 | 592.9546 |
| 96 kHz / immediate | 113.9829 | 83.9744 |
| 96 kHz / after8s silence | 148.9548 | 148.9495 |

D0=1+a1+a2 and N0=b0+b1+b2. Use their joint covariance and observed correlated time/channel envelopes from the closed studies. A literal float vector near these magnitudes has integer lattice sums, while an effective float-state transfer fit need not. The near592/593 and149/149 values remain conditional observations, not forced intended targets. The C0 live controls are byte-identical across the intervention on25,344,000 channel samples, while .11 held raw responses differ persistently.

The high-Color constraint is the already independently supported conditional C1/96 kHz vector in `../../refinement-v6-2026-12-15/color-isolation/float-kernel/SUPPORTED-C1.json`, together with the measured immediate/delayed/one-loop/four-loop changes. The vector is an observed held endpoint after its exact prime, not a static target. The loop data show that unchanged b0 does not imply unchanged full coefficients. Any target-distance allowance must be derived from the explicitly declared update graph; the16/17-ULP self-correcting bound does not apply to a previous-target-difference accumulator.

The .04 never-active/prior-active contrast and the .23/rate constraints are additional checks against a mechanism that accidentally matches only .11. Retain the failed guarded-impulse isolation and poor paired-impulse generic fits: they cannot supply hard literal coefficient constraints. Exact full/half audio scaling does not prove LTI or uniquely locate the persistent state.

## Prior failures and execution stop rule

Known failures are negative controls, not fresh graph proposals:

- H1 float targets with double state and absolute interpolation failed broad raw accuracy. Its silent-first sums predict approximately592/594 and148/147, while several cold sums differ far more.
- The distinct H2 float-target/float-state/absolute-interpolation corner also failed broad raw accuracy. Its historical own-static failure is now diagnostic under the updated goal, while its independent raw regressions remain measured facts.
- OLD-RAMP matches the .11 cold96 kHz cancellation pair closely, but misses its silent-first pair and the .04 numerator/.23 broader pattern. A good one-setting endpoint match does not establish its target calculation or whole graph.
- Earlier fixed BW1.893 self-correcting/previous-target-difference controls and the three prebounded adjacent-bandwidth candidates failed their five-word C1 gate. Reuse those recorded failures; do not rerun them under another name. Earlier normalization/amplitude alternatives and zero-target variants likewise remain in the prior-work ledger.

The present evidence does not identify one genuinely new arithmetic graph that should be implemented. The recommended next action is to freeze one independently motivated source graph for the constraint test above; if none is supported, stop at that identification limit. The new data justify a joint feasibility question, not another unconstrained math/constant search. No solver, candidate, or new audio is executed by this proposal.

Only a graph that survives the declared joint constraints should become one immutable private source candidate. Its subsequent known-data prediction should use all444 complete reference histories and the943-reference broad corpus, retaining raw startup/events/silence/tails and every regression. Existing actual-baseline goldens should be byte-checked wherever available, and special quarter/eighth Gain cases must reuse their previously declared public-bin mapping without audio gain fitting. No combined scalar/Color source should be inferred from separate trials without a new explicit freeze. The reserved .067 output remains unavailable until a general source is frozen for independent validation.
