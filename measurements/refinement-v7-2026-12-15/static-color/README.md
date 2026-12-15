# Static Color target constraints

No new DSP candidate is justified by the current constraints. This analysis
separates the requested parameter, intended coefficient target, finite ramp
endpoint and signal-state arithmetic. It does not use a history lookup, fit a
bandwidth, repeat an arithmetic grid or render audio.

For Color .11, the actual c6f parameter roundtrip produces the same float Color
and `8*Color` gain target as the direct public normalized request. At all three
rates its fixed target is **45.4812049866 Hz / .8799999952 dB**. Native Gain -7
rounds to -7.00000047684 dB; that small scalar rounding cannot identify a Color
coefficient law or explain a persistent phase mismatch. The reference's hidden
parameter arithmetic is not claimed to be recovered by this source check.

Under c6f's existing float control smoothers with stagnation snapping, starting
the frequency/gain states at either C0 or C1 reaches the exact final .11 target
within .158 seconds at 44.1/48/96 kHz. At +2/+10/+20 seconds both scalar states
are identical. The double Color target then recalculates from the current
values, and its ordinary interpolation catches up within two 32-frame
boundaries. There is no accumulated-coefficient endpoint or history lookup in
this canonical Color path. The separate actual-VST regression will test full
audio behavior across all four knobs rather than infer it from these states.

The low-Color target is numerically sensitive. One float ULP of a1 is about
.285%/.338%/**1.348%** of the C.11 DC denominator at 44.1/48/96 kHz. At C1/96 kHz
the same ratio is only .0000749%. Thus small normalization/rounding differences
can have much larger low-frequency effects without identifying which target
or operation order is correct. Once-rounded coefficients are recorded only
as a conditioning diagnostic; they are not a proposed processing model.

The independently validated C1 vector is a **held conditional endpoint**, not
an identified intended target. C6's fixed C1 target differs from it by about
12/-35/70/-35/73 held-float ULP across b0/b1/b2/a1/a2. Reading those endpoint
differences as a new bandwidth or copying their bits would conflate target
generation with coefficient/control trajectory. Existing phase1 b0 evidence
at 33/65/97 does not establish the full target formula.

Earlier work already tested public amplitude alternatives, common reciprocal
versus individual normalization, float signal state alone, float accumulated
ramps, previous-target deltas and zero-target shortcut removal. Their failures
are retained. No new discriminating low-C.11 static coefficient constraint yet
selects another general math/initialization rule, so none is proposed here.
The ongoing settled-output study is independent of this target arithmetic
analysis and can provide a new constraint without assuming material history.

`RESULTS.json` retains exact target/control values, coefficient vectors,
conditioning and C1 endpoint comparisons. `DECLARATION.json` pins dependencies
before the fixed-setting computations. `tools/analyze_static_color_v7.py`
reproduces them. Generated helper code/binary stays local. Source c6f, wrapper
and artifacts were not edited.
