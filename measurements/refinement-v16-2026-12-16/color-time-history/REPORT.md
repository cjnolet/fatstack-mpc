# Same-history Color pulses: stable tested local response, tiny closure residual

The reference's early and late isolated-pulse perturbation responses agree
exactly in the declared translation diagnostic. This experiment does not
demonstrate continuing coefficient drift. It finds a reproducible, much smaller
cross-age closure residual in Sausage Fattener, reaching
`5.927576269554996e-21` FS. Its internal cause remains unidentified. FATSTACK's
native and actual-plugin closure and translation residuals are exactly zero.
No replacement algorithm or production change is selected from this result.

## Fixed experiment and controls

One 96 kHz/block128 condition uses Fatness 0, Color 25%, the inherited public
quarter-Gain bin, and the V12 cold guarded timeline. Four LEFT inputs contain
no pulse, a +2^-17 pulse at frame240000, that pulse at432000, or both. RIGHT's
guard prime/continuation and the Gain no-op at168000 are identical. Each complete
stereo file has448421 frames. Two independent process batches repeat all four
inputs; every file uses a fresh DSP/plugin instance.

All technical controls pass for native209, actual FATSTACK 0.2.9 and Sausage
Fattener 1.4.1.0:

- Every complete A/B pair is byte-exact: four pairs of896842 scalar words per
  role, with zero repeat maximum/RMS difference and no averaging.
- RIGHT is word-exact against the matched-zero record across every complete
  probe within each batch. Exact requested parameter IDs/order/words, the
  no-op event, file formats, finite samples and host metadata pass.
- All eight actual FATSTACK recordings match their native predictions in every
  word:7174736 scalar words. Reference rendering followed this preflight.
- Complete stereo peaks are `0.0221257284283638` FS for native/FATSTACK and
  `0.022179298102855682` FS for the reference, below the declared0.2 FS limit.
- All records have211648 observed strictly quiet frames immediately before the
  early pulse. Observed stereo peaks from early onset through EOF are
  `3.0843673357594525e-6` FS for native/FATSTACK and
  `3.08312201013905e-6` FS for the reference, below the inherited idle boundary.
- Conditional4x-RIGHT activity has a longest quiet run of384 frames, below
  96000. The exact conservative cell bounds agree on that run length. All6632
  postprime chunks per record follow actual callbacks, their168000 no-op split,
  and their at-most64-frame subchunks. Literal postprime inputs remain below
  the same boundary.

These are public and explicitly conditional instrument controls. Quarter/eighth
compatibility, C0 negative controls and signed/half probes are not freshly
remeasured. The controls do not expose a private Color input, state or arithmetic.

## Complete raw product errors

No complete actual-FATSTACK/reference recording is sample-identical or meets
the1e-6 FS whole-record peak limit. All primary scores retain original stereo
prime, startup, quiet intervals, no-op, floor, zero signs and tails. The A/B raw
outputs are exact repeats, so the following four rows each represent both
corresponding complete recordings; no failed recording is omitted.

| Input, both repeats | Complete peak error FS | Complete RMS error FS | Exact words /896842 | Words above1e-6 |
| --- | ---: | ---: | ---: | ---: |
| Zero | 0.00026293090922990814 | 2.4980375241176146e-5 | 1 | 27264 |
| Early | 0.00026293090922990814 | 2.498037524117643e-5 | 1 | 27264 |
| Late | 0.00026293090922990814 | 2.498037524117643e-5 | 1 | 27264 |
| Both | 0.00026293090922990814 | 2.4980375241176718e-5 | 1 | 27264 |

The common complete maximum occurs in the retained RIGHT/guard prime. RIGHT's
complete RMS error is `3.532758545924038e-5` FS. LEFT's complete peak error is
`6.119049867226844e-15` FS for zero input and `2.442916008371654e-10` FS for the
excited inputs. Early/late probe stereo maxima remain approximately7.46e-8 and
7.48e-8 FS, but those quiet-window values do not replace complete raw failures.
Each complete recording's largest ordered-Float distance is1913858377; that
near-zero-inclusive word metric is retained alongside absolute FS errors.
Every per-channel/window/relative-RMS score remains in `analysis/RESULTS.json`.

## Exact closure and translation diagnostics

The frozen closure relation is evaluated at every frame/channel of the whole
record. Translation uses only the known early/late input indices and all16421
declared common response/tail frames. It is not a fitted shift or a primary
accuracy score. Exact integer arithmetic in units2^-150 avoids subtraction
rounding; final-output cells retain ties and a conservative zero-underflow
outer envelope. Those cells do not bound internal feedback rounding.

| Role, each repeat | Closure nonzero /896842 | Closure positive-gap exclusions | Closure tie-only exclusions | Closure max FS | Closure RMS FS | Translation nonzero /32842 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Native209 | 0 | 0 | 0 | 0 | 0 | 0 |
| Actual FATSTACK | 0 | 0 | 0 | 0 | 0 | 0 |
| Reference | 16415 | 13880 | 2 | 5.927576269554996e-21 | 3.505793143128564e-22 | 0 |

Both repeats retain identical numerical counts and witnesses. Reference
translation has exactly zero dyadic residual at all32842 scalar rows, with no
positive-gap or tie-only exclusion. This supports stability of the tested
isolated perturbation response at these two ages; it does not establish a
universal fixed kernel or history-independent behavior for arbitrary inputs.

The reference closure has13882 final-output-envelope incompatibilities per
repeat. The two tie-only exclusions remain distinct from13880 strictly positive
gaps. Its first/worst LEFT witnesses are:

| Witness | Absolute frame | Offset after late pulse | Exact quantity in units2^-150 |
| --- | ---: | ---: | --- |
| First exclusion, tie only | 433680 | 1680 | interval upper endpoint0, open |
| First positive gap | 433681 | 1681 | nearest-zero gap916139097676711171457024 |
| First maximum absolute raw residual | 432161 | 161 | residual8460119554060969400336384 |
| Maximum positive gap | 437281 | 5281 | nearest-zero gap8457758370819534577729536 |

At the first positive-gap witness, `[B,E,L,Z]` output words are
`[27371f5c,240bb002,27371f5c,240baeff]`; the signed residual is
`-1223092919063238110347264` ticks. At the maximum-gap witness they are
`[a36b45e6,a36b56e1,a36b45e6,a36b3ae3]`. Exact intervals, endpoint flags, every
row and first/worst witnesses remain in the two full compressed closure CSVs
and the immutable analysis JSON. No reference diagnostic row uses a
zero/subnormal/minimum-normal cell; native/FATSTACK's zero terms remain flagged.

The positive gaps exclude explaining this small public closure difference only
by the declared last output rounding. They do not exclude fixed hidden feedback
rounding, long-memory audio state, forcing interaction or coordinate differences.
The two-second pulse separation limits overlap: closure mainly tests carryover,
so passing it would not rule out instantaneous nonlinearity. No measured zero
trace is added to a prediction, and no coefficient time-variation is inferred.

## Measured timing and additional prefix check

All12 declared early/zero and late/zero pairs across three roles and two repeats
have first exact difference at their input pulse, signal-significant onset
offset0 at the fixed1e-12 FS threshold, and peak offset0. All compared pre-pulse
stereo prefixes are byte-exact, with maximum/RMS difference0. The perturbation
peak is `1.909711500047706e-6` FS for native/FATSTACK and
`1.9097069525648917e-6` FS for the reference at both ages. No unexpected
significant onset is flagged. Actual hosts also report0 samples, separately
from these measured known-input onsets. There is no fitted lag, latency
compensation or timing correction. Scope is this guarded96 kHz condition,
not MPC hardware I/O, wrapper latency or arbitrary host/input behavior.

After the completed frozen analysis was read, Root requested one additional
post-hoc descriptive check: compare Both with Early before the late pulse.
All six role/repeat pairs are byte-exact on frames `[0,432000)`, each containing
864000 scalar words, with maximum/RMS difference0. Input/output hashes were
rechecked first. This was not a predeclared acceptance gate, alters no original
result, and is recorded with its chronology in `FINAL-RECEIPT.json`.

## Evidence and unchanged product

Source freeze `f26a51f61a894e36fc39a38f2392f2b8ae25332e928388696b242ec1796b1b2b`
pins154 files. Independent method/source review preceded Root's separate
synthetic, native, actual-H2, reference and analysis authorizations. All source,
input, artifact, public metadata and stage receipts remain retained; there was
no model retune, variant selection, gate relaxation or rerender. Primary raw
outputs and all twelve diagnostic CSVs stay local with hashes. The final receipt
binds these artifacts and the after-execution frozen-file verification.

Production remains raw/Desktop0.2.9 and MPC0.2.21. Full sonic identity is not
established. No runtime, Git, UI, device, installation, restart or publication
change follows this measurement.
