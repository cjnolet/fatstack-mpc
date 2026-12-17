from pathlib import Path
import json,csv,gzip,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent;T=HERE/'trial'
r=json.loads((T/'RESULTS.json').read_text());p=json.loads((T/'PERCEPTUAL.json').read_text());records=json.loads((T/'RECORDS.json').read_text())
fields=['index','id','raw_nonregression','H0_rms_FS','H1_rms_FS','delta_rms_FS','H0_peak_FS','H1_peak_FS','delta_peak_FS','H0_loss_dB','H1_loss_dB','delta_loss_dB','delta_erb_p95_dB','delta_env_p95_dB','delta_ild_p95_dB','proxy_guard_failure']
allrows=[];ss=[0.,0.];total=0;mx=[0.,0.];payloads=[]
for row,pr,rec in zip(r['rows'],p['rows'],records):
 b,c=[row['models'][m]['full'] for m in ['H0','H1']];bf,cf=[pr['models'][m] for m in ['H0','H1']]
 out=[row['index'],row['id'],row['nonregression'],b['rms_FS'],c['rms_FS'],c['rms_FS']-b['rms_FS'],b['peak_FS'],c['peak_FS'],c['peak_FS']-b['peak_FS'],bf['loss_dB_heuristic'],cf['loss_dB_heuristic'],cf['loss_dB_heuristic']-bf['loss_dB_heuristic'],cf['erb_abs_dB']['p95']-bf['erb_abs_dB']['p95'],cf['envelope_abs_dB']['p95']-bf['envelope_abs_dB']['p95'],cf['ild_abs_dB']['p95']-bf['ild_abs_dB']['p95'],row['id'] in p['proxy_guard_failures']];allrows.append(out)
 for j,m in enumerate(['H0','H1']):
  path=T/'audio'/m/f"{row['index']:03d}.npy.gz"
  with gzip.open(path,'rb') as f:y=np.load(f,allow_pickle=False)
  assert np.isfinite(y).all()
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['models'][m]['raw_sha256']
  ss[j]+=row['models'][m]['full']['rms_FS']**2*y.size
  mx[j]=max(mx[j],row['models'][m]['full']['peak_FS'])
  payloads.append({'path':str(path.relative_to(HERE)),'raw_sha256':row['models'][m]['raw_sha256'],'shape':list(y.shape),'dtype':str(y.dtype)})
 total+=y.size
for name,rows in [('ALL-RECORDS.csv',allrows),('RAW-REGRESSIONS.csv',[a for a in allrows if a[5]>0 or a[8]>0]),('PROXY-GUARD-FAILURES.csv',[a for a in allrows if a[-1]])]:
 with (HERE/name).open('w') as f:w=csv.writer(f);w.writerow(fields);w.writerows(rows)
(HERE/'ARRAY-AUDIT.json').write_text(json.dumps({'all_318_arrays_reloaded_finite_hash_exact':True,'arrays':payloads},indent=2)+'\n')
freeze=json.loads((T/'FROZEN-BEFORE.json').read_text())
assert all(hashlib.sha256(Path(k).read_bytes()).hexdigest()==v for k,v in freeze['files'].items())
protocol=json.loads((T/'PROTOCOL.json').read_text())
assert hashlib.sha256((HERE/'run.py').read_bytes()).hexdigest()==protocol['outer_script_sha256']
rows=sorted(allrows,key=lambda a:a[5],reverse=True)
strong=next(x for x in allrows if x[1]=='v7/v7ref84/0944')
report=f'''# Float coefficient walk: rejected under perceptual reevaluation

One declared candidate was compiled with strict native flags and tested on all159 known selection/regression records. H0 reproduced all{r['baseline_goldens_exact']} current goldens exactly; H0/H1 were finite. Raw RMS improved23, regressed114 and tied22; peak regressed74. Existing1e-6 full-record passes remain53→53. Old strict result: REJECT_OR_NO_BENEFIT. No candidate was retuned.

The frozen shared screen also rejects it: active-record pooled heuristic loss {p['baseline_mean_loss_dB']:.12g}→{p['candidate_mean_loss_dB']:.12g}dB, with{len(p['proxy_guard_failures'])} per-record guard failures. The boolean material_improvement is true only because v7/v7ref84/0944 meets the alternative single-case spectral improvement criterion; the enormous pooled deterioration and guard failures defeat promotion. This is a proxy result, not a listening or inaudibility claim.

## Exact mechanism and historical scope

This deliberately reevaluates the V12 retained-double previous-target / five-independent-Float CURRENT family. Read-only historical source: FATSTACK-build/fatstack-mpc/measurements/refinement-v12-2026-12-16/color-state-law/PROPOSAL.md and REPORT.md. Its coefficient-only float(double(C)+D) graph already contradicted direct C1 loop feedthrough and was rejected; that failure stands. The authorized variant here explicitly rounds D to float before ordinary float addition, C += float(D). It is not claimed as a novel family or an exact historical replay. Earlier three-round tables/reports were reviewed as listed in PROTOCOL.json.

Every global32-frame boundary retains double previousTarget and computes unchanged double RBJ target plus double D=(newTarget-previousTarget)/32 for each of b0,b1,b2,a1,a2. No boundary reset of current. Each frame emits float current promoted to double, then advances C += float(D). First raw activation initializes each C=float(current RBJ target), sets previousTarget=target and D=0, following the baseline activation behavior. Target/control construction, global clock, silence progression, double DF1 Color audio, other stages, gain/compressor shortwake helpers, public parameters and wrapper remain baseline. No tables, physical fitting, outputgain, alignment, normalization or trimming were used.

## Complete raw and proxy evidence

Sample-weighted full-record RMS FS: H0 {np.sqrt(ss[0]/total):.17g}, H1 {np.sqrt(ss[1]/total):.17g}. Global raw peak error FS: H0 {mx[0]:.17g}, H1 {mx[1]:.17g}.

ALL-RECORDS.csv contains all159 raw/proxy deltas. RAW-REGRESSIONS.csv contains every record with RMS or peak worsening; PROXY-GUARD-FAILURES.csv contains all41 guard failures and their exact p95 deltas. trial/RESULTS.json and trial/PERCEPTUAL.json retain complete metrics, all failures, descriptive spectral residual and inactive-band results. Most severe RMS regression: {rows[0][1]}, {rows[0][3]:.12g}→{rows[0][4]:.12g}FS (delta{rows[0][5]:.12g}).

run.py constructs exactly one graph. trial/H0.cpp, H1.cpp and H1.patch retain complete source and patch; BUILD.json records actual strict compile commands/library hashes and build/H*/compile.log preserves compiler output. FROZEN-BEFORE.json binds protocol, source, reference/input/goldens and dependencies before build/output; PROTOCOL.json additionally pins run.py, shared/perceptual.py and the prospective perceptual protocol. All hashes rechecked unchanged after execution. No source, fitting or threshold selection occurred after output.

trial/RECORDS.json maps all159 cases to original input/reference/goldens. All318 full stereo float32 outputs are retained as audio/H0/000.npy.gz through158.npy.gz and H1 counterparts under trial; gzip is lossless, content-addressed blobs are hardlinked by runner_store. ARRAY-AUDIT.json records a complete reload of all318 arrays, finite checks and original raw-hash matches. The complete raw audio was never normalized, aligned or trimmed.

These records are known selection data, not genuine fresh validation. No new reference capture, human ABX, wrapper/MPC or CPU validation was performed because this candidate fails the exploratory screen. Product adoption is unsupported; no Git, product, SDK, shared source or device changes were made.
'''
(HERE/'REPORT.md').write_text(report)
print(json.dumps({'baseline_goldens_exact':r['baseline_goldens_exact'],'raw_pooled_RMS':[np.sqrt(s/total) for s in ss],'raw_global_peaks':mx,'worst_rms':rows[0],'arrays':len(payloads)},indent=2))
