#18 short-initial-idle exact replay backport

Frozen scalar source709dc0e8aef099b9bc5bd0df795e02548b32c4acbebcbb6b17f9b1b11b74e746 produces a large fresh short-wake improvement, but is NOT ready for promotion: scalar replay misses7/25 prospective native CPU conditions. No product/Git/device writes.

Current main rawbebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd retained. The isolated patch replays Gain from0 and makeup/threshold from1 for each stage's own preceding quiet count, using the current exact target, only on asleep→awake with quiet<rate. Accepted>=rate target seed remains unchanged. Replay occurs before ordinary current-chunk smoother steps. Original scalar Float FMA+stagnation rule, no cap, approximation or table. Signed-zero word absorption checked only after one real step. No live-history reuse shortcut: current-target replay directly establishes required state even if earlier targets changed; own per-stage quiet counts are captured before begin resets them.

Read PROOF.md and later helper implementation/receipts in existing cpu-optimization research before choosing the scalar reference. Optimizing an existing helper alone would not cause this behavioral correction.

## Existing complete raw audio

trial/:165 records(shared141 including114main golden anchors plus24 physically compatible v21prefix/factorial). H0 exactly reproduces all114 cached current-main anchors.13 RMS improvements,0 RMS/peak regressions,67→67 numeric1e-6 passes; no peak improvements. Changes are small and do not demonstrate audible equivalence.

validation/:558 additional compatible known930 records, frozen same source. All complete H0/H1 outputs identical;0 regressions,77→77 passes. These are existing research data, not unseen validation. Excluded entire records containing any physical Gain outside±24dB; mapped old±36 normalized controls to identical physical Gain in main±24, never clipped. All sources/inputs/references frozen before outputs, complete stereo arrays in audio/H0 and audio/H1 with RECORDS.json index mapping. No fit, alignment, normalization, or trimming. All failures and every metric remain in RESULTS.json. Broader run decision REJECT_OR_NO_BENEFIT means no change on that cohort, not an audio regression.

## Fresh blackbox validation

Fresh seeded waveforms generated with202612171818+rate;18 conditions across44.1/48/96k, zero prefixes256/8192, Fatness0→50 one frame before onset /0→100 sixty-five frames before onset, Color0/Gain0. Six continuous negative controls. Model source unchanged. All36native predictions hash-locked before first licensed reference capture. All12short-wake targets improve BOTH fullraw peak/RMS by>99.98%; all18nonregress; all6continuous native controls bitwise equal. Numeric1e-6passes3→4;11/12short-wake outputs still exceed1e-6, so no complete matching claim. Raw reference/native WAV and manifests retained. No proprietary inspection.

|Condition|H0 peak FS|H1 peak FS|H0 RMS FS|H1 RMS FS|
|---|---:|---:|---:|---:|
|r44100/p256/F50_before1/expired_wake|0.517816275|3.51071358e-05|0.0217635099|1.57658306e-06|
|r44100/p256/F100_before65/expired_wake|0.689707607|6.6280365e-05|0.023029702|3.62130289e-06|
|r44100/p8192/F50_before1/expired_wake|0.841992542|1.32918358e-05|0.0380286331|4.61979754e-07|
|r44100/p8192/F100_before65/expired_wake|0.95796876|2.02655792e-05|0.0664400322|1.70949909e-06|
|r48000/p256/F50_before1/expired_wake|0.203453422|1.32918358e-05|0.0156286062|3.05586604e-07|
|r48000/p256/F100_before65/expired_wake|0.519952714|4.51803207e-05|0.0256439894|2.92787768e-06|
|r48000/p8192/F50_before1/expired_wake|0.514366575|1.1920929e-07|0.0227644828|1.23013177e-08|
|r48000/p8192/F100_before65/expired_wake|0.959266707|1.9967556e-05|0.0905046278|2.0130608e-06|
|r96000/p256/F50_before1/expired_wake|0.096744597|1.23381615e-05|0.00772379347|3.5256808e-07|
|r96000/p256/F100_before65/expired_wake|0.256462604|4.77433205e-05|0.014527658|2.76500233e-06|
|r96000/p8192/F50_before1/expired_wake|0.857598409|8.63671303e-05|0.0546642752|1.17707563e-06|
|r96000/p8192/F100_before65/expired_wake|0.96615052|0.000183939934|0.0870213406|2.59260016e-06|

See AUDIT.json for correction of inherited metadata count labels (36native outputs/18cases, not24) and the imported helper provenance limit: custom protocol, model/libraries/inputs/records were prospectively hashed; the reused existing helper script was snapshot-hashed afterward. This limits strict prospective software provenance; no posthoc hash is represented as prospective. Fresh role label expired_wake is inherited naming only: actual prefixes are short256/8192.

## CPU diagnostic and rejection of scalar deployment

cpu/:prospectively frozen25configurations(rate44.1/48/96/192/384k × prefixes.005/.02/.08/.25/.75s rounded down to32),7repeats alternating H0/H1. InitialF0/G0→F100/G+12 immediately before first hot32frame callback; only process callback timed. All350timings and corresponding32×2native outputs retained in RESULTS.json/audio.npy indexed by runs.7candidate configurations exceed nominal deadline:192k prefixes15360/48000/144000 and384k prefixes7680/30720/96000/288000. Worst384k/.75s415792ns vs83333ns deadline (~4.99×). No trimming/outlier removal. No MPC hardware or wrapper performance claim. Native44.1/48/96k sampled pass is finite diagnostic evidence only. Scalar deployment rejected despite audio success.

## Reproduction

Use focus-dynamics-mpc/.venv/bin/python. run.py executes frozen source construction + strict165panel (requires fresh output directory); validate.py evaluates558existing records. fresh.py prepare,predict,reference,evaluate creates and locks new18panel; external reference CLI commands/renderer/plugin hashes retained. cpu.py builds diagnostic from exact source and retains every capture. Existing frozen directories deliberately refuse overwrite. BUILD.json retains exact clang commands and library hashes; H1.patch is the reproducible isolated main patch. No retuning after any result.


## One separately frozen optimized successor

Source b4d445f0ad14c8c982cc4d61ef1764de72bedc1aab365863976683f1581933d3 in optimized/candidate.cpp retains exactly the709d behavior. It replaces only scalar replay implementation with existing general IntegerReplay.h + DistanceReplay.h (inlined verbatim excluding include guards/includes). These established finite binary32 lattice/run skips retain scalar fallback and exact target words; no approximation, cap or audio-specific adjustment. No new helper design or retuning.

20,000 deterministic construction cases passed exact scalar/helper word comparison, including signed-zero targets, zero/one/long counts, Gain/makeup/threshold target domains and raw/wrapper-like rates8k–3.072MHz. Existing checker benchmark section was removed so audio parity preceded timing. Source/checker/header hashes and exact compiler command are in CONSTRUCTION-FROZEN.json; full construction.log retained. Before any successor CPU timing, all165initial full recordings plus all18fresh full recordings exactly matched scalar words (PARITY-BEFORE-TIMING.json). Therefore fresh scalar numeric outcomes and failures carry unchanged. Broader558were not re-rendered for successor; that remains an explicit scope limit.

Same prospective25condition CPU diagnostic improved deadline misses7→3. Remaining failures:384k prefixes30720/96000/288000, maxima116416/119500/117208ns versus83333ns deadline. Every350callback output array is wordexact to corresponding scalar CPU array, including late Gain+12 and high rates not in fresh reference panel. All timings retained. This general integer/distance optimization does not meet the declared full supported-rate timing gate. No additional successors attempted. No candidate approved for promotion or claimed safe on hardware.

optimized.py reproduces this one successor and its construction+183complete-record parity checks; optimized/cpu.py refuses timing unless the stored parity gate is true. optimized/trial/H1.patch reproduces main→optimized source; scalar patch remains trial/H1.patch. optimized/SUMMARY.json records combined results. Scalar709d and successorb4d4 source, predictions, failures and gates remain separate and unchanged.


## Final separately authorized bundle/paired successor

This later bounded followup supersedes the b4 checkpoint's stopping statement without altering either earlier failure set. Final third source c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6 is in final-bundle/candidate.cpp. Existing BatchReplay/BundleReplay plus existing hybrid replayPair/certificate were copied verbatim and inlined alongside Integer/Distance. No other audio arithmetic changed. At Gain's actual shortwake it optionally computes a local bundle partial only if compressor independently remains asleep with the same captured prior quiet count. The cached compressor partial is consumed only inside compressor's own actual asleep→awake, nonexpired branch with equal captured counts and consumed<=quiet. Unequal histories use existing paired compressor replay for its own count; no wake discards local partial at chunk end. No cache survives a chunk/target change. No per-rate/prefix switches, tolerance fallback, approximations or caps.

Final source/protocol/helpers/checker/execution-helper snapshots were hash-frozen before successful construction/audio/timing. First construction compile failed because FastApproxMath.h search path was omitted; its log is retained as construction-compile-attempt1.log. A separately prospectively frozen continuation added only the previously frozen header directory to compiler include flags; source and hypothesis unchanged. Compiler-correction manifest preserves that sequence. Original frozen cpu.py needed stronger execution ordering: independent review14 requested all350callback arrays be checked before deadline statistics. cpu_checked.py was separately hash-frozen before any final-successor timing and actually enforces this ordering. Earlier cpu.py remains unchanged. This closes the final-successor helper-snapshot gap; the earlier fresh helper provenance limitation remains stated above.

Construction passed8000random bundle+pair cases and32000own-counter compositions: signedzero/nondefaulttargets, zero/short/longsteps, equal/unequal/zero compressor quiet, absent partial. This tests exact composition and guards; it does not independently instrument every end-to-end discard/later-target lifecycle. Full741recordings(165initial+18fresh+558broad) then matched scalar words exactly BEFORE timing. Every fullraw reference metric was recomputed for final source and retained in final-bundle/FULLRAW-RESULTS.json; all741nonregress,25RMS improvements,12peak improvements,147→148passes at1e-6. Source index mapping for165 is trial/RECORDS.json; final fresh18/broad558 arrays use corresponding earlier fresh/validation RECORDS.json indices; PARITY-BEFORE-TIMING.json records every mapping and word gate. All native arrays retained.

Final directprocess B32 CPU diagnostic passed25/25sampled nominal deadline conditions,7repeats each, with all350callback arrays exact to scalar BEFORE any deadline metrics. Failures remain7/25for scalar709d and3/25for b4; none discarded. Final384k maxima: prefix30720=81500ns,96000=69292ns,288000=77625ns versus83333ns deadline. Minimum observed margin2.2% is slim and establishes no scheduling robustness. No half-headroom gate was declared or claimed. This is native directprocess timing only, not actual SDK ABI/wrapper/MPC hardware safety. All timings/outputs remain in final-bundle/cpu/. The parent delegated separate actual-native-plugin followup to agent17; that work is outside this report. No fourth candidate attempted, no product/Git/device writes, no promotion here.

Reproduce final source/gates using final_bundle.py followed by final_bundle_resume.py in a fresh output directory (the first compile intentionally demonstrates retained missing include path), then final-bundle/prepare_cpu_checked.py and cpu_checked.py. All compiler commands, source/helper hashes, correction/provenance manifests and final summaries retained. Independent source/protocol review is owned by agent14 and linked by coordinator.


## Same-source actual SDK ABI measurement followup

The separately authorized measurement-only final-bundle/abi-cpu followup used the SAME finalc655source and mainbebede H0 through actual SDK VST2 ABI processReplacing. One prospectively frozen25condition×7pairedrepetition run; no graph/compiler/instruction changes or retries. All350full32×2timed arrays exactly contained corresponding scalarCPUcaptures BEFORE interpreting ANY deadline statistics. All finite, zero declaredlatency, actualSDK entry/layout and parameterreadbacks passed. Candidate25/25nominaldeadlineconditions passed, with0baseline/candidate callbackdeadlinefailures;384k maxfirsthot costs5709/18000/65375/65542/65417ns vs83333ns. Minimum sampled margin21.34960%. No half-headroom gate declared.

All350rawobservations, completecallbackoutputs/indexmapping, source/SDK/harness/compiler/protocol hashes and exactbuildcommands retained; see abi-cpu/REPORT.md, CAPTURES.json, PARITY-BEFORE-METRICS.json and RESULTS.json. Earlier directprocess2.2%margin and709d7/b4d3failures remain unchanged. This passes only a bounded native actualrawSDKABI screen, not JUCE/oversampling/MPC hardware or exhaustive realtime safety. No promotion or device/product/Git writes. No fourthgraph.
