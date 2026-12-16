# Next Color mechanism: establish local time invariance before another kernel family

Proposal only. This note reads prior source reports; it creates no waveform,
calculation, prediction, render, fit or production change.

The remaining low-Color error is not supported as a universal EQ-curve or gain
correction. V12's fixed, unforced Float DFI family retained one stable denominator
pair but failed its exact recurrence at cold positive-full sample 134 (four
ordered Float steps). V15's separately derived Float TDF2 family has an empty
necessary polygon already at sample 46. Each result closes its declared graph,
not every filter realization. Neither produced a complete coefficient lock.

Changing only current209's fallback Color arithmetic to Float also failed eight
of nine declared gates over all 930 complete recordings. It lost an existing
accuracy pass and worsened Color 12.5%; the small phase-error improvement is not
an accepted mechanism. V14's secondary Color/C0 response comparison localizes
its largest immediate magnitude error to Color 25% at 96 kHz/20.5 Hz (about
0.258 dB), versus about 0.0102 dB after silent-first startup. Relative Color
response itself changes between measured periods. The original 400 absolute
stationarity failures remain failures. These observations favor resolving the
low-Color numerical/state premise before fitting an EQ endpoint.

Three premises remain unestablished:

- **Coefficients and time:** settled public requests do not prove held internal
  coefficients. V11 own-first-wake, V12 callback-local phase, and the specified
  previous-double-target/current-Float programs failed their own tests. Their
  failures do not establish a different clock or exclude every time-varying law.
- **Literal input and forcing:** quarter/eighth scalar compatibility and causal
  sleep checks constrain public behavior, but do not observe a private Color
  input or state. V13's fixed callback input-floor composition failed its cohort
  gate, while improving quiet-word matches. Neither its failure nor the V12
  recurrence witness locates the approximately 1e-18 floor or proves an unforced
  isolated kernel. A matched zero output is not an additive correction trace.
- **Kernel graph and precision:** only specified DFI/TDF2 operation orders and
  finite-precision compositions have been excluded. Accumulation order, retained
  precision and state realization remain conditional. No private architecture
  follows from a public scalar-cell inverse or a close spectral fit.

## One proposed public-audio probe

Use one **same-history two-impulse closure/translation experiment** at the
existing 96 kHz, Fatness 0, Color 25%, quarter-Gain setting and block128. Retain
the V12 right-guard prime/continuation and cold public-control timeline. Make four
left inputs: no pulse; the retained positive 2^-17 pulse at suffix frame 240000;
the same pulse at frame 432000; and both pulses. All four records share identical
input and event bytes except those declared samples. The two-second spacing
preserves 32/64/128-frame timing and the observed callback-floor sign parity;
it does not assert equal private states or equal right-guard sine phase. Fresh
activity, headroom, right-invariance and repeatability checks remain required.

The two labeled secondary questions are whether the two-pulse perturbation
closes against the two corresponding single-pulse perturbations, and whether
the early/late single-pulse responses agree at the known input offset. This is
one local experiment with fixed interventions, not a rate/Color/precision grid.
Keep all four complete raw stereo recordings and unchanged-FATSTACK/reference
scores from frame zero through the full last tail. Matched-zero differences
and the known input-time translation are diagnostics only: no primary alignment,
normalization, trace injection, C0 deconvolution or fitted coefficient follows.

A reproducible translation difference beyond separately established arithmetic
and activity uncertainty would challenge a fixed local input-output response.
Closure failure would instead leave state-dependent rounding, nonlinearity,
forcing interaction and coordinate error entangled; it would not prove changing
coefficients. Passing both would motivate inspecting another explicitly stated
kernel/precision graph, without proving it. Freeze quantitative decision bounds,
repeat controls, exact inputs, baseline predictions and an independent review
before any execution. This note authorizes none of those stages.

This is a contextual extension, not a claim that paired impulses are new. The
old .04 never-active/prior-active paired pulse-minus-no-pulse LTI fit already
failed and hit its bounds. V11 compared cold with a prepended silent history;
V12 used one late pulse per input and tested specific clock/kernel hypotheses;
V13 changed floor placement and proposed block127/128 holdouts; V14 compared
repeated multisine periods. The distinct addition here is the four-record
superposition closure at two ages within one continuously guarded public
history, without repeating the failed transfer fit. It can narrow the next
premise; it cannot identify arbitrary hidden forcing versus arbitrary time
variation on finite data.

Source context: V11 `color-identification/PROPOSAL.md`,
`color-silent-first-audit/REPORT.md`, `color-own-wake/REPORT.md`; V12
`color25-direct-ftz/REPORT.md`, `color25-kernel/REPORT.md`,
`startup-host-clock/REPORT.md`, `callback-color-phase/REPORT.md`,
`color-state-law/REPORT.md`; V13 `input-floor/REPORT.md` and
`forcing-proposal/PROPOSAL.md`; V14 `color-eq-lowlevel/REPORT.md` and
`color-response-summary/REPORT.md`; V15 `broad-checks/REPORT.md` and this
mechanism's `REPORT.md`. The V11 inventory explicitly links the older .04
paired-impulse failure in V8 `silent-first-wake-proposal/README.md`.
