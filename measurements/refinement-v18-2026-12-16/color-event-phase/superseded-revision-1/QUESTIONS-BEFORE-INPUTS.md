# Questions and confounds to settle before V18 inputs

This is a source-only design note. It proposes no model calculation, fit or
additional render arm. Root should approve or revise the fixed design before
any new input/measurement lock.

1. **What observation distinguishes the proposed clocks?** At phase13, the
   Color request occurs13 samples past a global32 boundary. Event-age curves and
   absolute-sample coordinates should both be retained. A transition near the
   next absolute epoch differs from one tied to request age, but first visible
   Float-word movement can also be delayed by smoothing, rounding and emission
   order. No single visible breakpoint uniquely identifies a private clock.
   Callback-relative behavior is another explicitly untested alternative: both
   conditions cut at240000 and240013, so the second cut can affect phase0 even
   though its Color request was earlier. No alternative is fitted here.

2. **Is a same-Gain setter a pure cut?** The new conditions have identical cut
   times, but exchange the *types* of setter at those times. A Gain no-op could
   refresh a shared control state, smoothing target, cache or phase despite its
   unchanged value. Matching callback boundaries does not exclude that effect.
   Zero-LEFT traces, quarter/eighth compatibility and the phase0/V17 diagnostic
   can reveal some consequences, not prove transparency. The proposed conclusion
   is therefore about these public request schedules, conditional on the
   instrument—not an unqualified Color-only private-clock attribution. No third
   no-op arm is added; if Root requires one, the design must change prospectively.

3. **Does the native bridge mirror public setter semantics?** The accepted
   native bridge synchronizes all four parameters at each callback; the public
   host applies the requested event parameter before that callback. New native/
   actual H0 word parity is required for both schedules. That verifies the owned
   baseline in this context; it does not certify Sausage Fattener's hidden setter
   behavior. Use one fresh process per condition/repeat, fresh instance per file,
   fixed quarter/eighth case order and lexical file order. Neither a process
   restart per file nor changed file order should be introduced inadvertently.

4. **Which coordinate is being compared?** Same event ages place the LEFT pulse
   at absolute times13 samples apart, where the continued right sine has a
   different phase and private background state need not match. Conversely, the
   dense sets naturally share some absolute pulse times; those use different
   event ages. Root can predeclare both coordinate tables from the same fixed
   inputs, with no new arm: event-age pairs test schedule-relative response;
   shared-absolute-time pairs hold the literal input words fixed while changing
   request history. Neither is fitted waveform alignment. Zero baselines must
   remain condition-specific and are never corrective traces.

5. **What can V17 tell us about the extra cut?** New phase0 adds a Gain no-op/cut
   at240013 and extends EOF by13. A known common-prefix comparison can retain all
   old276900 samples at their original positions, but is descriptive and cannot
   isolate setter effect from callback length or the changed last callback.
   The additional suffix is separately retained. No old/new comparison replaces
   full new primary recordings or becomes a source-selection shortcut.

6. **Are the causal controls still valid after the step?** The unchanged117 Hz
   guard may cease being hot after Color reaches100%. Strictly prior certified
   common-RIGHT hot chunks must support every pulse through its actual containing
   chunk end, with the same one-second retention limit. Keep unknown/incompatible
   earlier cells, exact stereo prefixes, RIGHT invariance, observed quiet,
   headroom, repeats and one role-global scalar alternative across both phases.
   Unexpected combined/LEFT significant onset offsets block causal curve
   interpretation. Quiet output alone does not establish private sleep state.

7. **What does constant or alternating word movement mean?** Preserve raw sample
   and proxy words, exact scale, zero-at-onset and separate dyadic differences.
   Check[1,2) before in-bin Float-word increment interpretation and retain tie/
   parity/boundary caveats. A fixed Float-current/delta program is not identified
   from constant steps alone; nonuniformity alone does not reject every such
   program. No target, coefficient, delta, clock or precision fit is proposed.

8. **When is another model allowed?** Only after new scientific gates, independent
   source review and Root stage authorizations. Failed controls remain failures
   and keep all raw/descriptive rows; they cannot be repaired by relaxing a gate,
   shifting output or selecting a favorable phase/history. No production change
   follows from preparing this design.
