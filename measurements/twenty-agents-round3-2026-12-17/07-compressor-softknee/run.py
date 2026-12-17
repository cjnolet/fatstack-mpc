from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner_store as runner
base=(ROOT.parent/'shared'/'baseline.cpp').read_text()
old='''                const double reduction=activated && ratio>1
                    ?fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f):1;'''
new='''                // Fixed conventional 6 dB symmetric compressor knee around ratio 1.
                double reduction=1;
                if(activated && ratio>0) {
                    const double levelDb=20.0*std::log10(ratio);
                    if(levelDb>=3.0)
                        reduction=fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f);
                    else if(levelDb>-3.0) {
                        const double reductionDb=-.9*(levelDb+3.0)*(levelDb+3.0)/12.0;
                        reduction=std::pow(10.0,reductionDb/20.0);
                    }
                }'''
assert base.count(old)==1
candidate=base.replace(old,new)
protocol={'experiment':'07-compressor-softknee','hypothesis':'Fixed standard symmetric 6 dB quadratic compressor knee centered on ratio 1, slope -.9 above threshold','formula':'levelDB=20*std::log10(ratio); inactive or levelDB<=-3 -> 1; levelDB>=3 -> unchanged public Float pow(ratio,-.9f); otherwise reductionDB=-.9*(levelDB+3)^2/12; reduction=std::pow(10.0,reductionDB/20.0)','prior_scope':'Earlier round1 float compressor and round2 normalized/power/log envelopes altered arithmetic or envelope state. Round2 rational knee was a limiter tanh approximation, not compressor knee. Historical bounded soft-knee textual search found no exact duplicate; prior standard-log compressor retained hard threshold and changed gain approximation.','fixed':'Detector envelope, attack/release, makeup, threshold controls, time, startup/idle helpers, all gates, limiter and remaining source unchanged. No fit or output normalization.','strict_gate':'All159 H0 goldens exact, finite, no lost1e-6FS pass, every-record RMS and peak nonregression with at least one RMS improvement.','engineering_gate':'Finite,159 H0 exact,no lost1e-6FS pass, all RMS and peak error increases <=1e-6 FS; at least one nonsilent record with H0 RMS>1e-5 FS improves BOTH RMS and peak >=1%.','negative_controls':'Entirely silent input records H0/H1 word exact. No claim that all low-level records avoid knee.','data':'Known shared159 selection/regression; full raw stereo including startup, silence, automation and tails. No alignment, gain fitting, trimming, or held-out validation claim.','outer_script_sha256':runner.sha(__file__)}
(ROOT/'CANDIDATE.cpp').write_text(candidate)
runner.dump(ROOT/'PROTOCOL.json',protocol)
runner.dump(ROOT/'OUTER-FROZEN-BEFORE.json',{'before_candidate_execution':True,'files':{str(p):runner.sha(p) for p in [Path(__file__),ROOT/'CANDIDATE.cpp',ROOT/'PROTOCOL.json']}})
result=runner.trial(ROOT/'trial',candidate,protocol)
rows=result['rows']; failures=[]; meaningful=[]; engineering_bad=[]; lost=[]; controls=[]
for row in rows:
 b,c=[row['models'][k]['full'] for k in ['H0','H1']]
 if not row['nonregression']:failures.append(row)
 if b['pass_1e_6'] and not c['pass_1e_6']:lost.append(row['id'])
 if c['rms_FS']-b['rms_FS']>1e-6 or c['peak_FS']-b['peak_FS']>1e-6:engineering_bad.append(row)
 if not row['silence'] and b['rms_FS']>1e-5 and c['rms_FS']<=.99*b['rms_FS'] and c['peak_FS']<=.99*b['peak_FS']:meaningful.append(row['id'])
 if row['silence']:controls.append({'index':row['index'],'id':row['id'],'exact':row['models']['H0']['raw_sha256']==row['models']['H1']['raw_sha256']})
engineering={'pass':result['all_finite'] and result['baseline_goldens_exact']==159 and not lost and not engineering_bad and bool(meaningful) and all(r['exact'] for r in controls),'error_increase_failures':engineering_bad,'meaningful_joint_improvements':meaningful,'silent_controls':controls,'lost_passes':lost,'max_rms_increase':max(r['models']['H1']['full']['rms_FS']-r['models']['H0']['full']['rms_FS'] for r in rows),'max_peak_increase':max(r['models']['H1']['full']['peak_FS']-r['models']['H0']['full']['peak_FS'] for r in rows)}
runner.dump(ROOT/'FAILURES.json',{'strict_failures':failures,'lost_passes':lost})
runner.dump(ROOT/'ENGINEERING.json',engineering)
for p,h in json.loads((ROOT/'OUTER-FROZEN-BEFORE.json').read_text())['files'].items():assert runner.sha(p)==h
print(json.dumps({'engineering_pass':engineering['pass'],'strict_failures':len(failures),'engineering_error_failures':len(engineering_bad),'meaningful_joint_improvements':len(meaningful),'lost_passes':len(lost)}),flush=True)
