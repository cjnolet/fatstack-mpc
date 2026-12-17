# Stereo activity versus control state: bounded prior review

The admitted public observations reject a simple fully channel-independent
audio bypass for HP2 and strongly constrain the analogous Gain interpretation.
They do **not** identify whether Gain/makeup/limiter control state is one shared
object or separate channel states that agree in the measured regimes. A common
audio gate and per-channel controls are different hypotheses. No graph is
implemented, selected or predicted here.

This review reads named owned/public source and already-closed reports/score
metadata only. No WAV/NPZ, PCM reduction, numerical model, library, compiler,
host, reference binary/source, sealed data or new audio was accessed. Source
snippets and already-stored observations are copied without new scoring.
Production, Git, UI, device and V19 files are untouched.

## Direct constraints and limits

| Evidence | Public constraint | What it does not establish |
|---|---|---|
| V5 `left_continuous` | LEFT becomes a .05FS sine at.125s while RIGHT retains its3e-6FS carrier. At2.7–2.9s RIGHT differs with fixed Gain−12/0/+12 and Fatness0/.5/1. This contradicts simply bypassing all quiet-channel processing because its raw input is subfloor. | Diagnostic slopes include filters/scalars and are not exact Gain estimates. They do not directly observe every internal stage input or prove all six gate objects share state. |
| V6 HP2 block1 | At onset0's HP2 wake, HP1 LEFT is−1.527286622149404e-5, RIGHT+7.63643311074702e-6. Only LEFT exceeds the measured floor, yet both reference channels use HP2's own phase-zero response. All18 stereo first-wake samples across9onsets match; advancing HP2 from HP1's earlier wake matches0. | This proves the declared conditional stereo-stage timing, not Gain/makeup/limiter control sharing. A stage's own wake means HP2 versus HP1, not an independent wake for each audio channel. |
| V6 HP1/HP2 guarded isolation | A RIGHT guard wakes the causal HP path while LEFT remains tiny. Frozen HP kernels reproduce both recorded channels, including fresh finite waveforms, under stereo stage activation. | Those later downstream stages are deliberately asleep. This evidence supplies no direct Gain or makeup state trajectory. |
| V6 Color-isolation preflight | RIGHT HF primes the path, then persists subfloor in raw input but remains above floor after Color. LEFT is exactlyzero until its2^-18 DC step at3.9s. LEFT's quarter/eighth Gain responses are attenuated by the requested Gain although LEFT itself was never raw-hot. The response stays flat, rejecting ordinary active HP DC rejection in that late window. | The original strict unityDC gate fails45ULP; do not claim exact isolation, a private node, or unique coefficients. The observation rejects a simple channel-local Gain audio bypass under this history, not every hidden gated-control program. |
| V6 late Gain event | RIGHT midpoint→quarter Gain at1.75s converges to constant-quarter RIGHT output exactly in the admitted late window. | LEFT has no signal during that transition. This is not a measured LEFT control trajectory or proof that LEFT and RIGHT use one smoother state. |
| V9 quiet Gain automation | Actual/native H2 quiet recordings are reference-bit-exact on both channels at48/96k, F0/C0,13 off-grid/ULP-neighbor Gain events with original cuts. Both quadrature channels have sustained signal above the Gain-stage activity floor. | Separate identical controls and a shared control are observationally equivalent when both see the same control/activity history. No44.1k quiet bit-exact automation or different dormant-channel control histories is supplied. |
| V5 linked dynamics; V10 RIGHT-key/LEFT-witness | A strong signal in one channel changes gain on a quiet opposite-channel witness. Opposite-direction V5 validation and V10 strong/low RIGHT pairs support stereo-linked reduction. | A linked detector can coexist with per-channel audio histories, control memories, or a common audio gate. It does not prove common Gain or makeup smoother storage. |
| V6 terminal DC scalar | The midpoint/quarter LEFT DC ratio agrees with the admitted active makeup/limiter normalization at final-output rounding precision. Quarter/eighth share the same tiny Color DC factor. RIGHT activity therefore changes the scalar path seen by a subfloor LEFT witness. | Physical ownership of the+1dB/P normalization is not established. This does not independently identify a shared limiter gate, limiter control-state object or private module order. |

## Exact retained observations

The V6 preflight uses96kHz/block128, no warmup, F0/Color1, initial quarter,
eighth or midpoint Gain. RIGHT is a6720Hz sine with.03125FS prime for.25s,
then9.8e-6FS. LEFT iszero except `[374400,412800)`, where it is2^-18FS.
The public Gain setter event at168000 is retained even in same-value controls.
The strict DC check uses `[379200,408000)`.

Stored quarter LEFT DC is9.536794323139475e-7 versus the old unityDC assumption
9.5367431640625e-7, a45ULP failure. The separately labeled diagnostic records
the same1.0000053644180298 factor at quarter/eighth Gain. Observed midpoint/
quarter DC ratio is4.48779035203864 versus the known-active normalization
diagnostic4.487790488533314. Those observations support the conditional scalar
interpretation, but never replace the failed strict isolation gate.

V5's late RIGHT diagnostic slopes at44.1k are1.103548634955638 forF0,
0.27719637671780073 forF0/Gain−12 and4.3933144100986965 forF0/Gain+12.
The corresponding96k values are1.1038877743278017,
0.27728156391673836 and4.394664548073305. They are **fitted diagnostic
slopes already stored in the closed report**, not primary accuracy metrics,
new scalar estimates, or proof of isolated intermediate gates.

The V10 post-warm experiment's six strong/low RIGHT pairs keep LEFT bytes
identical. LEFT is a period8 witness and RIGHT a period4 key, with fixedF0/C0
and Gain0/+36 across44.1/48/96k. All18 role/pair conditional guards pass in
the declared live.3–2s window. The complete44.1k cold low companions still hit
the limiter ceiling; those raw failures remain. The exact-R inverse is
conditional on the shared-path/uncompressed-companion graph. Its all-source
positive controls do not turn that assumption into proprietary state access.

## Four distinct forms of sharing

1. **Stereo audio activity:** whether either channel wakes processing for both.
   HP2 supplies a direct conditional one-hot-channel counterexample to
   independent audio gates. Gain has a strong quiet-witness counterpart.
2. **Linked detector/reduction:** whether a key in one channel affects the other.
   V5/V10 support this. It is independent of the control-storage question.
3. **Control values/updates:** identical public requests and settled factors can
   apply to both channels even if separate states exist. V9 constrains the
   complete active trajectory, not differential dormant histories.
4. **Audio memory:** HP/Color delay registers remain per channel in the owned
   source; a common gate never implies a common filter audio state.

Canonical209 has one `inputGainState`, `makeupDbState`, `thresholdState`,
`kneeState`, Color frequency/gain state and envelope, six stereo `IdleGate`
objects, and two audio filter-state arrays. Controls update every processed
sample before stage loops. This is the accepted **owned implementation**;
source layout is not a public proof of the reference layout.

No admitted test uniquely distinguishes shared Gain/makeup controls from
channel-specific dormant controls that still apply shared audio processing and
converge to the same settled targets. Conversely, a model that freezes a
never-hot channel's Gain forever while ignoring public target changes would
have to explain the V6 LEFT quarter/eighth scalar observation; a model that
bypasses that channel's audio would directly contradict it under the admitted
isolation interpretation. A target-tracking asleep control could survive those
settled observations and still differ during wake, so it remains a hypothesis,
not an explanation selected from the predominantlyRIGHT startup residual.

## Bounded next discriminator

`PUBLIC-PANEL-PROPOSAL.md` describes a small, unexecuted channel-transform
panel on the exact original callback/setter schedules. No equivalent exact
eight-mask/fresh-swap/mono/single-active automation panel was identified in the
named source/report inventory. That is a bounded absence statement, not a
universal search result. Old alternate-channel keys, both-active Gain steps
and constant-Gain DC probes do not already supply it.

The panel first tests public channel symmetry and dependency on activity
history. Passing swap symmetry is compatible with both shared and symmetric
per-channel control states. Neither a passing panel nor an observed residual
alone would select a dormant-control law. Root's owned trace remains a separate
owned-source observation with its own mandatory fidelity gates.
