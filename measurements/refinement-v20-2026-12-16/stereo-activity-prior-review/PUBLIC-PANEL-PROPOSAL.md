# Source-only public channel-transform diagnostic proposal

This is a design for Root review, not an input-generation, numerical, host,
reference or model-execution authorization. No new inputs or predictions exist.
No new DSP graph or precision/state grid is proposed.

The narrow question is whether the original startup mismatch follows the
input/activity history, follows a fixed output channel, or disappears when both
channels receive identical histories. This can falsify simple explanations;
it cannot by itself identify shared versus symmetric per-channel control
storage. A subsequent causal dormant-control experiment would require its own
design and freeze if this panel supplied useful constraints.

## Small first panel

Use the original44100Hz/block128 input/timeline, preserving all639674frames,
353024prefix frames, controls, source-channel words, no warmup and every one of
the11original callback cuts. Reuse each role's exact nonempty event objects and
setter order, including no-op requests; do not replace them with empty cuts.
No input is rescaled, gain-matched, aligned, filtered or normalized.

Let the original complete input be `(L,R)`. Fix these five input treatments
prospectively, using literal Float32 copies and positivezero:

| Treatment | Complete input | Purpose |
|---|---|---|
| Original | `(L,R)` | Fresh same-protocol repeat and link to unchanged original reference/cache |
| Swapped | `(R,L)` | Explicit paired channel-symmetry diagnostic |
| Duplicated mono | `(L,L)` | Equal input/audio/control histories in both channels |
| Single active LEFT | `(L,+0)` | One-sided activity control |
| Single active RIGHT | `(+0,L)` | Exact counterpart of the previous treatment |

Use four already-defined members of the original eight-mask plan: `original`,
`fatness_color_held` (Gain only dynamic), `color_gain_held` (Fatness only dynamic),
and `all_controls_held`. Their original initial/control values and all11cuts
remain exact. This yields20conditions per repeat,40 per role with two fresh
repeatsA/B. The other masks remain unchanged admitted evidence; there is no
automatic expansion. Root can reject this panel without acquiring anything.

This is deliberately a context panel: zero channels cannot reveal their own
hidden control state until a later excitation, and their filter audio histories
differ from active channels. A unilateral mismatch therefore cannot be called
a uniquely measured dormant Gain/makeup state. No ad-hoc later witness, trim or
extra wake pulse may be added after outputs.

## Required sequence before public output interpretation

Root would first freeze exact source, role-specific setter objects/order, copied
input construction, complete score/paired-diagnostic rules and all dependencies.
Owned H0 native predictions and actual unchanged FATSTACK output must agree for
every complete word before reference acquisition. Fresh referenceA/B repeat
controls must precede interpretation and retain any repeat failure. The
original treatment must also reconcile with the already-closed original cache
without rerendering or overwriting that cache. New files never overwrite old
ones; every attempted output/failure remains retained.

Complete raw stereo and each original channel are primary comparisons against
the matching reference treatment, with signed-zero/word equality and peak/RMS
errors retained. Every prefix, startup, later event and tail stays in the score.
Channel swaps are used **only** as explicitly paired symmetry diagnostics:
compare each renderer's swapped-treatment output with the literal permutation
of that renderer's original-treatment output. They never permute or correct a
primary FATSTACK/reference comparison. Likewise report literal within-output
L/R equality for duplicated mono and matching single-active counterpart
symmetry. No fitted tolerance, output correction or discarded channel is allowed.

## Explicit possible falsifiers and confounds

- A stable reference spike moving with the input under swap contradicts a fixed
  physicalRIGHT-only bug; it does not choose shared or per-channel controls.
- A stable spike staying atRIGHT under exact swap, while duplicated-mono inputs
  differ by channel, contradicts a symmetric same-reset same-control channel
  model. First check reference repeat/metadata/host channel mapping before any
  DSP interpretation.
- Reference duplicated-mono equality with a single-channel-only discrepancy in
  the original supports dependence on unequal audio histories. It does not
  distinguish filter memory, linked detector response, activity, or controls.
- Disappearance under duplicated mono or either single-active condition can
  also follow changed stereo peak detection or nonlinear operating level.
  These are materially changed inputs and cannot be read as isolated state
  interventions or model improvements.
- The old subfloor-witness/HP2 counterexamples remain mandatory constraints.
  No result licenses independent audio bypass that contradicts them.
- Symmetry passing everywhere leaves the specific dormant-control hypothesis
  unresolved. No model is selected and no source change follows automatically.

There are no H1 predictions, fitted controls, proposed output corrections or
sonic-improvement claims. This panel would describe finite public behavior
only; it would not establish hidden implementation identity.
