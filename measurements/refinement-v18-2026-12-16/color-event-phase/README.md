# Matched-cut Color event phase — revision 2, source review only

This prospective public-audio study asks how the measured Color transition relates
to request age, absolute sample phase and callback context. No new audio inputs,
executor, model calculation, build, host run or measurement freeze exists. Root
must approve this design and its separate host-build plan before those stages.

V17 measurement controls passed. Its public first-output proxies agreed across
tested host blocks; the reference had constant within-32-span word increments
where accepted H0 alternated. That observation does not establish private
coefficient precision, an internal clock or that a public sample is private b0.

Revision 2 replaces the newly proposed same-Gain setter with an empty parameter
event. The exact owned host source accepts `{}` and loops zero properties, so it
invokes zero setters while retaining the scheduled callback cut. Revision 1 and
its original receipt are preserved byte-for-byte in `superseded-revision-1/`.

| Condition | Frame 168000 | Frame 240000 | Frame 240013 |
| --- | --- | --- | --- |
| Phase0 | Same Gain | Color .25 → 1 | Empty `{}` |
| Phase13 | Same Gain | Empty `{}` | Color .25 → 1 |

Both new conditions keep 96 kHz, block 127, Fatness 0, the same quarter/eighth Gain
bins, own Output at 0 dB and the V17 RIGHT guard. Each phase uses the same 147 LEFT
pulse ages plus a zero-LEFT baseline, all with exclusive EOF 276913. Two phases,
two repeats, two Gain cases and 148 inputs give 1184 complete recordings per role.
There is one fresh process per phase/repeat and one fresh instance per lexical
input, with quarter before eighth. Accepted raw209/H0 is the only baseline.

The old frozen host lacks a verified exact-source-at-compile receipt. The next
study therefore proposes a new isolated host from a copied exact owned source and
pinned public JUCE/toolchain inputs. The same new executable must host actual H0
and the reference within V18. The [build plan](owned-host-build/BUILD-PLAN.json)
requires Root approval before even CMake configure, which can itself compile JUCE
helpers. A new native/actual complete-word parity check remains mandatory.

Complete stereo records at their original levels and positions stay primary,
including all prefixes, both cuts and the full tail. Existing exact-prefix,
RIGHT-invariance, repeat, scalar-feasibility, prior-activity, quiet, headroom and
onset controls remain. A new crossphase baseline gate requires exact stereo
zero-LEFT-baseline output equality on [0,240000), before either Color request. Failures
retain all raw observations and block causal curve claims.

Two comparison tables are proposed from the same recordings. Equal event ages
put the pulse at different absolute RIGHT phases. Shared absolute pulse times
hold the literal input words fixed while changing Color history; they do not
prove equal private state. Neither table uses output alignment. Public first
samples are scaled only with ldexp(y,19) or ldexp(y,20); zero subtraction remains
a separate diagnostic. Word-step, tie, binade and rounding limits remain explicit.

V17 comparisons use only its original [0,276900) support and remain descriptive.
The extra callback cut, extended final callback and new host can change context.
The new 13-frame suffix is retained separately; every new primary keeps full EOF.
No target, coefficient, clock, precision fit, failed candidate or extra arm is added.

See [PROPOSAL.json](PROPOSAL.json), [questions](QUESTIONS-BEFORE-INPUTS.md) and
[host provenance](owned-host-build/PROVENANCE.md). This packet authorizes no build,
input preparation or rendering. Production, Git/index, UI and MPC remain untouched.
