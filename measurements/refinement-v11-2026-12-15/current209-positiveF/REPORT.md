# Current209 confirms one rounded-ratio insufficiency

The historical rounded-coordinate conflict **survives a verified current209
replay**. Under the declared exact float audio graph and owned current E/T,
no deterministic memoryless function of the current binary32 ratio and original
unity branch can match both F100 observations at frames24011/24027. Replacing
only the function or exponent consuming that fixed rounded argument cannot
provide exact closure. This does not identify the reference's private envelope,
threshold, calibration, precision or gain law, and does not justify a DSP retune.

All nine complete instrumented recordings equal the unchanged current209 H2
baseline byte-for-byte: **1,728,306 channel sample words**. Every witness,
parameter, makeup, activity, sign and headroom guard passes. All7,992 individual
own-source inverse controls and all2,664 common own-source controls pass before
reference inference. Recomputed reference unions, restricted to the original
[0,1] domain, match all2,664 immutable v8 H4 unions exactly.

## The portable conflict and the nonportable envelope

Both current-source points are96kHz/staticF100, threshold word1017344943,
ratio32 word1080172857, unity branch true, and source R word1050962560:

| Frame | Current209 E, binary64 hex | Current209 ratio, binary64 hex | Full reference R union |
| --- | --- | --- | --- |
|24011|`0x1.20c095de50f4fp-4`|`0x1.c44271e2967bfp+1`|[1050962560,1050962560]|
|24027|`0x1.20c096074b64fp-4`|`0x1.c4427222c52dbp+1`|[1050962432,1050962432]|

Their complete unrestricted-float common R sets are disjoint by128 integer
float words. These sets include every admissible positive float X baseline
preimage and every admissible R interval, intersected across all three witness
recordings. They are not final-round-only bounds or merely lattice-filtered
words. No reference word is selected to create a correction or audio model.

The source207→209 replay confirms the importance of tracking the actual
coordinate version: **only18/2664 E values are bit-identical**, while all2,664
threshold words and all2,664 source reduction words are unchanged. Old E/T/R
tuples must therefore not be copied into current209 as if the envelope were
unchanged. The current conflict is recomputed from verified current traces,
not inferred from historical tuple identity. HISTORICAL-COMPARISON.json retains
every tuple comparison and the explicit two-point witness.

Wider coordinates do not conflict. In the current positive-F active cohort,
the exact rational E/T, ratio64 and exact E,T-pair maps each have691 groups:
303 singleton rows and388 repeated groups covering810 rows. All are consistent.
The ratio32+branch map has495 groups,250 singleton rows and245 repeated groups
covering863 rows, with exactly the one two-row conflict above. Every inactive
group and own-source collision control passes. The same four fixed maps are
also recomputed with all4,998 existing current209 F0 pulse observations; no
extra map or per-setting law is selected. Every group/count/intersection is
retained in CURRENT-COLLISIONS.json.

This rejects only sufficiency of the **fixed current ratio32+branch under the
conditional current envelope/threshold/audio graph**. A different global
coordinate can move float rounding boundaries; wider precision can distinguish
the two ratio64 values; a different shared state law can change E. An error in
the conditional common-path/makeup interpretation remains possible. The screen
does not separate those explanations or directly observe reference internals.

## All complete raw stereo scores

These include every original-position sample of each96017-frame recording,
with no alignment, normalization, fitted gain or deleted prefix/tail. There is
no new reference audio; original v8 recordings and metadata are reused.

| Condition | Maximum error FS | RMS error FS | Different reference words |
| --- | ---: | ---: | ---: |
|F0/w9|0|0|0|
|F0/w11|0|0|0|
|F0/w13|0|0|0|
|F100/w9|3.024935722351074e-6|6.516665408726505e-8|10288|
|F100/w11|3.024935722351074e-6|6.532770419695937e-8|10288|
|F100/w13|3.024935722351074e-6|6.552061783810119e-8|10288|
|F0→100/w9|3.024935722351074e-6|6.515172283299823e-8|7373|
|F0→100/w11|3.024935722351074e-6|6.530487292950818e-8|7373|
|F0→100/w13|3.024935722351074e-6|6.548817641174808e-8|7373|

The three F0 files are complete word matches. All six positive-F files fail
the complete1e-6FS maximum criterion. Exact source R membership remains
2479/2664 overall and928/1113 active positive-F points;185 active constraints
remain mismatched. The very small RMS values and unchanged source audio do not
establish complete-plugin sonic identity. This is a finite C0/Gain0/96kHz
identification cohort, not unseen validation or a bound on arbitrary Color,
Gain, rate, startup or material errors.

## Frozen execution and independent audit

Source freeze
`d97d3ae8cc3c010814470de5ad33baa4ba4345d104db675fd453d5d067778791`
precedes the private trace build. Artifact lock
`953a6819b8ebc12d1e94cd1b727cde3f4b27aefcf193332638e26cef88b16a11`
precedes all new own audio. The parent separately approved both capture stages
and then analysis freeze
`9dc51f3a75edd52e8de162a6ce206c4c91fdc08cbf3cf2b75625617c3ec82f39`.
No reference render or proprietary binary inspection occurred.

Canonical source is094ab6ad and the original H2 native library is4af1d673.
Marked read-only trace copies strip to canonical source byte-for-byte; bridge
markers strip to the unchanged H2 bridge. The same original64-frame process
calls,96kHz rate, zero warmup and Fatness-only event at24000 remain. Reference
Gain.5 maps to exact0dB using the current−36…+36dB H2 mapping; own Output.8 uses
its established exact0dB anchor. All nine new outputs verify the instrumentation
does not change the owned audio. The preparation's initial path assertion
stopped on the old staging207 top-level source before any copy/build/output;
its receipt is retained. The corrected active canonical source was frozen
before compilation, without changing the historical staging source.

INDEPENDENT-AUDIT.json reports PASS. It rehashes all source/artifact/operand
locks and rereads all capture/reference audio and traces. It independently
reconstructs all nine complete raw metric groups, all witness guards, all2,664
historical tuple comparisons, **15,984 individual witness preimages** and
**5,328 common R unions**. Its scalar Python integer binary search and endpoint
coverage sweep are independent of the original vectorized NumPy preimage and
two-pointer intersection implementations. All7,662 current coordinate rows and
all36 collision summaries also reconstruct exactly. No frozen code, criterion,
operand, prior result or failed point was revised after output.

No candidate, parameter retune, production source, Git, UI, MPC, installation or
public release action results from this replay. The useful next boundary is a
separately frozen joint precision/coordinate/state feasibility test. It must
retain this pair and all prior F0/F100 failures, and must not fit an exponent or
correction to these two samples alone.
