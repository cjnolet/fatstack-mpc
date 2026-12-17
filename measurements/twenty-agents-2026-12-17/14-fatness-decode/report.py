from pathlib import Path
import json,sys,csv
import numpy as np
O=Path(__file__).resolve().parent
sys.path.insert(0,str(O.parent/'shared'))
import runner
res=json.loads((O/'RESULTS.json').read_text());rows=res['rows']; rec=json.loads((O/'RECORDS.json').read_text())
index=[]
for r,record in zip(rows,rec):
 i=r['index'];a=np.load(O/f'audio/H0/{i:03d}.npy');b=np.load(O/f'audio/H1/{i:03d}.npy')
 index.append({'index':i,'id':record['id'],'RECORDS_index':i,'H0':f'audio/H0/{i:03d}.npy','H1':f'audio/H1/{i:03d}.npy','shape':list(a.shape),'dtype':str(a.dtype),'H0_file_sha256':runner.sha(O/f'audio/H0/{i:03d}.npy'),'H1_file_sha256':runner.sha(O/f'audio/H1/{i:03d}.npy'),'H0_H1_exact':a.tobytes()==b.tobytes(),'H0_H1_peak_FS':float(np.max(abs(a.astype(float)-b.astype(float))))})
runner.dump(O/'ARRAY-INDEX.json',index)
frozen=json.loads((O/'FROZEN-BEFORE.json').read_text())['files'];changed=[p for p,h in frozen.items() if runner.sha(p)!=h]
runner.dump(O/'FINAL-FREEZE-AUDIT.json',{'changed_frozen_paths':changed,'explanation':'run2.log was opened empty before freeze and received the final runner summary after its post-render hash check. No source/input/reference/golden/parameter/protocol path changed.','candidate_or_data_changed':any(not p.endswith('/run2.log') for p in changed)})
targets=list(csv.DictReader((O/'TARGETS.csv').open()))
parts=['# Direct normalized Fatness decode: rejected\n',
'One frozen candidate replaces only the final Fatness decode with finite/clamped `getNormalised(1)`. The existing makeup/threshold equations, expression types, control timing, coefficients, audio and ranges are unchanged. No wholesale research H2 substitution or Gain changes were used.\n',
'Actual strict native compilation and complete raw stereo evaluation finished on all 141 known records. All 114 H0 outputs reproduce the current-main H1 goldens byte for byte. All outputs are finite. RMS improves on 7 records and regresses on 23; peak regresses on 1. Both models pass 49/141 complete records at 1e-6 FS. This fails the frozen every-record peak/RMS nonregression gate. No promotion or audible-similarity claim follows. These retained measurements are selection data, not independent validation.\n',
f'{sum(i["H0_H1_exact"] for i in index)}/141 candidate outputs are byte identical to H0; largest full candidate/H0 sample difference is {max(i["H0_H1_peak_FS"] for i in index):.17g} FS.\n',
'The reference inputs retain their public normalized requests and histories. Reference internal normalization is unknown. Our unchanged desktop bridge rounds JSON requests to float32, computes float FMA percent `100*n`, then SDK `set` divides by 100 in float. Consequently `getNormalised` means the stored normalized value, which can differ from the original host float: host .089000001549720764 stores .089000009000301361. Candidate decoding removes only the final SDK float percent reconstruction and double `*.01`. It does not remove incoming SDK normalization.\n',
'The exact native target ledger spans all 18 distinct float Fatness requests from initial controls and automation. Decoded double F changes at 15; maximum change is 2.8610229518832853e-8. Makeup target is unchanged at all 18; rounded threshold changes at 4. The table below lists those 4; TARGETS.csv retains every request, incoming percent, stored normalized value, old/new F, makeup, threshold and exact decimal differences. No target ledger is used as a correction table.\n',
'| Host float | Old F | New F | Old threshold | New threshold | Delta threshold |\n|---|---|---|---|---|---|']
for t in targets:
 if float(t['delta_threshold']):parts.append('| '+' | '.join(t[k] for k in ['host_float','old_F','new_F','old_threshold','new_threshold','delta_threshold'])+' |')
parts += ['\nEvery regression is listed below; RESULTS.json retains all 141 full stereo peak/RMS scores, pass/exact flags, raw hashes and nonregression verdicts. No primary normalization, fitting, alignment or trimming was used.\n','| Index / record | H0 RMS FS | H1 RMS FS | H0 peak FS | H1 peak FS | Pass H0/H1 |\n|---|---:|---:|---:|---:|---|']
for r in rows:
 if not r['nonregression']:
  a,b=[r['models'][k]['full'] for k in ['H0','H1']]
  parts.append(f'| {r["index"]}: {r["id"]} | {a["rms_FS"]:.17g} | {b["rms_FS"]:.17g} | {a["peak_FS"]:.17g} | {b["peak_FS"]:.17g} | {a["pass_1e_6"]}/{b["pass_1e_6"]} |')
parts += ['\n`H0.cpp`, `H1.cpp`, and `H1.patch` preserve the exact sources and patch. `PROTOCOL.json`, `RECORDS.json`, and `FROZEN-BEFORE.json` were frozen before compilation/audio; `BUILD.json` contains actual compiler commands and library hashes. `audio/H0` and `audio/H1` contain all 282 lossless complete float32 stereo arrays; `ARRAY-INDEX.json` maps each to RECORDS and hashes it. `run.py` reproduces one trial in a fresh owned folder using the shared runner. The runner verifies frozen hashes after all renders.\n',
'The first execution was interrupted by an overly short command timeout during pre-build hashing, before a freeze or audio existed. Its copied build skeleton is retained in `initial-interrupted-build`. The identical candidate then completed once. `run2.log` is the sole changed frozen path: initially empty when the pre-build inventory was taken, it received the final summary after the runner completed its post-render hash check. FINAL-FREEZE-AUDIT.json reports this explicitly; all frozen source, protocol, input, reference and golden hashes remain intact.\n',
'`targets.py` performs a supplemental native SDK/formula ledger after audio results were known; TARGETS-FROZEN-BEFORE.json freezes its source and exact compile command before target outputs. It neither modifies the tested candidate nor rerenders audio. Prior Gain mapping/FMA/inverse and v9 Gain audit work plus the current reference matching policy were reviewed; their range correction and normalization assumptions are distinct from this final Fatness decode test. No product, Git, device, installation or shared-source state was changed.\n']
(O/'REPORT.md').write_text('\n'.join(parts))
print(json.dumps({'regression_rows':sum(not r['nonregression'] for r in rows),'exact_candidate_baseline':sum(i['H0_H1_exact'] for i in index),'changed_freeze_paths':changed}))
