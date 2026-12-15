#!/usr/bin/env python3
"""One frozen first-raw-activation Color-clock discriminator; no variant grid."""
from pathlib import Path
import argparse,ctypes,difflib,hashlib,json,subprocess,sys
import numpy as np
from scipy.io import wavfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
FRESH=ROOT/'measurements/refinement-v6-2026-12-15/unseen-full-plugin'
BASE=OUT.parent/'candidate/Fatstack-v027.cpp'
SDK=ROOT.parent/'mpc-plugin-builder-sdk'
sys.path.insert(0,str(ROOT/'tools'))
import validate_idle_gate_regression_v5 as api

OLD='if(newActivation) { activated=true;startupPhase=highpassStartup?0:33; }'
NEW='if(newActivation) { activated=true;startupPhase=highpassStartup?0:33; frameCount=0; }'
RATES=[48000,96000,44100]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def first_hot_chunk(x,events,block):
 event=0;offset=0;positions=[e['frame'] for e in events]
 while offset<len(x):
  while event<len(positions) and positions[event]==offset:event+=1
  end=min(offset+block,len(x))
  if event<len(positions):end=min(end,positions[event])
  for start in range(offset,end,64):
   if np.max(abs(x[start:min(start+64,end)]))>float.fromhex('0x1.4f8bp-17'):return start
  offset=end
 raise ValueError('No raw activation')

def prepare():
 assert not (OUT/'FROZEN-BEFORE.json').exists()
 source=BASE.read_text();assert sha(BASE)=='ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857'
 assert source.count(OLD)==1
 (OUT/'H0.cpp').write_text(source);(OUT/'H1.cpp').write_text(source.replace(OLD,NEW))
 (OUT/'H1.patch').write_text(''.join(difflib.unified_diff(source.splitlines(True),(OUT/'H1.cpp').read_text().splitlines(True),fromfile='207 H0',tofile='private first-active Color clock H1')))
 files={};cases=[]
 for rate in RATES:
  p=FRESH/f'plan-native-{rate}.json';files[str(p)]=sha(p);plan=json.loads(p.read_text())
  for name in ['combined_events','F0_C0_G0']:
   case=next(c for c in plan['cases'] if c['name']==name)
   inp=FRESH/f'input-{rate}/loud_full_band_chirp.wav';ref=FRESH/f'reference-main-{rate}-b128'/name/'loud_full_band_chirp.wav'
   golden=FRESH/f'actual-vst/generated-renders/candidate-fresh-main-{rate}-b128'/name/'loud_full_band_chirp.wav'
   for p2 in [inp,ref,golden]:files[str(p2)]=sha(p2)
   sr,x=wavfile.read(inp);assert sr==rate;chunk=first_hot_chunk(x,case.get('events',[]),128)
   assert chunk==(31 if name=='combined_events' else 0)
   cases.append({'rate':rate,'block':128,'case':case,'input':str(inp),'reference':str(ref),'ARM_golden':str(golden),'first_raw_active_chunk_start_frame':chunk})
 prior_search={
  'scope':'Read-only search of existing v4/v5/v6/v7 Color/HP scripts, source variants and patches; private compiler duplicates excluded.',
  'exact_hypothesis_found':False,
  'observed':'All joint HP own-wake variants retain the original newActivation branch without any frameCount reset; HP scheduling changes only measuredHpPhase[stage]. Earlier first-Color-wake H1 removes first snap, whereas this H1 retains it and changes only epoch.',
  'commands':['rg frameCount/newActivation in tools/*v6*.py/tools/*v7*.py and prior Color/HP whole-path sources',
   'rg multiline newActivation+frameCount assignment and Color clock/epoch terms across tools and measurements/refinement-v[4567] source/text'],
  'audited_joint_HP_source':'measurements/refinement-v6-2026-12-15/hp-pair-own-wake/hp_pair_own_public_gain.cpp',
  'joint_HP_source_sha256':sha(ROOT/'measurements/refinement-v6-2026-12-15/hp-pair-own-wake/hp_pair_own_public_gain.cpp')}
 dump(OUT/'PRIOR-SEARCH.json',prior_search)
 declaration={'scope':'Single private Color coefficient-clock epoch discriminator using exactly six existing v6 fresh main/block128 loud-chirp cases. No new reference audio, input, fitting, target/constant change or production edit.',
  'H0':'Frozen version207 ced source exactly.',
  'H1':'Append frameCount=0 only in the existing first raw newActivation branch. First-Color coefficient snap retained; smoothing, gates, targets and HP own-wake clocks unchanged.',
  'material_improvement_definition':'For EACH of the three combined_events cases, BOTH complete raw stereo RMS and complete raw maximum versus frozen reference must decrease by at least1percent (candidate<=0.99*baseline). No averaging across rates.',
  'control_rejection':'Reject if any F0/C0 full-reference maximum or RMS increases by >1e-6FS, or any F0/C0 candidate-versus-baseline raw maximum exceeds1e-6FS. Also report exact byte containment.',
  'decision':'REJECT and STOP unless every material-improvement/control condition passes. No variant grid, tuning or tolerance change. A passing discriminator is only promising and requires a separate616-case full regression before any acceptance.',
  'primary':'Complete raw unaligned/unscaled stereo recording with all startup/events/tails. First20ms is diagnostic only and cannot override primary rejection.',
  'baseline_gate':'H0 complete output must exactly reproduce frozen prior actual ARM golden words before H1 interpretation.',
  'first_activity_detail':'Loud chirp has45 initial zero frames. Combined event boundaries at1/31/63 make first hot raw chunk begin31; F0/C0 unsplit first hot chunk begins0. Thus H1 must leave F0/C0 bytes unchanged if its single-line containment holds.',
  'cases':cases,'sources':{'H0.cpp':sha(OUT/'H0.cpp'),'H1.cpp':sha(OUT/'H1.cpp')},'independent_reviewer':'exact_linear; read-only predeclaration/source/results review, no new experiments.'}
 dump(OUT/'DECLARATION.json',declaration)
 frozen_sdk=OUT/'sdk';frozen_sdk.mkdir()
 for name in ['mpc_plugin.h','mpc_vst2_abi.h','mpc_resources.h']:
  p=SDK/'framework'/name;(frozen_sdk/name).write_bytes(p.read_bytes());files[str(frozen_sdk/name)]=sha(frozen_sdk/name)
 license=SDK/'LICENSE'
 if license.exists():(frozen_sdk/'LICENSE').write_bytes(license.read_bytes());files[str(frozen_sdk/'LICENSE')]=sha(frozen_sdk/'LICENSE')
 helper=ROOT/'plugins/Fatstack/src/FastApproxMath.h';assert sha(helper)=='045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4'
 (OUT/'FastApproxMath.h').write_bytes(helper.read_bytes())
 for p in [BASE,OUT/'H0.cpp',OUT/'H1.cpp',OUT/'H1.patch',OUT/'DECLARATION.json',OUT/'PRIOR-SEARCH.json',OUT/'FastApproxMath.h',Path(__file__),Path(api.__file__)]:files[str(p)]=sha(p)
 flags=['clang++','-std=c++17','-O3','-fvisibility=hidden','-shared','-dynamiclib','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1']
 dump(OUT/'FROZEN-BEFORE.json',{'before_any_new_native_audio':True,'files':files,'flags':flags,'compiler_version':subprocess.check_output(['clang++','--version'],text=True),'cases':cases,'declaration_sha256':sha(OUT/'DECLARATION.json')})
 print('Frozen H0/H1 and six exact existing cases before any new native output.',flush=True)

def check():
 lock=json.loads((OUT/'FROZEN-BEFORE.json').read_text())
 for p,h in lock['files'].items():assert sha(p)==h,p
 return lock

def build():
 lock=check();builds={}
 for label in ['H0','H1']:
  d=OUT/'native-build'/label;d.mkdir(parents=True)
  (d/'model.cpp').write_bytes((OUT/(label+'.cpp')).read_bytes());(d/'FastApproxMath.h').write_bytes((OUT/'FastApproxMath.h').read_bytes());(d/'bridge.cpp').write_text(api.BRIDGE)
  command=lock['flags']+['-I'+str(OUT/'sdk'),str(d/'bridge.cpp'),'-o',str(d/'render.dylib')]
  r=subprocess.run(command,capture_output=True,text=True);(d/'compile.log').write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr
  builds[label]={'command':command,'returncode':r.returncode,'files':{str(p.relative_to(OUT)):sha(p) for p in d.iterdir() if p.is_file()}}
 dump(OUT/'BUILD-FROZEN-BEFORE.json',{'before_any_new_native_audio':True,'source_lock_sha256':sha(OUT/'FROZEN-BEFORE.json'),'builds':builds});check()
 print('Built and pinned two native source snapshots before any new audio.',flush=True)

def metric(a,b):
 e=a.astype(float)-b.astype(float)
 return {'max_abs_error':float(np.max(abs(e))),'rmse':float(np.sqrt(np.mean(e*e))),'samples':int(a.size),'exact':a.tobytes()==b.tobytes(),'different_float_words':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32)))}

def evaluate():
 lock=check();build=json.loads((OUT/'BUILD-FROZEN-BEFORE.json').read_text())
 for b in build['builds'].values():
  for p,h in b['files'].items():assert sha(OUT/p)==h,p
 renderers={label:api.NativeRenderer(OUT/'native-build'/label/'render.dylib') for label in ['H0','H1']};rows=[]
 dest=OUT/'native-audio';dest.mkdir()
 for spec in lock['cases']:
  rate,x=wavfile.read(spec['input']);rr,y=wavfile.read(spec['reference']);sr,golden=wavfile.read(spec['ARM_golden']);assert rate==rr==sr==spec['rate']
  case=spec['case'];arrays={label:api.render_audio(renderer,x,rate,128,case['parameters'],case.get('events',[])) for label,renderer in renderers.items()}
  assert arrays['H0'].tobytes()==golden.tobytes(),('H0 golden failure',rate,case['name'])
  for label,a in arrays.items():a.tofile(dest/f'{label}-{rate}-{case["name"]}.f32')
  n=round(.020*rate)
  row={'rate':rate,'case':case['name'],'first_raw_active_chunk_start_frame':spec['first_raw_active_chunk_start_frame'],
   'H0_matches_actual_ARM_golden':True,'full':{label:metric(a,y) for label,a in arrays.items()},
   'first20ms':{label:metric(a[:n],y[:n]) for label,a in arrays.items()},
   'H1_vs_H0':metric(arrays['H1'],arrays['H0']),
   'audio_sha256':{label:hashlib.sha256(a.tobytes()).hexdigest() for label,a in arrays.items()}}
  for key in ['max_abs_error','rmse']:
   old=row['full']['H0'][key];new=row['full']['H1'][key];row[key+'_relative_improvement']=1-new/old if old else (0. if new==0 else None)
  rows.append(row)
 combined=[r for r in rows if r['case']=='combined_events'];controls=[r for r in rows if r['case']=='F0_C0_G0']
 improved=all(r['full']['H1'][k]<=.99*r['full']['H0'][k] for r in combined for k in ['max_abs_error','rmse'])
 controls_pass=all(r['full']['H1'][k]-r['full']['H0'][k]<=1e-6 for r in controls for k in ['max_abs_error','rmse']) and all(r['H1_vs_H0']['max_abs_error']<=1e-6 for r in controls)
 decision='PROMISING_REQUIRES_SEPARATE_616_REGRESSION' if improved and controls_pass else 'REJECT_STOP_NO_FURTHER_VARIANTS'
 check();dump(OUT/'RESULTS.json',{'decision':decision,'all_three_materially_improve_both_full_raw_metrics':improved,'all_F0_C0_controls_pass':controls_pass,'all_H0_actual_ARM_goldens_exact':True,'rows':rows,'no_product_reference_or_Git_operations':True,'no_new_reference_audio_or_fit':True})
 print(json.dumps({'decision':decision,'rows':[{'rate':r['rate'],'case':r['case'],'full':r['full'],'max_relative_improvement':r['max_abs_error_relative_improvement'],'rmse_relative_improvement':r['rmse_relative_improvement'],'H1_vs_H0':r['H1_vs_H0']} for r in rows]},indent=2),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','build','evaluate']);a=p.parse_args();globals()[a.stage]()
