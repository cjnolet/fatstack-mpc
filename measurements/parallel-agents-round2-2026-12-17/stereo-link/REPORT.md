# Stereo envelope linking topology experiment

**Rejected.** Moving stereo linking after two independent envelope followers sharply worsens the existing stereo reference comparisons. The current single envelope of the instantaneous channel maximum is strongly supported over this particular alternative on these recordings. No production source, frozen prior result, installed plugin or device changed.

## Tested topology and prior review

H0 is accepted sonic H2 source `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6` at checkpoint `477e169d`. H1 replaces the one envelope of `max(abs(left),abs(right))` with two identically configured independent channel envelopes and takes their maximum for the same shared stereo gain reduction. Its two detector states reset to zero alongside the original state. Attack, release, timing, threshold, power approximation, makeup, channel audio multiplication, limiter and controls remain inherited.

This is one conventional general linked-compressor topology without fitted constants, per-setting tables or residual corrections. A bounded source/report search of tools and V8/V10/V11 found no exact prior test of it; earlier squared-power, gain-domain, detector-rounding and threshold-reciprocal studies differ. That search is not a claim that every historical implementation was exhaustively searched.

`PROTOCOL.json`, private sources, the complete `H1.patch` and all selected source/input/reference/cache hashes were frozen before compilation or new output. Shared repositories and data are read-only. No reserved data or new reference capture was used.

## Full raw stereo results

The 163 retained records include 145 audio conditions and 18 silence controls. The first107 are the established V8/V11/V7 panel with native H2 caches. The additional56 legacy records retain unequal stereo transients, cross-channel-keyed release and synthetic drum/bass inputs at selected static settings across44.1/48/96kHz. Every original stereo frame, prefix, event and tail enters the score. Gain values originating in the old ±24dB range are adapted to the H2 ±36dB interface at matched physical dB, preserving float encoding effects.

All107 newly rendered H0 outputs reproduce prior native H2 cache words exactly. All candidate outputs are finite. The candidate has **88 full RMS regressions,76 full peak regressions and zero full RMS improvements**. No1e-6 full-peak pass is lost, but all broad worst-error values worsen. Pass-count preservation alone does not pass the frozen strict nonregression rule.

| Existing cohort/rate | Audio records | H0 mean RMS FS | H1 mean RMS FS | H0 worst peak FS | H1 worst peak FS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Legacy stereo44.1k |20|5.22819e-6|.0111287|.000809193|.280112|
| Legacy stereo48k |18|5.58879e-6|.0102007|.000430077|.281439|
| Legacy stereo96k |18|2.77573e-5|.00820115|.00141090|.270297|
| V7 broad44.1k |22|.00126242|.0113866|.0485513|.205787|
| V7 broad48k |22|.000877357|.00953050|.0475592|.229677|
| V7 broad96k |22|.00471081|.0126138|.207319|.232299|
| V8 C0 dynamics96k |14|2.27074e-7|3.39078e-7|1.77622e-5|1.77622e-5|
| V11 single-key/mantissa96k |9|4.35511e-8|4.35511e-8|3.02494e-6|3.02494e-6|

All nine V11 dominant-one-key candidate outputs remain word-identical to H0, while the alternating/mixed stereo recordings strongly discriminate this topology. These are conditional finite behavioral observations, not inspection of private reference detector states or proof of a unique internal implementation.

Complete per-record errors, exact counts, output hashes and regressions are in `RESULTS.json` and `SUMMARY.json`. No gain fitting, output normalization, alignment, delay compensation or trimming is applied. The panel is known selection/regression material, not independent fresh validation or a listening study.

## Reproduction and evidence

Use `/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python run.py run` from this folder. `run.py prepare` freezes a new empty experiment folder and intentionally refuses to overwrite an existing freeze. Private source/bridge, compiler commands/libraries and logs remain in `H0/` and `H1/`. Full outputs are `native/{zero_based_record_index:03d}-{H0|H1}.npy`, matching `RECORDS.json` order.

`audit.py` reloads all326 saved outputs independently of the renderer's metric function and verifies complete RMS/max, raw hashes and every frozen dependency. All checks pass; `NUMERIC-RECHECK.json` retains the receipt. `MANIFEST.json` binds the final source/text evidence.

The initial outer shell budget was one second and interrupted preparation while hashing dependencies, before `FROZEN-BEFORE.json`, compilation or native output existed. The identical preparation and runtime commands then completed under a20-second budget. No model, control, input, scoring rule or arithmetic adjustment followed numerical results.
