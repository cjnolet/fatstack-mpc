# Standard-log whole-model trial: rejected

The frozen88-row partial numerical trial **fails:6 of9 declared gates pass**. H1 improves the targeted44.1k startup case and the F0 pulse cohort, but hot Gain means worsen at both rates, all three Color means worsen, and the temporal Fatness cohort worsens. Eight recordings exceed the allowed maximum-error increase. The candidate is rejected; no broader522-row run, fresh validation or promotion follows.

All79 H0goldens reproduce exactly and all176 outputs are finite. Complete raw tolerance passes remain **65/88**, with **17/88** whole-record word matches in both models. Mean recording RMS worsens from **1.7699848918329338e-6 to3.012743126760136e-6FS**, and worst maximum rises from.0005615353584289551 to.0005778074264526367FS. No complete pass is lost, which does not override the failed gates.

## Startup win and failures

The targeted confirmation/r44100/G4/full.wav improves complete maximum from6.192922592163086e-5 to5.078315734863281e-5FS and RMS from1.477993589259211e-6 to9.083957989638925e-7FS. Its held window is unchanged. It still fails the complete1e-6FS maximum criterion. This isolated startup win is not an accepted source change.

The hot Gain results retain both the F0 gains and F71 regressions:

|Hot condition|H0 RMS FS|H1 RMS FS|H0 maximum FS|H1 maximum FS|
|---|---:|---:|---:|---:|
|hot-events-48000/F0|1.41877375249e-05|8.36340627486e-06|7.36713409424e-05|6.78300857544e-05|
|hot-events-48000/F71|4.70940028612e-06|1.84588029336e-05|3.2365322113e-05|8.39233398438e-05|
|hot-events-96000/F0|1.42566940132e-05|1.17202961225e-05|7.31945037842e-05|6.86645507812e-05|
|hot-events-96000/F71|4.70350777805e-06|1.20601902525e-05|3.8206577301e-05|7.87973403931e-05|

Mean hot RMS worsens48k from9.448568905522482e-6 to1.3411104604239906e-5FS and96k from9.480100895620274e-6 to1.1890243187490446e-5FS. Both positive-Fatness hot rows regress materially despite the two F0 improvements.

All twelve RMS-regressed recordings are listed below. They also contain all maximum and word-count regressions. Values in tables are rounded; RESULTS.json and the independent audit retain full precision.

|Recording|H0 RMS FS|H1 RMS FS|H0 max FS|H1 max FS|Different reference words H0→H1|
|---|---:|---:|---:|---:|---:|
|gain-audit/hot-events-48000/F71/probe.wav|4.70940028612e-06|1.84588029336e-05|3.2365322113e-05|8.39233398438e-05|358994→363791|
|gain-audit/hot-events-96000/F71/probe.wav|4.70350777805e-06|1.20601902525e-05|3.8206577301e-05|7.87973403931e-05|708005→682806|
|temporal-null/F100/keyA|1.12526908726e-07|2.20320591192e-06|1.77621841431e-05|8.3863735199e-05|13893→287286|
|temporal-null/F100/keyB|1.13391376622e-07|2.0120517808e-06|1.79409980774e-05|8.89897346497e-05|20553→287854|
|temporal-null/F0_to100/keyA|1.12394092635e-07|2.16855256317e-06|1.77621841431e-05|8.3863735199e-05|10498→95281|
|temporal-null/F0_to100/keyB|1.13381136061e-07|2.00067559414e-06|1.79409980774e-05|8.89897346497e-05|15944→95854|
|color/legacy616/0060|6.38968515504e-06|2.90202764966e-05|0.000112652778625|0.000112652778625|142625→142957|
|color/legacy616/0180|1.1158253285e-05|2.4481120369e-05|0.000510811805725|0.000510811805725|225162→229766|
|color/legacy616/0320|6.58189140564e-06|2.8083084082e-05|0.000140607357025|0.000135481357574|154601→154948|
|color/legacy616/0330|1.07209596925e-05|2.47195667255e-05|0.000150144100189|0.000180840492249|245437→249615|
|color/legacy616/0410|7.81248966382e-06|2.50959097972e-05|0.000169694423676|0.000154443085194|308625→309172|
|color/legacy616/0420|6.69618583702e-05|7.06310164888e-05|0.000561535358429|0.000577807426453|498475→499140|

Counts across all88 recordings: **12 RMS regressions,8 maximum regressions and11 word-mismatch-count regressions**;11 RMS improvements and65 ties. All eight maximum regressions exceed H0+1e-6FS. Twelve recordings have at least one regression. No record or metric is removed.

The four temporal strong-key/Fatness-positive or Fatness-step records worsen from approximately1.12e-7 RMS to2.00–2.20e-6FS; their maxima grow from approximately1.78e-5 to8.39–8.90e-5FS. All six positive-Color static records worsen RMS, including cases whose maximum happens to improve. The three neutral Color controls are unchanged.

## Frozen cohort/rate checks

|Cohort|Rate|Records|H0 mean RMS FS|H1 mean RMS FS|At most H0+1e-8FS|
|---|---:|---:|---:|---:|---|
|color-legacy|44100|3|5.84963824905e-06|1.78341243909e-05|**Fail**|
|color-legacy|48000|3|5.76761703272e-06|1.76008836025e-05|**Fail**|
|color-legacy|96000|3|2.4924782678e-05|3.19089754286e-05|**Fail**|
|postwarm-identification|44100|4|9.92931668788e-07|5.99982662498e-07|Pass|
|postwarm-identification|48000|4|2.95078089404e-07|1.0063293018e-07|Pass|
|postwarm-identification|96000|4|2.97963211524e-07|9.7441817037e-08|Pass|
|v8-temporal-null|96000|9|5.01881682271e-08|9.31609538892e-07|**Fail**|
|v9-confirmation|44100|14|1.05631813381e-07|6.4946256931e-08|Pass|
|v9-confirmation|48000|14|4.5065015637e-13|4.5065015637e-13|Pass|
|v9-confirmation|96000|14|5.57078810086e-11|5.57078810086e-11|Pass|
|v9-gain-audit|48000|8|2.36214222638e-06|3.35277615106e-06|**Fail**|
|v9-gain-audit|96000|8|2.37002522391e-06|2.97256079687e-06|**Fail**|

Six of twelve cohort/rate cells fail: all three Color rates,96k temporal, and both Gain-audit rates. All three post-warm means improve; confirmation44.1k improves and confirmation48/96k is unchanged. These improvements do not excuse the failed cells.

|Declared partial gate|Pass|
|---|---|
|all79_H0_goldens_exact|Yes|
|all176_outputs_finite|Yes|
|ten_static_two_quiet_audit_exact_H0|Yes|
|all42_confirmation_held_windows_exact_H0|Yes|
|targeted_startup_max_RMS_strictly_improve|Yes|
|each_hot_rate_mean_RMS_strictly_improves|**No**|
|each_cohort_rate_mean_RMS_at_most_H0_plus_1e_minus8|**No**|
|no_individual_maximum_increase_above_1e_minus6|**No**|
|no_lost_complete_1e_minus6_pass|Yes|

The ten static and two quiet Gain-audit outputs remain byte-identical H0/H1. All42 confirmation held windows remain byte-identical. No criterion or source is revised after scores. These gates only governed eligibility for later broader/safety/fresh validation; even a pass would not have promoted the candidate.

## Single frozen source hypothesis

H0 is unchanged raw209/H2 source SHA-256094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b. H1 SHA-25659d4b525e85bd09a6b004c48faa52bd7303c69cc1546bef964eabd354dd5285a replaces only compressor fastpow(floatRatio,-.9f) with fatstackMath::exp2(-.9f*std::log2(floatRatio)). The float overload is used. The same clamped positive ratio and unity branch remain, with no rate exception. Private metadata209to210 is the only other delta.

FastApproxMath.h, the H2 Gain helper/bridge, audio rounding graph, detector, double envelope, threshold and every constant are unchanged. This is not a global logarithm/decibels/Gain change. There is no per-setting correction or lookup. The callsite introduces no allocation/buffer operation; CPU, real-time cost and cross-architecture behavior are unmeasured.

The original scalar near-full-closure gate remains failed:74 of1631 old failures close,1557 remain. Its post-primary reduction-distance diagnostic improved1428 points and regressed55, reducing dimensionless RMS distance by about40%. The later fixed-F0 all-float screen also motivated this partial test. Neither constitutes whole-model waveform validation or proof of proprietary implementation. The present broader waveform trial does not generalize those isolated gains.

## Freeze, outputs and independent audit

FROZEN-BEFORE-BUILD.json SHA-2568c5cfb11e577d6674a5f8b12507cafe29aae5e4cb5bdcb37e67c09bc0a21773b pinned282 dependencies before native compilation. The native-only candidate compiled successfully with an empty compiler log; no VST3 build was made. COMPILED-BEFORE-OUTPUT.json SHA-256bad72b1a651f3e51d729f068b43ed1d8580ffd7034b5dc4a002eda9064a853dd pinned the library before root authorized any model loading/audio.

The88 rows are67 frozen detector-study conditions, nine legacy Color controls and twelve post-warm identification conditions. All79 existing raw209/H2 native goldens reproduce exactly over92,210,670 channel words before candidate rendering. The nine Color H0 outputs were generated only after GO. Each model produces95,596,776 complete channel words. All reference recordings are reused; none is rerendered.

The independent read-only audit rehashes all282 frozen dependencies, both libraries, compile log and all176 outputs/raw hashes; rereads finite float32 stereo shapes/rates; recomputes all264 complete pairwise metric groups and42 held groups; checks all79 goldens; and independently reconstructs all12 cohort/rate cells, summaries, hot means, nine gates and every regression/list membership. Every published value matches exactly. H1 differs from H0 in3,794,111 words with largest mutual change.0001010894775390625FS.

|Artifact|SHA-256|
|---|---|
|RENDER-H0.json|c100072a76c0f1fbde478053618f6d8a752490509874529efcb085efda5f6120|
|RENDER-H1.json|d4e41dc25540d1f44fc6a493673e83b498f86f32dc1305e3c0d2b949e791fb75|
|RESULTS.json|b2d662cb38e20851a18e5e9022b6535128c3221975d20fca531974d5338d22f4|
|INDEPENDENT-AUDIT.json|bbf514a5ae9f5842a8c09f754a339dba3c92ac3c729b9348e09841ea4b4371bd|

audit.py is read-only with respect to the source, criteria, outputs and original results; it only creates the independent audit receipt. OUTPUTS-FROZEN.json and CHECKPOINT-MANIFEST.json close source/artifact/output provenance. Audio and the private library remain local; source/text/licenses/logs/receipts and every failure are selected for checkpointing.

No retune, follow-up candidate, new reference recording, broad safety/fresh validation, production edit, Git action, MPC operation or promotion occurs. Raw209/UI21 runtime and installed MPC work are untouched. The rejected candidate remains isolated evidence.
