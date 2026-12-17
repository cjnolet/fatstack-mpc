# Gain wake question: fixed silent-prefix measurement

**Design only. No input, model, prediction, build or render is authorized or
produced.** The new owned trace motivates a public measurement question, not a
Gain reset rule: does the reference's Gain transition depend on whether its
initial silence has passed the independently measured activity lifetime?
The rejected asleep-target-tracking candidate did not add a wake snap; its
unchanged warm residual neither tests nor validates such a snap.

## First cohort: eight prefixes, one unchanged Gain-only arm

Use44100Hz, block128, zero warmup, fresh instances, and the original
`fatness_color_held` arm from V19 automation-factorial. Fatness/Color stay0;
initial Gain normalized0.5809999704360962 and every requested Gain word remain
unchanged. Native/desktop Output remains the exact old0dB anchor. Do not add
Fatness-only conditions to this first cohort: they would broaden the question
before Gain behavior is measured.

Fix these positivezero prefix lengths in frames, all multiples256:

`[0,256,8192,32768,44032,44288,65536,353024]`

The fixed44032/44288 pair brackets44100frames without selecting an onset from
new reference data. The mandatory353024 case is the original long-prefix
protocol, not an optional regression. No additional prefix or threshold search
follows these results.

For each P, create a new complete Float32 stereo input:

`P positivezero frames + exact original input frames[353024:639674]`.

The286650-frame suffix includes **all** old later events/material/tail; it is
not a100ms extraction. Total length is P+286650. Input construction must later
prove the suffix byte identity, positivezero prefix, exact rate/dtype/shape and
source hash. It has not been run here. The P=353024 file must be byte-identical
to the original complete input, including container-independent PCM words.

Preserve role-specific initial request objects, event objects, insertion/setter
order and values exactly. Change only each event frame by P−353024. The eleven
relative cuts are1,31,63,64,65,16317,40131,76293,124803,192717,229761.
Reference still receives its original nonempty0/1/2 objects, including constant
F0/C0 requests; desktop retains Output/Fatness/Color/Gain objects; native retains
its original four-value vectors. Do not replace no-op setters with empty events.
All256-aligned prefixes preserve live host128/subchunk64/global32 phase.

Two independent fresh repeatsA/B give16complete conditions per role. Use the
unchanged accepted H0 native predictor, actual unchanged FATSTACK and licensed
reference through their original public protocols. No H1 graph is built.

## Gates and scores fixed before acquisition

Root first approves the design, then separately freezes exact sources, copied
plans/input construction, lifecycle, interpreter/host/artifacts, raw scorer and
diagnostic rules. Freeze all new H0 predictions **before** fresh reference
audio. Every actual H0 complete Float32 word must equal its native prediction
before reference acquisition. The mandatory P=353024 H0 input/output must also
reconcile with the accepted old input/cache; failures stop this chain and remain
preserved without automatic retry or altered source.

Fresh reference repeats and their complete difference/word counts are required
for every prefix. Root must bind the inherited V19 reference-repeat criterion
explicitly in the execution freeze before outputs. A repeat/metadata/parity
failure blocks conditional inference, while all raw attempted recordings and
scores remain retained. Reacquired P=353024 reference is also compared with the
unchanged closed original reference as a repeat/provenance diagnostic; it never
overwrites the old recording.

The primary score compares each renderer's **new complete recording** with the
reference at that same P. Retain complete stereo, LEFT and RIGHT peak/RMS/word
scores and all prefix/startup/later/tail samples. There is no fitted gain,
normalization, output correction, resampling, delay or primary trimming.

An explicitly separate known-correspondence diagnostic may compare suffixes
at their construction-defined P indices, including fixed first100ms and the
source-identified live243 witness. This is not lag estimation and never shifts
a primary stream. Keep the whole suffix and its fixed partitions, both signs
and channels, and every score, not only the previously largest witness.
No new window, best prefix or error-selected coordinate may replace them.

## What it can distinguish

- A repeatable change across the fixed prefixes near the measured one-second
  lifetime would support a timeout/lifecycle-sensitive public response. It
  would not identify a private Gain variable or prove target-at-wake snapping.
- No such change in the passed-control comparisons would weaken this specific
  proposed timeout explanation; do not search a different reset delay to rescue it.
- Smooth changes confined to short prefixes can also reflect initial control
  settling. Prefix length changes the number of processed silent callbacks and
  setter/host evolution as well as elapsed samples. Those are explicit confounds.
- Silent-first prefixes contain no prior hot audio. They cannot alone prove
  that a previously active Gain stage timed out. The proper interpretation is
  cold versus silent-first lifecycle, with post-activity sleep requiring a
  separate pilot intervention.
- The common stereo audio-gate and earlier subfloor-witness constraints remain
  mandatory. A predominantlyRIGHT error does not establish independent gates.

## Optional prior-pilot pair: not admitted to the first cohort

Two fixed P=353024 conditions with a RIGHT-only pilot ending0.5s versus1.5s
before the unchanged live suffix would distinguish elapsed initialization from
post-activity silence **only after** pilot eligibility is independently fixed.
The control requests/cuts and later live bytes would remain identical. Do not
add these two conditions under the present source-only proposal.

The exact accepted `IdleGate` checks both input **and output** in <=64-frame
chunks; therefore the pilot input's last nonzero sample is not automatically
the start of its one-second quiet timer. Pilot filter tails can postpone sleep.
Also44.1k has a measured cold high-pass transient. V6's quiet RIGHT15Hz guard
is established at48/96k and does not certify a quiet44.1k Gain-waking pilot.
V5's louder continuous-channel controls establish cross-channel activity, but
do not supply a source-only residual bound for the proposed pilot gaps.

If Root later includes a pilot pair, the prospective preparation must specify
one literal admitted waveform, amplitude, duration and exact endpoints; use no
pilot-amplitude/decay grid. Before reference, frozen H0 traces/actual parity must
show the intended Gain-stage wake and independently report last-hot input and
output times, complete pilot peaks, and every residual until live. Public
pilot-only/matchedzero controls must separately constrain reference residuals;
an owned trace cannot certify a private reference gate. If the pilot cannot
be shown to provide the intended quiet/wake contrast, retain failure and stop
its interpretation. Do not declare0.5/1.5s “awake/asleep” from input gaps alone.

This measurement proposal selects no reset delay, cold/warm lookup, silent-only
table, Gain law, control-state implementation or production change. All later
execution remains Root-owned and separately authorized.
