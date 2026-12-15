#!/usr/bin/env python3
"""Independent frozen v0.2.7 actual VST3 accuracy/architecture suite."""
import argparse,csv,ctypes,hashlib,json,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.io import wavfile
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
HOST=ROOT/'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
OLD=ROOT/'dist/0.2.6/FATSTACK.vst3';REF=Path('/Library/Audio/Plug-Ins/VST3/SausageFattener.vst3')
SOURCE=OUT.parent/'candidate/Fatstack-v027.cpp';SEED=2026121577;RATES=[44100,48000,96000]
ROLES=['reference','old-arm64','old-x86_64','new-arm64','new-x86_64']
lib=ctypes.CDLL('/usr/lib/libSystem.B.dylib');lib.fmaf.argtypes=[ctypes.c_float]*3;lib.fmaf.restype=ctypes.c_float
def fma(a,b,c):return float(lib.fmaf(a,b,c))
def bits(x):return int(np.float32(x).view(np.uint32))
def word(x):return np.asarray(x,np.uint32).view(np.float32).item()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def gain_pair(g):
 ref={};matches=[]
 for d in range(-16,17):
  n=word(bits(.5+g/72)+d);v=fma(72,n,-36);ref.setdefault(bits(v),[]).append((d,n,v))
 for d in range(-16,17):
  n=word(bits(.5+g/48)+d);plain=fma(48,n,-24);roundtrip=np.float32(np.float32(np.float32(plain)+np.float32(24))/np.float32(48)).item();v=fma(48,roundtrip,-24)
  for dr,nr,vr in ref.get(bits(v),[]):matches.append((abs(vr-g),abs(d)+abs(dr),d,dr,n,nr,v,plain,roundtrip))
 if not matches:raise ValueError('No fixed16ULPformula-match for requestedGain '+str(g))
 _,_,d,dr,n,nr,v,plain,roundtrip=min(matches)
 return {'nominal_db':g,'matched_under_stated_linear_float_mapping_formula':v,'matched_plain_bits':bits(v),'reference_normalized':nr,'reference_normalized_bits':bits(nr),'reference_offset_ulp':dr,
  'fatstack_normalized':n,'fatstack_normalized_bits':bits(n),'fatstack_offset_ulp':d,'fatstack_JUCE_plain':plain,'fatstack_SDK_roundtrip_normalized':roundtrip,'fatstack_SDK_roundtrip_normalized_bits':bits(roundtrip),
  'scope':'Deterministic parameter-only matching under statedfloatlinearformulas, not observedinternalreferenceplain. No audiofitting.'}
SETTINGS=[('F0_C0_G0',0.,0.,0.),('F0_C019_Gn731',0.,.019,-7.31),('F137_C089_Gp373',.137,.089,3.73),('F411_C37_Gn317',.411,.37,-3.17),('F793_C73_Gp629',.793,.73,6.29),('combined_events',.293,.51,-2.63)]
EVENT_VALUES=[(.731,.019,7.13),(.089,.73,-8.91),(.937,.37,2.17),(.017,.089,-11.33),(.619,.51,4.91),(.347,.019,-5.27),(.883,.73,9.37),(.071,.37,-3.17),(.457,.089,3.73)]
def parameter(f,c,g,reference=False):
 p=gain_pair(g)
 return {'0':f,'1':c,'2':p['reference_normalized']} if reference else {'Output':.8,'Fatness':f,'Color':c,'Gain':p['fatstack_normalized']}
def plan(rate,reference=False,suite='main'):
 if suite=='mapping':return {'cases':[{'name':'OutputNorm'+str(i),'parameters':{'Output':n,'Fatness':[.243137255,.537251,.861731][i],'Color':[.019,.37,.73][i],'Gain':[.2718281746,.6180339456,.82345676][i]}} for i,n in enumerate([.17312345123291016,.5739182233810425,.9135792255401611])]}
 cases=[]
 for name,f,c,g in SETTINGS:
  case={'name':name,'parameters':parameter(f,c,g,reference)}
  if name=='combined_events':case['events']=[{'frame':n,'parameters':parameter(*v,reference)} for n,v in zip([1,31,63,64,65,round(.217*rate)+11,round(.731*rate)+17,round(1.419*rate)+23,round(2.113*rate)+29],EVENT_VALUES)]
  if suite!='odd' or name in ['F793_C73_Gp629','combined_events']:cases.append(case)
 return {'cases':cases}
def signals(rate):
 count=round(2.4*rate)+17;n=np.arange(count);t=n/rate;rng=np.random.default_rng(SEED+rate)
 white=rng.standard_normal((count,2));white/=np.max(abs(white));env=np.select([t<.17,t<.63,t<1.1,t<1.61],[.00013,.019,.23,.047],default=.51);white*=env[:,None]
 bus=np.zeros((count,2))
 for k,onset in enumerate([.019,.137,.273,1.749,1.913,2.117,2.291]):
  u=np.maximum(t-onset,0);active=(t>=onset)&(u<.19)
  kick=.39*np.exp(-u/.047)*np.sin(2*np.pi*(43*u+120*.019*(1-np.exp(-u/.019)))+.41)
  noise=.055*np.exp(-u/.019)*rng.standard_normal(count);hat=.029*np.exp(-u/.008)*np.sin(2*np.pi*13717*t+.13*k)
  bus[:,k%2]+=active*(kick+noise+hat);bus[:,1-k%2]+=active*(.73*kick-.31*noise+.53*hat)
 for k,f in enumerate([73,147,293,1187,6661,15173]):bus[:,k%2]+=.011/(1+k*.23)*np.sin(2*np.pi*f*t+.23*k)
 bus[(t>=.391)&(t<1.741)]*=1e-6;bus[:17]=0
 ratio=np.log(min(.475*rate,23000)/20);phase=2*np.pi*20*2.4/ratio*(np.exp(ratio*t/2.4)-1)
 chirp=np.column_stack((.43*np.sin(phase+.31),.37*np.cos(phase+.77)));chirp[:7]=0
 return {'digital_silence':np.zeros((count,2),np.float32),'independent_white':white.astype(np.float32),'program_bus':bus.astype(np.float32),'log_chirp':chirp.astype(np.float32)}
def prepare():
 assert not (OUT/'INPUTS-LOCK.json').exists();OUT.mkdir(parents=True,exist_ok=True)
 inputs=[]
 for rate in RATES:
  folder=OUT/f'input-{rate}';folder.mkdir()
  for name,x in signals(rate).items():
   p=folder/(name+'.wav');wavfile.write(p,rate,x);inputs.append({'file':str(p.relative_to(OUT)),'rate':rate,'frames':len(x),'sha256':sha(p),'role':'silence' if name=='digital_silence' else 'audio'})
  bus=OUT/f'input-bus-{rate}';bus.mkdir();(bus/'program_bus.wav').symlink_to(folder/'program_bus.wav')
  for suite in ['main','odd','mapping']:
   for role in (['fatstack'] if suite=='mapping' else ['reference','fatstack']):dump(OUT/f'plan-{suite}-{role}-{rate}.json',plan(rate,role=='reference',suite))
 gains=sorted({s[3] for s in SETTINGS}|{s[2] for s in EVENT_VALUES});dump(OUT/'GAIN-MAPPING.json',{'matching':'Formula-only nearest commonfloatwithin±16ULP perpublicnormalizedvalue, selectedbeforeaudio. Referenceinternalplainisopaque.','rows':[gain_pair(g) for g in gains]})
 dump(OUT/'DECLARATION.json',{'seed':SEED,'scope':'Independent actualVSTengineeringvalidation: unchangedARMbaseline vs explicitownarithmetic/mappingv0.2.7; no source/model/fit changes afterlock. No goalofARMreferenceimprovement.',
  'rates':RATES,'frames':'round(2.4*rate)+17','main':{'recordings':72,'audio':54,'silence':18,'block':128,'cases':6,'probes':4},'odd':{'recordings':12,'blocks':[63,65],'cases':['F793_C73_Gp629','combined_events'],'probe':'program_bus.wav','scope':'Reusesmaininput, notnewindependentwaveforms'},
  'mapping_only':{'recordings_per_product':9,'scope':'ThreearbitraryOutputnormsperrate onbus. Architecture/ARMpreservationonly, noreferenceaccuracyclaim.'},'roles':ROLES,
  'accuracy':'Output0main+odd84referencecases, including66audio+18silence; allfouractualproductrolescomparedcompleteunaligned/unscaledrawstereoWAVsamples withstartup/events/idleboundariesretained. Per-case/rate/suite/silenceseparate. No gainfit, outputnormalization orlatencyshift.',
  'acceptance':['All93newARMactualrecordingsmustbitwiseequaloldARM;failedcasesretainedandreported.','All93newx64outputsmaxdifference≤1e-6FSvsnewARM;allerrorsandoldx64differencesretained.','Old/newARMreferenceaccuracycannotimproveifbyteidentical;reporthonestold/newIntelaccuracywithoutassuminguniversalparity.'],
  'parameters':'NominalOutput0=.8anchorexactinDSP. Fatness/Colorpublic0..1. Gainreference72dBlinearformula vsFatstack48dBplusJUCE/SDKroundtrip matchedaccordingtopinnedGAIN-MAPPING.json; no opaqueinternalplainclaim.',
  'input_generation':'Newseedwhite,busandlogchirp20Hz→min(.475Fs,23kHz), plusdigitalsilence; whitecoversfullsampleband. Buscontainsquietinterval.391–1.741s andnewexcitationafter1.749s. Exactinputs/plansfrozenbeforeanypluginoutputs.',
  'limitations':'Finitechosencontrols/signals/rates/events. Thisvalidatespreservation/architectureimprovementandmeasuresremainingreferenceerrors; itdoesnotestablishwholepluginsampleaccuracyorperceptualidentity.'})
 deps=[Path(__file__),OUT/'DECLARATION.json',OUT/'GAIN-MAPPING.json',SOURCE,OUT.parent/'architecture/candidate/desktop/PluginProcessor.cpp',HOST,REF/'Contents/MacOS/SausageFattener']+sorted(OUT.glob('plan-*.json'))+[OUT/r['file'] for r in inputs]
 assert sha(SOURCE)=='ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
 dump(OUT/'INPUTS-LOCK.json',{'status':'PREPARED_BEFORE_ANY_PLUGIN_OUTPUT','inputs':inputs,'files':{str(p):sha(p) for p in deps}});print('Prepared72main+12odd+9mappingconditions;nooutputs.',flush=True)
def freeze(bundle,digest):
 assert not (OUT/'FROZEN-BEFORE.json').exists();pin=json.loads((OUT/'INPUTS-LOCK.json').read_text());bundle=Path(bundle).resolve()
 files=dict(pin['files'])
 for root in [OLD,bundle]:
  for p in sorted(root.rglob('*')):
   if p.is_file():files[str(p)]=sha(p)
 assert sha(bundle/'Contents/MacOS/FATSTACK')==digest
 assert sha(OLD/'Contents/MacOS/FATSTACK')=='0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24'
 for p,h in files.items():assert sha(p)==h,p
 metadata=[]
 for cmd in [['/usr/bin/arch','-arm64','/usr/bin/uname','-m'],['/usr/bin/arch','-x86_64','/usr/bin/uname','-m'],['/usr/bin/lipo','-archs',str(bundle/'Contents/MacOS/FATSTACK')]]:
  r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0;metadata.append({'command':cmd,'stdout':r.stdout,'stderr':r.stderr})
 dump(OUT/'FROZEN-BEFORE.json',{'before_any_plugin_output':True,'new_bundle':str(bundle),'new_binary_sha256':digest,'old_bundle':str(OLD),'architecture':metadata,'inputs_lock_sha256':sha(OUT/'INPUTS-LOCK.json'),'files':files});print('Frozenbothactualbundlesbeforeanypluginoutput.',flush=True)
def check():
 x=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for p,h in x['files'].items():assert sha(p)==h,p
 assert sha(OUT/'INPUTS-LOCK.json')==x['inputs_lock_sha256'];return x
def jobs(role):
 return [{'role':role,'suite':suite,'rate':rate,'block':block,'name':f'{suite}-{rate}-b{block}',
  'input':str(OUT/f'input-{rate}' if suite=='main' else OUT/f'input-bus-{rate}'),
  'plan':str(OUT/f'plan-{suite}-{"reference" if role=="reference" else "fatstack"}-{rate}.json')}
  for rate in RATES for suite,block in [('main',128),('odd',63),('odd',65)]+([] if role=='reference' else [('mapping',128)])]
def render(role):
 pin=check();rr=jobs(role)
 for j in rr:
  dest=OUT/'renders'/role/j['name'];assert not (dest/'manifest.json').exists()
  for c in json.loads(Path(j['plan']).read_text())['cases']:(dest/c['name']).mkdir(parents=True,exist_ok=True)
 def one(j):
  dest=OUT/'renders'/role/j['name'];plugin=str(REF) if role=='reference' else pin['old_bundle' if role.startswith('old') else 'new_bundle'];arch='-x86_64' if role.endswith('x86_64') else '-arm64'
  cmd=['/usr/bin/arch',arch,str(HOST),'--plugin',plugin,'--input',j['input'],'--output',str(dest),'--plan',j['plan'],'--sample-rate',str(j['rate']),'--block-size',str(j['block'])]
  log=OUT/(role+'-'+j['name']+'.log')
  with log.open('w') as stream:r=subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT)
  return {**j,'command':cmd,'returncode':r.returncode,'log_sha256':sha(log),'files':{str(p.relative_to(OUT)):sha(p) for p in sorted(dest.rglob('*')) if p.is_file()}}
 with ThreadPoolExecutor(max_workers=3) as pool:runs=list(pool.map(one,rr))
 check();dump(OUT/f'RENDER-{role}.json',{'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'runs':runs});assert all(r['returncode']==0 for r in runs);print('Rendered',role,84 if role=='reference' else 93,flush=True)
def records():
 rr=[]
 for job in jobs('new-arm64'):
  for case in json.loads(Path(job['plan']).read_text())['cases']:
   for probe in (['digital_silence.wav','independent_white.wav','program_bus.wav','log_chirp.wav'] if job['suite']=='main' else ['program_bus.wav']):rr.append({k:job[k] for k in ['suite','rate','block','name']}|{'case':case['name'],'probe':probe,'role':'silence' if probe=='digital_silence.wav' else 'audio'})
 return rr
def load(role,r):
 p=OUT/'renders'/role/r['name']/r['case']/r['probe'];sr,x=wavfile.read(p)
 assert sr==r['rate'] and x.dtype==np.float32 and x.shape==(round(2.4*r['rate'])+17,2) and np.isfinite(x).all();return x
def metric(x,y):
 e=x.astype(np.float64)-y.astype(np.float64);rms=float(np.sqrt(np.mean(e*e)));yrms=float(np.sqrt(np.mean(y.astype(np.float64)**2)))
 return {'max_abs_error':float(np.max(abs(e))),'rmse':rms,'relative_rms_db':float(20*np.log10(max(rms,1e-20)/max(yrms,1e-20))), 'audio_bytes_equal':x.tobytes()==y.tobytes(),'equal_samples':int(np.count_nonzero(x.view(np.uint32)==y.view(np.uint32))),'samples':int(x.size),'passes_1e_minus6':bool(np.max(abs(e))<=1e-6),'samples_over_1e_minus6':int(np.count_nonzero(abs(e)>1e-6))}
def analyze():
 pin=check()
 for role in ROLES:
  for run in json.loads((OUT/f'RENDER-{role}.json').read_text())['runs']:
   assert run['returncode']==0
   for p,h in run['files'].items():assert sha(OUT/p)==h,p
   cases=json.loads(Path(run['plan']).read_text())['cases']
   for c in cases:
    meta=json.loads((OUT/'renders'/role/run['name']/c['name']/'manifest.json').read_text());assert meta['sample_rate']==run['rate'] and meta['buffer_size']==run['block'] and meta['warmup_cycles']==0
    assert all(bits(meta['normalized_parameters'][k])==bits(v) for k,v in c['parameters'].items());assert len(meta['automation_events'])==len(c.get('events',[]))
    for a,b in zip(meta['automation_events'],c.get('events',[])):assert a['frame']==b['frame'] and all(bits(a['parameters'][k])==bits(v) for k,v in b['parameters'].items())
 rows=[]
 for r in records():
  arrays={role:load(role,r) for role in ROLES if not(role=='reference' and r['suite']=='mapping')};hashes={role:hashlib.sha256(x.tobytes()).hexdigest() for role,x in arrays.items()}
  architecture={'new_ARM_vs_old_ARM':metric(arrays['new-arm64'],arrays['old-arm64']),'old_x64_vs_old_ARM':metric(arrays['old-x86_64'],arrays['old-arm64']),'new_x64_vs_new_ARM':metric(arrays['new-x86_64'],arrays['new-arm64'])}
  rows.append({**r,'raw_audio_sha256':hashes,'architecture':architecture,'reference_accuracy':None if r['suite']=='mapping' else {role:metric(arrays[role],arrays['reference']) for role in ROLES if role!='reference'}})
 assert len(rows)==93;summary=[]
 for suite in ['main','odd','main+odd']:
  for rate in RATES:
   for role in ['audio','silence']:
    rr=[r for r in rows if r['suite']!='mapping' and (suite=='main+odd' or r['suite']==suite) and r['rate']==rate and r['role']==role]
    if not rr:continue
    for model in ROLES[1:]:
     mm=[r['reference_accuracy'][model] for r in rr];summary.append({'suite':suite,'rate':rate,'role':role,'model':model,'recordings':len(rr),'mean_rmse':float(np.mean([m['rmse'] for m in mm])),'worst_max':max(m['max_abs_error'] for m in mm),'passes_1e_minus6':sum(m['passes_1e_minus6'] for m in mm)})
 gates={'new_ARM_all93_bitwise_equal_old_ARM':all(r['architecture']['new_ARM_vs_old_ARM']['audio_bytes_equal'] for r in rows),'new_x64_all93_within_1e_minus6_ARM':all(r['architecture']['new_x64_vs_new_ARM']['passes_1e_minus6'] for r in rows)}
 architecture={key:{'recordings':len(rows),'bitwise_equal_recordings':sum(r['architecture'][key]['audio_bytes_equal'] for r in rows),'worst_max':max(r['architecture'][key]['max_abs_error'] for r in rows),'mean_recording_rmse':float(np.mean([r['architecture'][key]['rmse'] for r in rows])),'different_samples':sum(r['architecture'][key]['samples']-r['architecture'][key]['equal_samples'] for r in rows)} for key in rows[0]['architecture']}
 dump(OUT/'RESULTS.json',{'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'gates':gates,'architecture_summary':architecture,'reference_accuracy_summary':summary,'records':rows,'limitation':'93productconditions,84referenceconditions;oddreusesmaininputs,mapping9hasnoreferenceclaim. Rawcompleteaudioonly,nogainfit/alignment. Preservation/architectureconsistencydoesnotproveSausageFattenersampleaccuracy.'})
 with (OUT/'REFERENCE-SUMMARY.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
 check();dump(OUT/'FROZEN-AFTER.json',{'all_dependencies_unchanged':True,'frozen_before_sha256':sha(OUT/'FROZEN-BEFORE.json'),'results_sha256':sha(OUT/'RESULTS.json')});print(json.dumps({'gates':gates,'architecture_summary':architecture},indent=2),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','freeze','render','analyze']);p.add_argument('--new-bundle');p.add_argument('--new-sha256');p.add_argument('--role',choices=ROLES);a=p.parse_args()
 if a.stage=='freeze':freeze(a.new_bundle,a.new_sha256)
 elif a.stage=='render':render(a.role)
 else:globals()[a.stage]()
