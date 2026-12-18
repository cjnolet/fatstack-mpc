# Current-main Color ablation and low-Color localization

All 15 source configurations executed successfully over 12 complete original
timelines each (180 full stereo renders). Fourteen are experimental changes and
one is current-main control. No candidate passes a complete no-regression gate.
This work changes no product source, Git state, SDK, reference binary, device,
release metadata or reference recordings. It makes no Color-fix claim.

The distinctive question was whether the dramatic prior amplitude4 result
survives a minimal patch to **current main 43b23c1a**, preserving its Gain/state
semantics and all non-Color DSP. The answer is yes for the strong fixed-C25
benchmark, but not for the automation fixtures. This separates the improvement
from the larger R3 research graph and from first-enable lifecycle hypotheses.

## Minimal target/storage interaction

`models/storage-pow-float/model.cpp` changes only the Color calculator amplitude
to the public fastapprox `pow(10.f, Float(gainDb)*.025f)`, replaces normalized
Double interpolation with five independent Float emit-before-add coefficient
ramps, and uses the admitted Float MUL plus four FMA audio kernel with an exact
identity-subspace guard. It keeps the original main absolute 32-frame clock,
audio-activation snapshot and all control stagnation snaps. There is no fitted
physical constant, coefficient tuple/table, first-enable special case, timing
alignment, signal shift, gain fitting, normalization, DC correction or trimming.

|Complete fixed F100/C25/G0 timeline|Main peak / RMS FS|Minimal candidate peak / RMS FS|
|---|---|---|
|44.1 kHz|0.01307589 / 0.000145232|0.003219068 / 0.000132015|
|48 kHz|0.001352727 / 0.000100212|0.000487685 / 0.0000347235|
|96 kHz|0.07713325 / 0.01026799|0.000305772 / 0.0000136574|

The 96 kHz fixed-case RMS improvement is about 752 times. The corresponding
automation peaks **worsen**, respectively, from 0.039279/0.027549/0.194470 to
0.069673/0.041589/0.203247. Weak-C25 full peak errors also worsen. Favorable fixed
benchmarks therefore cannot justify promoting this candidate.

Amplitude4 alone on main leaves the 96 kHz fixed-case peak at 0.0772443; adding
the Float audio kernel without incremental coefficient storage leaves 0.0794889.
Incremental storage with the original standard amplitude worsens it to 0.168193.
Thus the large improvement depends on target arithmetic interacting with
incremental coefficient rounding. It is not evidence for amplitude4 by itself.
Making only Color-frequency target multiplication/addition explicitly FMA
changes no output word on these 12 fixtures.

## Own-stage clock and independent control snaps

Four subsequent variants advance the coefficient clock only during the Color
stage's actual awake processing, optionally freeze its frequency/gain smoothing
while asleep, and optionally postpone its initial snapshot until positive Color.
They do not repair all settings. The own-stage clock's 96 kHz automation peak
improves slightly to 0.190501 but RMS worsens to 0.0211292 versus main 0.0200006.
Freezing controls changes the peak to 0.214188. Independent no-stagnation-snap
frequency, gain and both-control variants also fail. At 44.1 kHz no-frequency-snap
reduces one automation peak but increases the fixed-C25 peak to 0.0209546.
No candidate was selected by endpoint fitting.

## The largest automation discrepancy is settled very low Color

Per-event scores are retained in OWNCLOCK-RESULT. In its 96 kHz own-clock render,
the final event at frame 202877 sets Fatness 45.7%, Color **8.9%**, and Gain about
+3.73 dB. The worst sample is at frame 226640, about **247.5 ms after the event**,
with 0.190501 FS peak error. The preceding Color 1.9% segment also reaches
0.0938334 FS. The analogous final 8.9% segment is worst at 44.1 and 48 kHz too.
This is a held-state failure after automation, not an error restricted to a
rapid parameter jump. By contrast, the own-clock/frozen-control 96 kHz Color73
segment is within about 3e-9 FS during the long interval from frame70193 to136247.

Instrumented source-known traces reproduce every uninstrumented full waveform
hash exactly across four source graphs and three automation timelines. They
record original frame indices, coefficients from our own sources only, and
derived DC/Jury diagnostics. At held C1.9%, the 96 kHz normalized denominator DC
sum is only about 6.8e-6. Float ladder closure errors of roughly -1.8e-6 to -2.0e-6
give own-model DC gains about 0.70 to 0.74, whereas the canonical Double formula
has mathematical DC gain 1.0. This demonstrates numerical sensitivity in our
candidate; it does not establish the reference's private coefficients/DC gain
or justify imposing ideal closure on the reference model. Earlier reference
conditional experiments already disfavor treating ideal closure as universal.

The useful fresh public-host experiment is weak, matched-C0 control acquisition
for histories **Color37→8.9** and **Color51→1.9** at 96 kHz, with identical audio,
independent RIGHT probes, full repeats and latency-observer capture. The original
100-case stationary corpus's minimum positive final Color is15%, so those tests
would directly target these strongest automation endpoints. Root owns any such
acquisition; none was performed here.

## Evidence and scope

`RESULT`, `STORAGE-RESULT`, `OWNCLOCK-RESULT` and `NOSNAP-RESULT` retain full,
after-one-second, both-channel and exact-word metrics plus complete raw hashes.
Their respective FROZEN-BEFORE files pin all sources and reference/input files
before compilation/rendering and are reverified afterward. `TRACE-RESULT`
contains own-model diagnostics and exact instrumentation controls. Original
analytical scripts and minimal candidate patch are retained alongside them.
These are source-native owned-plugin screens, not actual VST3/MPC-host admission
tests or novel reference acquisitions. No public latency estimate is fitted or
used by any candidate. No measured reference coefficient arrays are included.

One diagnostic console command initially used an unresolved `Path('.')` parent
and failed before reading its records; the corrected command only summarizes
already retained interval scores. Experiment sources/results are unaffected.
