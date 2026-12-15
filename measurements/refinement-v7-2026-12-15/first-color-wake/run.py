#!/usr/bin/env python3
"""Fixed H0/H1 first Color wake discriminator; public audio, no product edits."""
import argparse,difflib,hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import validate_idle_gate_regression_v5 as api
HOST=ROOT/'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
BUNDLE=ROOT/'dist/0.2.6/FATSTACK.vst3'
REF=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
SOURCE=ROOT/'measurements/refinement-v6-2026-12-15/candidate/Fatstack-v026.cpp'
RATES=[48000,96000];COLORS=[0.,.04,.11,.5,1.];FRAMES=4113
PROBES=[('zero',0.)]+[(f'{sign}_2m{power}',sgn*2.**-power) for power in [10,6,3] for sign,sgn in [('positive',1),('negative',-1)]]
REMOVE='                if(newActivation && n==0)\n                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);\n'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def cname(c):return 'C'+str(c).replace('.','p')
def params(c,reference=False):return {'0':0.,'1':c,'2':.5} if reference else {'Output':.8,'Fatness':0.,'Color':c,'Gain':.5}
def prepare():
 assert not (OUT/'FROZEN-BEFORE.json').exists();OUT.mkdir(parents=True,exist_ok=True)
 assert sha(SOURCE)=='c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167'
 source=SOURCE.read_text();assert source.count(REMOVE)==1
 (OUT/'H0.cpp').write_text(source);(OUT/'H1.cpp').write_text(source.replace(REMOVE,''))
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),source.replace(REMOVE,'').splitlines(True),fromfile='H0.cpp',tofile='H1.cpp')))
 for rate in RATES:
  folder=OUT/f'input-{rate}';folder.mkdir();right=(.003*np.sin(2*np.pi*997*np.arange(FRAMES)/rate)+.001).astype(np.float32)
  for probe,A in PROBES:
   x=np.zeros((FRAMES,2),np.float32);x[:,1]=right;x[0,0]=A;wavfile.write(folder/(probe+'.wav'),rate,x)
 for role in ['reference','fatstack']:dump(OUT/f'plan-{role}.json',{'cases':[{'name':cname(c),'parameters':params(c,role=='reference')} for c in COLORS]})
 # Compilation creates no audio; pin every produced binary before prediction output.
 api.compile_models({'H0':OUT/'H0.cpp','H1':OUT/'H1.cpp'},OUT/'native-build')
 declaration={'scope':'Two fixed whole-plugin firstwake hypotheses only. No target/BW fit, static/history lookup, production/Git/device changes or postaudio model adjustment.',
  'rates':RATES,'block':128,'warmup_cycles':0,'frames':FRAMES,'colors':COLORS,'fatness':0.,'gain_db':0.,'output_db':0.,'reference_recordings':70,'actual_H0_recordings':70,
  'input':'Left zero or signed binary impulse atframe0; right continuous .003*sin(2pi997n/rate)+.001, positive.001atframe0; each case/input uses new instance.',
  'probes':[{'name':p,'amplitude':a} for p,a in PROBES],
  'H0':'Unchanged canonical c6f, double Color targets/interpolation/sample kernel and active-stage own-clock floatFMA HPs, existing frame0 Color snap.',
  'H1':'Delete exactly the two-line firstaudio newActivation/n0 Color coefficient snap; all other bytes unchanged. Current-control targets, global32phase and double interpolation retained; no lasting history-dependent target rule.',
  'publication_order':'Freeze sources, compiled models, scripts, plans, inputs, host and artifact/reference hashes before any audio. Publish both native predictions, then actualH0 parity proof and prediction lock before reference rendering.',
  'predictions':'H1 starts Color at reset identity on globalframe0; H0 uses the first smoothed Color target. Native percase firstframe/stereo and complete predictions are published before reference. No assumption which matches reference.',
  'primary':'Unaligned/unscaled complete stereo raw firstframe, first64 and all4113frames errors againstreference. No latency shift, gain fit, startup removal, coefficient recovery from roundedC0, or universal/sample/perceptual claim.',
  'controls':['All finite, expectedmetadata/frames; actualv0.2.6nativeH0 audio bytes mustmatchall70 before interpretation.',
   'Input/rightoutput64chunkstereo peaks above activityboundary; duration<1s means no ordinary idle timeout. Report outputpeak and require<.5FS atF0/G0 for no expectedcompression/limiting.',
   'Right rawoutput unchanged acrossallleftamplitudes/signs; left signed differential fullwindow consistency and knownpower2 scaling within2e-17FS; keepfailures andstoplinearinterpretationifviolated.',
   'Coloredfirstframe/C0 ratio is descriptiveonly: later-stage rounding remains unresolved and this is not exactisolatedColor coefficient recovery.'],
  'candidate_selection':'This discriminator can motivate a private model only. Any production candidate requires complete existing regression and independent newvalidation with static/historyindependent current-setting targets.',
  'prior_search':'v3activationgrid changed floatcoefficientmath/ramp/zeroactivationrules together and precedesexactHP;v6floatColorstate/rampjointHP explicitly retainedfirstwake snap. No prior unchanged c6f-vs-two-line-removal jointHP test found.'}
 dump(OUT/'DECLARATION.json',declaration)
 deps=[Path(__file__),OUT/'DECLARATION.json',OUT/'H0.cpp',OUT/'H1.cpp',OUT/'H1.patch',OUT/'plan-reference.json',OUT/'plan-fatstack.json',HOST,SOURCE,
  REF/'Contents/MacOS/SausageFattener',ROOT/'tools/validate_idle_gate_regression_v5.py',ROOT/'tools/render_candidate_matrix.py',ROOT/'plugins/Fatstack/src/FastApproxMath.h',ROOT.parent/'mpc-plugin-builder-sdk/framework/mpc_plugin.h',
  ROOT/'measurements/sample-accuracy-2026-12-15/linear-v3/INTEGRATION.md',ROOT/'measurements/refinement-v6-2026-12-15/color-ramp-whole-path/DECLARATION.json',ROOT/'measurements/refinement-v6-2026-12-15/color-state-whole-path/DECLARATION.json']
 deps += [p for pattern in ['input-*/*.wav','native-build/*/*'] for p in sorted(OUT.glob(pattern)) if p.is_file()]+[p for p in sorted(BUNDLE.rglob('*')) if p.is_file()]
 assert sha(BUNDLE/'Contents/MacOS/FATSTACK')=='0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24'
 dump(OUT/'FROZEN-BEFORE.json',{'before_any_audio':True,'files':{str(p):sha(p) for p in deps}})
 print('Frozenfixed70caseH0/H1studybeforeanyaudio.',flush=True)
def check():
 p=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for f,h in p['files'].items():assert sha(f)==h,f
 return p
def predict():
 check();rows=[]
 for model in ['H0','H1']:
  renderer=api.NativeRenderer(OUT/'native-build'/model/'render.dylib')
  for rate in RATES:
   for c in COLORS:
    folder=OUT/f'native-{model}-{rate}'/cname(c);folder.mkdir(parents=True)
    for probe,A in PROBES:
     sr,x=wavfile.read(OUT/f'input-{rate}'/(probe+'.wav'));assert sr==rate
     y=api.render_audio(renderer,x,rate,128,params(c));assert np.isfinite(y).all()
     p=folder/(probe+'.wav');wavfile.write(p,rate,y)
     rows.append({'model':model,'rate':rate,'color':c,'probe':probe,'file':str(p.relative_to(OUT)),'wav_sha256':sha(p),'raw_audio_sha256':hashlib.sha256(y.tobytes()).hexdigest(),'firstframe_stereo':y[0].tolist(),'peak':float(np.max(abs(y)))})
 check();dump(OUT/'NATIVE-PREDICTIONS.json',{'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'records':rows,'published_before_reference_audio':True})
 print('Published140nativepredictionsbeforeactual/reference.',flush=True)
def render(role):
 check()
 if role=='reference':
  lock=json.loads((OUT/'PREDICTIONS-LOCK.json').read_text())
  for p,h in lock['files'].items():assert sha(OUT/p)==h,p
 runs=[]
 for rate in RATES:
  dest=OUT/f'{role}-{rate}';assert not dest.exists()
  command=[str(HOST),'--plugin',str(REF if role=='reference' else BUNDLE),'--input',str(OUT/f'input-{rate}'),'--output',str(dest),'--plan',str(OUT/f'plan-{role}.json'),'--sample-rate',str(rate),'--block-size','128']
  with (OUT/f'render-{role}-{rate}.log').open('w') as log:r=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
  runs.append({'rate':rate,'command':command,'returncode':r.returncode});assert r.returncode==0
 check();dump(OUT/f'RENDER-PROVENANCE-{role}.json',{'runs':runs,'files':{str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.glob(f'{role}-*/*/*')) if p.is_file()}})
 print('Rendered70',role,'WAVs.',flush=True)
def audio(role,rate,c,probe):
 p=OUT/f'{role}-{rate}'/cname(c)/(probe+'.wav');sr,x=wavfile.read(p)
 assert sr==rate and x.dtype==np.float32 and x.shape==(FRAMES,2) and np.isfinite(x).all(),str(p)
 return x
def parity():
 check();proof=[]
 for rate in RATES:
  for c in COLORS:
   for probe,A in PROBES:
    x,y=audio('fatstack',rate,c,probe),audio('native-H0',rate,c,probe);eq=x.tobytes()==y.tobytes()
    proof.append({'rate':rate,'color':c,'probe':probe,'bitwise_equal':eq,'max_abs_difference':float(np.max(abs(x.astype(float)-y.astype(float)))),'actual_raw_sha256':hashlib.sha256(x.tobytes()).hexdigest(),'native_raw_sha256':hashlib.sha256(y.tobytes()).hexdigest()})
 dump(OUT/'ACTUAL-H0-PARITY.json',{'all70_bitwise_equal':all(r['bitwise_equal'] for r in proof),'records':proof})
 assert all(r['bitwise_equal'] for r in proof)
 files={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and ('native-' in str(p.relative_to(OUT)) or p.name in ['NATIVE-PREDICTIONS.json','ACTUAL-H0-PARITY.json','RENDER-PROVENANCE-fatstack.json'])}
 dump(OUT/'PREDICTIONS-LOCK.json',{'before_reference_audio':True,'actual70_matches_native_H0':True,'files':files})
 print('ActualH0/native70byteequal; predictionslockedbeforeRef.',flush=True)
def metric(x,y):
 e=x.astype(float)-y.astype(float)
 return {'max_abs_error':float(np.max(abs(e))),'rmse':float(np.sqrt(np.mean(e*e))),'audio_bytes_equal':x.tobytes()==y.tobytes(),'samples_over_1e_minus6':int(np.count_nonzero(abs(e)>1e-6))}
def analyze():
 check();assert json.loads((OUT/'ACTUAL-H0-PARITY.json').read_text())['all70_bitwise_equal']
 for role in ['fatstack','reference']:
  for rate in RATES:
   for c in COLORS:
    m=json.loads((OUT/f'{role}-{rate}'/cname(c)/'manifest.json').read_text());assert m['sample_rate']==rate and m['buffer_size']==128 and m['warmup_cycles']==0
    assert all(np.float32(m['normalized_parameters'][k])==np.float32(v) for k,v in params(c,role=='reference').items())
 rows=[];gates=[];ratios=[]
 for role in ['reference','native-H0','native-H1']:
  for rate in RATES:
   for c in COLORS:
    zero=audio(role,rate,c,'zero');outputs={p:audio(role,rate,c,p) for p,A in PROBES}
    chunkpeaks=[float(np.max(abs(zero[s:s+64,1]))) for s in range(0,FRAMES,64)]
    g={'role':role,'rate':rate,'color':c,'output_peak':max(float(np.max(abs(x))) for x in outputs.values()),'minimum_right64chunk_peak':min(chunkpeaks),'right_unchanged':all(x[:,1].tobytes()==zero[:,1].tobytes() for x in outputs.values()),'max_signed_even_residue':0.,'max_power2_residue':0.}
    for power in [10,6,3]:
     yp,yn=outputs[f'positive_2m{power}'],outputs[f'negative_2m{power}']
     even=(yp[:,0].astype(float)-zero[:,0])+(yn[:,0].astype(float)-zero[:,0]);g['max_signed_even_residue']=max(g['max_signed_even_residue'],float(np.max(abs(even))))
     if power!=10:
      for sign in ['positive','negative']:
       e=(outputs[f'{sign}_2m{power}'][:,0].astype(float)-zero[:,0])-(outputs[f'{sign}_2m10'][:,0].astype(float)-zero[:,0])*2**(10-power)
       g['max_power2_residue']=max(g['max_power2_residue'],float(np.max(abs(e))))
    g['all_pass']=g['output_peak']<.5 and g['minimum_right64chunk_peak']>float.fromhex('0x1.4f8bp-17') and g['right_unchanged'] and g['max_signed_even_residue']<=2e-17 and g['max_power2_residue']<=2e-17;gates.append(g)
    for probe,A in PROBES:
     if A:
      c0=audio(role,rate,0.,probe);c0z=audio(role,rate,0.,'zero');den=float(c0[0,0])-float(c0z[0,0]);num=float(outputs[probe][0,0])-float(zero[0,0]);ratios.append({'role':role,'rate':rate,'color':c,'probe':probe,'colored_over_C0_firstframe':num/den,'colored_firstframe_left':float(outputs[probe][0,0]),'C0_firstframe_left':float(c0[0,0]),'scope':'Descriptivecompletepluginratio, notexactisolatedcoefficient.'})
 for rate in RATES:
  for c in COLORS:
   for probe,A in PROBES:
    target=audio('reference',rate,c,probe);row={'rate':rate,'color':c,'probe':probe,'models':{}}
    for model in ['H0','H1']:
     x=audio('native-'+model,rate,c,probe);row['models'][model]={label:metric(x[s],target[s]) for label,s in [('firstframe',slice(0,1)),('first64',slice(0,64)),('complete',slice(None))]}
    rows.append(row)
 summary=[]
 for rate in RATES:
  for window in ['firstframe','first64','complete']:
   rr=[r for r in rows if r['rate']==rate];summary.append({'rate':rate,'window':window,'cases':len(rr),'H0_mean_rmse':float(np.mean([r['models']['H0'][window]['rmse'] for r in rr])),'H1_mean_rmse':float(np.mean([r['models']['H1'][window]['rmse'] for r in rr])),
    'H0_worst_max':max(r['models']['H0'][window]['max_abs_error'] for r in rr),'H1_worst_max':max(r['models']['H1'][window]['max_abs_error'] for r in rr),'rms_improved':sum(r['models']['H1'][window]['rmse']<r['models']['H0'][window]['rmse'] for r in rr),'rms_regressed':sum(r['models']['H1'][window]['rmse']>r['models']['H0'][window]['rmse'] for r in rr)})
 dump(OUT/'RESULTS.json',{'all_gate_checks_pass':all(g['all_pass'] for g in gates),'gates':gates,'summary':summary,'rows':rows,'descriptive_ratios':ratios,'limitation':'This boundedcold-startdiscriminator doesnotestablishwholepluginmatching, recoveredColorcoefficients, targetlaw, staticresponse oraudibility. Keepallfailuresandregressions.'})
 check();dump(OUT/'FROZEN-AFTER.json',{'dependencies_unchanged':True,'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'results_sha256':sha(OUT/'RESULTS.json')})
 print(json.dumps({'all_gate_checks_pass':all(g['all_pass'] for g in gates),'summary':summary},indent=2),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','predict','render','parity','analyze']);p.add_argument('--role',choices=['reference','fatstack'],default='reference');a=p.parse_args();render(a.role) if a.stage=='render' else globals()[a.stage]()
