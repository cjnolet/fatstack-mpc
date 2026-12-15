# Reference matching, iteration 8

No DSP candidate in this checkpoint is promoted. The canonical raw DSP remains
0.2.7 (`ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`),
and the settled-control contract remains unchanged: coefficient/control targets
depend on the current settings, with short smoothing and ordinary audio state.
There are no previous-knob-position modifiers or per-setting coefficient tables.

The work uses public audio/parameter interaction with the installed reference
1.4.1. It does not inspect its source or machine code. Complete raw audio is the
accuracy score: no alignment, startup removal, output normalization or fitted
output gain. Explicitly fitted effective-transfer diagnostics are labelled as
identification and are not substituted for these raw scores.

## Main findings

- Existing low-Color/Fatness-zero errors are overwhelmingly below 200 Hz:
  99.857% of their residual energy in the v6 corpus and 99.868% in v7. They persist
  after startup. This points toward low-frequency transfer/precision work, while
  combined controls alone do not uniquely identify a processing stage.
- A general float coefficient-target calculation with double audio state and
  absolute interpolation improves the selected Color .11 comparisons by about
  3–6%. It fails the broader frozen test. For example, v7 96 kHz mean RMS increases
  from .0047108067 to .00495333 FS and worst maximum from .207318664 to .22013903
  FS. The source is retained as a rejected experiment, not a new release.
- Rounding only graph-buffer outputs through float passes its declared numerical
  screen, but improves aggregate mean RMS by only .00000259%–.00021877%. Complete
  1e-6 FS audio pass counts stay 105/831. It is retained as precision research.
- Replacing the limiter's linear tanh table with analytical double tanh fails the
  mean-error gate in two of nine corpus/rate groups, with unchanged pass counts
  and worst maxima. It is not promoted.
- The C0 makeup clock closely matches the reference. New separated Fatness/key
  interventions and algebraic static-control cancellation narrow the larger
  dynamics remainder toward the moving threshold coordinate. They do not identify
  a unique arithmetic law. No attack, release or threshold retune is selected.
- A quiet-channel witness at two existing 44.1 kHz neutral startup maxima shows a
  common gain discrepancy across channels. An owned-DSP trace confirms very large
  startup detector envelopes and active linked compression; the limiter is
  inactive at the examined maxima. Every public trace output byte matches the
  baseline. This is a more specific diagnostic than assigning the residual to the
  limiter, but does not establish the reference's exact detector implementation.

`stage-rounding/`, `static-color-id/`, `dynamics-isolation/` and
`limiter-transcendental/` contain the declarations, frozen source deltas, complete
per-case results and limitations. Studies share old recordings and are not
independent evidence simply because they have separate names. Reused comparisons
cover 943 reference conditions (831 audio, 112 silence), plus nine Output-mapping
and 104 static-control guard recordings. Every one of the 1,056 baseline native
outputs reproduces its pinned ARM golden exactly in the whole-suite studies.

The exploratory low-Color transfer fit is not a target-generation law. At 96 kHz,
the old cold float-ramp trajectory comes close to the fitted Color .11 pole,
but does not explain the complete Color .04 coefficient/transfer vector. The
existing 13 tones do not uniquely identify all coefficient float words; their
correlations and uncertainty are retained. A history-indexed lookup or a patched
endpoint would not meet the static-control requirement.

## State of the product

The Mac 0.2.7 artifact, local enhanced 0.2.14 core, all fifteen enhanced parameter
IDs, approved artwork, presets, Output range, clipping and idle behavior remain
unchanged. The other chat owns subsequent UI work and public catalog artifacts.
No MPC install, restart, VST3 installation or public release occurs here. The
private universal VST3 in `candidate/` compiled successfully while broad selection
was running; it is explicitly rejected and received no fresh validation audio.

Text/source and hashes are checked in; generated audio, arrays, libraries,
executables and build caches stay local. This iteration does not establish sonic
identity or whole-plugin sample accuracy.
