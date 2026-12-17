from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner_store as r
base=(ROOT.parent/'shared/baseline.cpp').read_text()
candidate=base.replace('envelope = 0; thresholdState = 1.f;','envelope = 0; releaseEnvelope = 0; thresholdState = 1.f;').replace('const double ratio=envelope/(p[n].threshold*detectorNormalization);','releaseEnvelope = envelope>=releaseEnvelope ? envelope : releaseEnvelope+release*(envelope-releaseEnvelope);\n                const double ratio=releaseEnvelope/(p[n].threshold*detectorNormalization);').replace('release = .001, envelope = 0;','release = .001, envelope = 0, releaseEnvelope = 0;')
assert candidate!=base and candidate.count('releaseEnvelope')==7
protocol={'mechanism':'Two cascaded amplitude-domain detector envelopes. First uses original asymmetric attack/release on linked stereo peak; second instant attack if first>=second, otherwise original release. Ratio uses second. Both initialize zero. All other DSP/control/gates/helpers unchanged.', 'fit':'None; one fixed candidate, no tuning.', 'prior_scope':'Round1/2 tables have no cascade amplitude release test. Older model-v2 iteration2 tools/research_model_refine_v2.py modes 1-4 test symmetric energy integration before squared or amplitude detector, squared envelope plus smoothed gain, or smoothed level-dependent gain. Those fitted warm Python families are related but not this fixed two-stage amplitude detector with instantaneous second attack and original second release.', 'data':'Known shared159 selection/regression; no fresh reference acquisitions or independent validation.', 'strict':'Every full raw stereo RMS and peak error must not increase; all finite; all 159 H0 goldens exact; no lost 1e-6 peak pass; at least one RMS improvement.', 'engineering':'All finite and H0 exact; no lost 1e-6 pass; every RMS/peak error increase <=1e-6FS; at least one nonsilent record with H0 RMS>1e-5FS improves BOTH RMS and peak by >=1%.', 'negative_controls':'Exact silence records must have byte-identical H0/H1 raw audio. No exact non-silent control subspace claimed.', 'preserved':'17 parameters, IDs/ranges/UI/presets/default1x/wrapper32 latency; original fixed44100 timing basis, stereo linking, threshold, makeup, limiter, idle gates, initial-short-wake and long-idle helpers.'}
(ROOT/'CANDIDATE.cpp').write_text(candidate)
(ROOT/'PROTOCOL.json').write_text(json.dumps(protocol,indent=2)+'\n')
files=[Path(__file__).resolve(),ROOT/'CANDIDATE.cpp',ROOT/'PROTOCOL.json']
(ROOT/'OUTER-FROZEN-BEFORE.json').write_text(json.dumps({'before_candidate_execution':True,'files':{str(p):r.sha(p) for p in files}},indent=2)+'\n')
result=r.trial(ROOT/'trial',candidate,protocol)
rows=result['rows']
fail=[];eng=[];meaningful=[];controls=[]
for row in rows:
 b,c=[row['models'][k]['full'] for k in ('H0','H1')]
 d={key:c[key]-b[key] for key in ('rms_FS','peak_FS')}
 if not row['nonregression']:fail.append({'index':row['index'],'id':row['id'],'H0':b,'H1':c,'increase':d})
 if max(d.values())>1e-6 or b['pass_1e_6'] and not c['pass_1e_6']:eng.append({'index':row['index'],'id':row['id'],'increase':d})
 if not row['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(row['id'])
 if row['silence'] and row['models']['H0']['raw_sha256']!=row['models']['H1']['raw_sha256']:controls.append(row['id'])
screen={'strict_pass':not fail and any(row['models']['H1']['full']['rms_FS']<row['models']['H0']['full']['rms_FS'] for row in rows),'engineering_pass':not eng and bool(meaningful) and not controls,'all_finite':result['all_finite'],'baseline_goldens_exact':result['baseline_goldens_exact'],'strict_failed_records':len(fail),'engineering_failed_records':len(eng),'meaningful_both_1pct':meaningful,'silence_control_failures':controls,'max_rms_increase':max(v['models']['H1']['full']['rms_FS']-v['models']['H0']['full']['rms_FS'] for v in rows),'max_peak_increase':max(v['models']['H1']['full']['peak_FS']-v['models']['H0']['full']['peak_FS'] for v in rows)}
r.dump(ROOT/'SCREENS.json',screen);r.dump(ROOT/'ALL-STRICT-FAILURES.json',fail);r.dump(ROOT/'ALL-ENGINEERING-FAILURES.json',eng)
for p,h in json.loads((ROOT/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items():assert r.sha(p)==h
print(json.dumps(screen),flush=True)
