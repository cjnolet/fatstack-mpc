from pathlib import Path
import json,gzip,hashlib,wave,csv
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent
D=O/'listening';D.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
source=O.parent/'02-double-color/trial/PERCEPTUAL.json'
p=json.loads(source.read_text());records=json.loads((O/'trial/RECORDS.json').read_text())
rank=sorted([r for r in p['rows'] if r['models']['H0']['active'] and r['models']['H0']['reference_rms_dBFS']>-300],key=lambda r:(-r['models']['H0']['erb_abs_dB']['p95'],r['index']))
# Freeze code and selection before reading any fresh native waveform.
dump(O/'ANALYSIS-FREEZE.json',{'script_sha256':sha(__file__),'rule_sha256':sha(O/'ANALYSIS-RULE-FROZEN.json'),'ranking_source_sha256':sha(source),'selected':[{'index':r['index'],'id':r['id'],'baseline_spectral_p95_dB':r['models']['H0']['erb_abs_dB']['p95']} for r in rank[:3]]})
rows=[];media=[];trials=[]
def db(x):return float(20*np.log10(max(float(x),1e-150)))
def rms(x):return float(np.sqrt(np.mean(x*x)))
def pcm(name,rate,y):
 assert np.max(abs(y*.5))<1
 q=np.rint(y*.5*8388607).astype(np.int32).ravel();b=((q[:,None]>>np.array([0,8,16]))&255).astype(np.uint8).tobytes()
 with wave.open(str(D/name),'wb') as f:f.setnchannels(2);f.setsampwidth(3);f.setframerate(rate);f.writeframes(b)
 media.append({'file':name,'sha256':sha(D/name),'frames':len(y),'rate':rate,'pre_scale_peak_FS':float(np.max(abs(y)))})
for sel in rank[:3]:
 i=sel['index'];r=records[i]
 with gzip.open(O/'trial/audio/H0'/f'{i:03d}.npy.gz','rb') as f:y=np.load(f).astype(np.float64)
 rate,ref=wavfile.read(r['reference']);ref=ref.astype(np.float64);e=y-ref;n=len(y);step=int(round(.02*rate));events=[a['frame']/rate for a in r['case'].get('events',[])]
 blocks=[];levels=np.empty(n);centers=[]
 for a in range(0,n,step):
  z=min(n,a+step);rr=rms(ref[a:z]);ee=rms(e[a:z]);t=(a+z)/(2*rate);lev=db(rr);levels[a:z]=lev
  blocks.append({'block':len(blocks),'start_frame':a,'end_frame_exclusive':z,'center_s':t,'reference_rms_FS':rr,'reference_rms_dBFS':lev,'residual_rms_FS':ee,'residual_rms_dBFS':db(ee),'residual_over_ref_dB':db(ee/max(rr,1e-150)),'nearest_parameter_event_distance_s':min([abs(t-v) for v in events]) if events else None})
 with (O/f'blocks-{i:03d}.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(blocks[0]));w.writeheader();w.writerows(blocks)
 time=np.arange(n)/rate;mask=np.zeros(n,bool)
 for t in events:mask|=abs(time-t)<=.05
 eenergy=np.sum(e*e);renergy=np.sum(ref*ref)
 def fractions(m):return {'duration_s':float(np.sum(m)/rate),'residual_energy_fraction':float(np.sum(e[m]*e[m])/max(eenergy,1e-300)),'reference_energy_fraction':float(np.sum(ref[m]*ref[m])/max(renergy,1e-300))}
 bins={name:fractions(m) for name,m in [('ref<=-60dBFS',levels<=-60),('-60<ref<=-40dBFS',(levels>-60)&(levels<=-40)),('-40<ref<=-20dBFS',(levels>-40)&(levels<=-20)),('ref>-20dBFS',levels>-20)]}
 b=max([b for b in blocks if b['reference_rms_dBFS']>-60],key=lambda b:b['residual_over_ref_dB'])
 center=int(round(b['center_s']*rate));a=max(0,center-int(.5*rate));z=min(n,center+int(.5*rate));a=max(0,a-int(.1*rate));z=min(n,z+int(.1*rate))
 row={'index':i,'id':r['id'],'input':r['input'],'reference':r['reference'],'rate':rate,'frames':n,'duration_s':n/rate,'case':r['case'],'baseline_spectral_p95_dB':sel['models']['H0']['erb_abs_dB']['p95'],'raw_rms_FS':rms(e),'raw_peak_FS':float(np.max(abs(e))),'reference_rms_dBFS':db(rms(ref)),'parameter_events_s':events,'event_plusminus50ms':fractions(mask),'elsewhere':fractions(~mask),'block_reference_level_energy_bins':bins,'maximum_gated_ratio_block':b,'optional_excerpt':{'start_frame':a,'end_frame_exclusive':z,'start_s':a/rate,'end_s':z/rate},'block_table':f'blocks-{i:03d}.csv'}
 rows.append(row)
 for kind,start,end in [('fullraw',0,n),('excerpt',a,z)]:
  names=[f'probe-{i:03d}-{kind}-{k}.wav' for k in ['u','v']]
  for name,signal in zip(names,[y[start:end],ref[start:end]]):pcm(name,rate,signal)
  trials.append({'id':r['id'],'files':names,'roles':['unchanged c655 native baseline','licensed reference'],'kind':kind+' baseline / reference'})
dump(O/'TEMPORAL.json',{'diagnostic_only':True,'no_audibility_claim':True,'selection':'Top3 baseline spectral p95; known selection data','rows':rows})
dump(O/'LISTENING-MEDIA.json',{'conversion':'PCM24; all files fixed0.5 scale, no per-file normalization or gain fitting. Primary raw native arrays retained untrimmed.','media':media})
# Reuse audited existing01 UI verbatim, replacing only data and title.
s=(O.parent/'01-musical-abx/package.py').read_text();html=s.split("html='''",1)[1].split("'''.replace",1)[0].replace('__DATA__',json.dumps(trials)).replace('Musical ABX listening','Temporal diagnostic ABX listening').replace('Blinded musical ABX','Blinded temporal ABX')
(D/'index.html').write_text(html);(D/'app-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);dump(O/'ABX-SPECS.json',trials)
print(json.dumps(rows,indent=2))
