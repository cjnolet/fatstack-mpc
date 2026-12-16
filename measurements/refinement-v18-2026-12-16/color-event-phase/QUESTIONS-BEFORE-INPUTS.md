# Revision 2 questions before build, inputs or executor

This source-only design needs specific Root review. It adds no model, fit or arm.

1. **What can phase distinguish?** Event-age and absolute-pulse coordinates are
   both retained without fitted shifts. A visible word breakpoint can reflect
   smoothing, rounding, emission order or callback context; it does not uniquely
   identify an internal clock. Both conditions have cuts at 240000 and 240013.

2. **Does the extra cut call a setter?** Exact owned OfflineRender.cpp accepts an
   event whose parameters object is empty, loops zero entries and preserves the
   scheduler cut. The new non-Color cut therefore invokes zero setters in a build
   proven to use this source. The original Gain event at 168000 stays unchanged.
   The older frozen host's exact source-at-build provenance is unresolved; source
   and executable co-listings are not treated as proof.

3. **How is a new host proven?** Build only the copied owned host plus public JUCE
   dependencies in a fresh output directory. Pin source, standalone CMake, JUCE,
   compiler/tools and SDK before configure. JUCE configure may compile and run
   public juceaide and compiler probes; Root must authorize that stage. Preserve
   its logs and pin generated Ninja/headers/compile commands before compiling the
   host target. Recheck source/toolchain manifests and hash the final executable.
   No plugin target is defined, rebuilt or installed. Use this same host for all
   actual H0 and reference V18 runs; V17 comparisons include the host difference.

4. **Does native represent all events?** The accepted native bridge synchronizes
   all four current parameters every callback. Its three event frames must all
   be retained, with unchanged full values at the empty event. Actual manifests
   must preserve the literal `{}`. Old helpers assert two events; they must not
   silently omit the third. New complete native/actual H0 word parity is required.
   Fresh process per phase/repeat, instance per lexical file and fixed Gain case
   order remain mandatory; no unplanned lifecycle change is introduced.

5. **Are the conditions equal before either Color request?** For every role,
   Gain and repeat, compare zero-baseline stereo words across phases on
   [0,240000). Exact equality is a causal gate. Quantify mismatch count, first
   mismatch and maximum absolute difference; retain failures without treating
   output equality as proof of private-state equality. Excited-prefix and repeat
   gates still apply separately.

6. **Which pulse coordinate is compared?** Equal ages have absolute pulse times
   13 frames apart and different literal RIGHT phase. Shared absolute pulse
   times hold literal input words fixed while changing Color history. Neither
   coordinate establishes private state equality. Root must approve both tables
   before inputs. Each phase has its own zero baseline; it never corrects traces.

7. **Do activity and onset gates survive?** The guard may stop certifying activity
   after the Color transition. Use only strictly prior, certified common-RIGHT
   chunks through each actual pulse-containing chunk end and the unchanged
   96000-frame retention bound. Unknown/incompatible cells do not certify activity.
   Exact prefixes, RIGHT invariance, headroom, quiet, role-global arithmetic
   alternative and combined/LEFT onset zero at 1e-12 FS remain mandatory.
   Quiet output alone does not establish a hidden sleep state.

8. **What remains descriptive?** V17 shares only original [0,276900) support.
   The new cut, EOF extension and newly built host prevent identical-context
   claims. Preserve extra suffix and all full new primaries. Constant/alternating
   proxy-word increments do not identify a Float-current/delta program. Retain
   raw sample/proxy words, exact scaling, tie/parity/binade limits and separate
   zero/dyadic diagnostics. No gate relaxation, target/precision fit, favorable
   history selection, production promotion or device action follows from this plan.
