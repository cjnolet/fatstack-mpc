from pathlib import Path
import json,hashlib,shutil
O=Path(__file__).resolve().parent
load=lambda p:json.loads((O/p).read_text())
f=load('fresh/RESULTS.json');t=load('trial/RESULTS.json');v=load('validation/RESULTS.json');c=load('cpu/RESULTS.json')
helper=O.parents[1]/'fatstack-parallel-round2-20261217/sample-rates/minimal-wake-fresh/run.py';shutil.copyfile(helper,O/'fresh/HELPER-SNAPSHOT.py')
audit={'fresh_records':len(f['rows']),'native_predictions':len(load('fresh/PREDICTIONS-BEFORE-REFERENCE.json')['files']),'continuous_controls':6,'correction':'Historical helper metadata keys all24_predictions_finite/all24_outputs_finite are inherited labels; actual count is36 native predictions for18 cases, not24. All hashes/records retained. expired_wake is inherited role label for genuinely short256/8192 prefixes.','helper_snapshot_sha256':hashlib.sha256(helper.read_bytes()).hexdigest(),'provenance_limit':'Imported existing helper script was not itself hashed in prospective FROZEN-BEFORE; native model, headers, bridge, libraries, custom protocol/input generator, inputs and records were frozen before predictions and blackbox. Snapshot now retained; no posthoc claim that helper hash was prospective.','fresh_passes':{k:sum(r['metrics'][k]['pass_1e_6'] for r in f['rows']) for k in ['H0','H1']}}
(O/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
rows=[]
for r in f['rows']:
 if r['record']['role']=='continuous':continue
 a,b=r['metrics']['H0'],r['metrics']['H1'];rows.append(f"|{r['record']['id']}|{a['max_FS']:.9g}|{b['max_FS']:.9g}|{a['rms_FS']:.9g}|{b['rms_FS']:.9g}|")
report='''#18 short-initial-idle exact replay backport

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
'''+ '\n'.join(rows)+'''

See AUDIT.json for correction of inherited metadata count labels (36native outputs/18cases, not24) and the imported helper provenance limit: custom protocol, model/libraries/inputs/records were prospectively hashed; the reused existing helper script was snapshot-hashed afterward. This limits strict prospective software provenance; no posthoc hash is represented as prospective. Fresh role label expired_wake is inherited naming only: actual prefixes are short256/8192.

## CPU diagnostic and rejection of scalar deployment

cpu/:prospectively frozen25configurations(rate44.1/48/96/192/384k × prefixes.005/.02/.08/.25/.75s rounded down to32),7repeats alternating H0/H1. InitialF0/G0→F100/G+12 immediately before first hot32frame callback; only process callback timed. All350timings and corresponding32×2native outputs retained in RESULTS.json/audio.npy indexed by runs.7candidate configurations exceed nominal deadline:192k prefixes15360/48000/144000 and384k prefixes7680/30720/96000/288000. Worst384k/.75s415792ns vs83333ns deadline (~4.99×). No trimming/outlier removal. No MPC hardware or wrapper performance claim. Native44.1/48/96k sampled pass is finite diagnostic evidence only. Scalar deployment rejected despite audio success.

## Reproduction

Use focus-dynamics-mpc/.venv/bin/python. run.py executes frozen source construction + strict165panel (requires fresh output directory); validate.py evaluates558existing records. fresh.py prepare,predict,reference,evaluate creates and locks new18panel; external reference CLI commands/renderer/plugin hashes retained. cpu.py builds diagnostic from exact source and retains every capture. Existing frozen directories deliberately refuse overwrite. BUILD.json retains exact clang commands and library hashes; H1.patch is the reproducible isolated main patch. No retuning after any result.
'''
(O/'REPORT.md').write_text(report)
