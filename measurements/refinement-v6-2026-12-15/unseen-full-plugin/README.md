# Frozen independent full-plugin validation of 0.2.6

The frozen candidate passes the predeclared new validation rule: mean complete
RMS error improves at all three rates and the overall worst sample error falls.
The actual 0.2.6 VST3 matches every corresponding locked native recording.

This remains an approximation to Sausage Fattener. Only **25/216 audio
comparisons** pass the 1e-6 maximum-sample tolerance, and 52 conditions regress in
either RMS or maximum error. The 96 kHz rate maximum increases slightly. No
fitting or model changes followed the freeze, and no result was removed.

## Main independent suite

Seed **2026121561** generates eight new stereo audio waveforms at each rate:
active broadband noise, synthetic program audio, quiet/loud logarithmic chirps,
transient trains, low-band/intermodulation tones, channel asymmetry and idle
reentry. Chirps extend from 17–31 Hz to .431–.475 times the sample rate.

Seven parameter plans include separate F0/C0/G0, Color .11/.27/.55/.88,
Gain ±7 dB and Fatness up to 100%. A combined plan changes controls at frames
1/31/63/64/65 and later odd offsets. The main suite uses 128-frame host blocks.
It contains **168 audio comparisons and 21 separate digital-silence controls**.

| Rate | Audio cases | Mean RMS before | Mean RMS after | Worst sample before | Worst sample after | 1e-6 passes after |
|---|---:|---:|---:|---:|---:|---:|
| 44,100 | 56 | .00326945608 | .000249786967 | 1.97710419 | .203382492 | 5 |
| 48,000 | 56 | .000322517010 | .000257143460 | .154253662 | .154151618 | 10 |
| 96,000 | 56 | .000901097438 | .000717678357 | .0813391209 | .0815478563 | 10 |
| All | 168 | .00149769017 | .000408202928 | 1.97710419 | .203382492 | 25 |

Main mean RMS falls **72.74%**. RMS improves in 153 cases and regresses in 15;
maximum error improves in 139 and regresses in 29. There are 32 unique
either-metric regressions. All 21 silence controls pass the tolerance; their
remaining raw error is the reference's approximately 1e-18 FS additive signal.

The separate F0/C0/G0 main group has eight audio files per rate. Its candidate
maximum is 6.747246e-5 FS at 44.1 kHz (4/8 tolerance passes), and
5.96046448e-8 FS at both 48 and 96 kHz (8/8 passes each). These are complete
recordings through the full processor, including startup and later stages.

## Reused odd-block conditions

The same new input files are also rendered through the combined-event plan at
63- and 65-frame blocks. These **48 audio comparisons plus six silence
controls reuse the main waveforms**; they are not another independent input
dataset.

| Rate | Audio cases | Mean RMS before | Mean RMS after | Worst sample before | Worst sample after |
|---|---:|---:|---:|---:|---:|
| 44,100 | 16 | .0201845176 | .000939610659 | 1.97710419 | .203382492 |
| 48,000 | 16 | .00100595188 | .000984817667 | .154253662 | .154151618 |
| 96,000 | 16 | .00229769922 | .00226363702 | .0813391209 | .0815478563 |
| All | 48 | .00782938958 | .00139602178 | 1.97710419 | .203382492 |

RMS improves in 42 cases and regresses in six; maximum error improves in 28 and
regresses in 20. No odd-block audio case passes 1e-6. All six silence controls
pass. Every metric includes the complete render without alignment, latency
compensation, startup removal, fitted level or output normalization.

## Frozen decision rule and retained regressions

Across main plus odd conditions there are **216 audio comparisons and 27
separate silence controls**, not 216 independent waveforms. Combined mean RMS
falls .00290473449 → .000627718229 FS, or 78.39%. Per-rate mean RMS changes are:

| Rate | Mean RMS before | Mean RMS after |
|---|---:|---:|
| 44,100 | .00702835864 | .000403081121 |
| 48,000 | .000474391424 | .000418848839 |
| 96,000 | .00121145339 | .00106122473 |

The overall maximum falls 1.97710419 → .203382492 FS. This satisfies the rule
recorded before any output: improve mean complete RMS at every adopted rate,
with no increase in the overall maximum. Main-only results independently
satisfy the same rule.

The rule does not require every case or every rate maximum to improve. There
are **21 RMS regressions, 49 maximum regressions and 52 unique either-metric
regressions**. All are retained in `RESULTS.json` and `strict-regressions.csv`.
The 96 kHz maximum rises .0813391209 → .0815478563 FS, about .257%. The largest
individual maximum increase is .000516772270 FS at 48 kHz on the loud chirp,
F19/C27/Gain+7. The largest RMS increase is .0000242492877 FS at 96 kHz on the
combined-event channel-asymmetry recording.

The earlier stricter gate remains failed: on the legacy data, the 48 kHz worst
error rose .0526686907 → .0533400178 FS and 30 strict case regressions remained.
Those facts were retained in the candidate's prevalidation lock. The present
criterion was declared before this independent suite; it does not turn the
older failed gate into a pass or establish sample accuracy.

## Source, actual artifacts and provenance

Candidate source SHA-256:
`c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167`.
Its processing source is identical to the independently measured HP pair with
own-wake clocks, parent `431d5f48…`; only version 205→206 and two explanatory
comment lines differ. The complete lineage diff is retained.

`FROZEN-BEFORE.json` pins source, inputs, plans, both compiled full processors,
copied host, reference binary and dependencies before any audio output.
`REFERENCE-PROVENANCE.json` and `NATIVE-PROVENANCE.json` retain every recording
hash. The actual signed 0.2.6 VST3 is also verified byte for byte against the
native candidate on all 243 fresh recordings and 616 legacy recordings. The
actual 0.2.5 VST3 matches all 243 baseline fresh recordings. All **1,102 actual
VST/native audio and raw-metric comparisons** pass; see `actual-vst/PROOF.json`.

Reproduction uses `tools/validate_unseen_full_plugin_v6.py` and
`tools/verify_actual_full_plugin_v6.py`. Generated WAVs, helper binaries, copied
host and local input symlinks remain local. Checkpoint scripts, source, plans,
hashes, metrics and documentation only. No product or device writes were made
by this validation work.
