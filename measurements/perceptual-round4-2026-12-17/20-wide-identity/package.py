from pathlib import Path
import json,hashlib,wave,re
import numpy as np
from scipy.io import wavfile
O=Path(__file__).resolve().parent;F=O/'fresh';D=O/'listening';D.mkdir(exist_ok=True)
records=json.loads((F/'RECORDS.json').read_text());trials=[];media=[]
for i,r in enumerate(records):
 sr,y=wavfile.read(F/f"wrapper-{r['rate']}"/r['name']/Path(r['input']).name);rr,ref=wavfile.read(r['reference']);assert sr==rr
 names=[f'clip-{i:02d}-{k}.wav' for k in ['u','v']]
 for name,a in zip(names,[y,ref]):
  assert np.isfinite(a).all() and np.max(abs(a*.5))<1
  q=np.rint(a.astype(float)*.5*8388607).astype(np.int32).ravel();b=((q[:,None]>>np.array([0,8,16]))&255).astype(np.uint8).tobytes();p=D/name
  with wave.open(str(p),'wb') as w:w.setnchannels(2);w.setsampwidth(3);w.setframerate(sr);w.writeframes(b)
  with wave.open(str(p),'rb') as w:assert w.getnframes()==len(a) and w.getnchannels()==2 and w.getsampwidth()==3 and w.getframerate()==sr
  media.append({'file':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'frames':len(a),'rate':sr,'peak_before_fixed_half_scale':float(np.max(abs(a)))})
 trials.append({'id':r['id'],'files':names,'roles':['actual Fatstack Wide Experimental VST3','licensed reference'],'kind':'actual private wide VST3 / licensed reference, complete fresh record'})
html=(O.parent/'01-musical-abx/listening/index.html').read_text();start=html.index('const specs=');end=html.index(';let deck=',start);html=html[:start]+'const specs='+json.dumps(trials)+html[end:];html=html.replace('Blinded musical ABX','Actual wide VST3 blinded ABX').replace('Musical ABX listening','Actual wide VST3 fresh ABX');html=html.replace('<p id="position">','<p>Eight complete fresh records include both rates, expanded endpoints, physical overlap and hot automation failures. Every listening file uses the same fixed 0.5 stereo gain for headroom and PCM24 encoding. Raw float32 primary measurements remain unchanged. No time shift, trimming, per-file gain or level matching is applied.</p><p id="position">')
(D/'index.html').write_text(html);(D/'app-check.js').write_text(html.split('<script>')[1].split('</script>')[0]);(O/'LISTENING-MEDIA.json').write_text(json.dumps({'source':'Actual private wide VST3 vs licensed reference fresh8','common_gain':.5,'format':'stereo PCM24; full length; no per-file normalization, fitting, alignment, or trim','listener_results':'None; no answers prefilled','reused_page':str(O.parent/'01-musical-abx/listening/index.html'),'trials':trials,'media':media},indent=2)+'\n');print(json.dumps({'trials':len(trials),'wavs':len(media),'all_PCM24_headers_valid':True,'max_source_peak':max(m['peak_before_fixed_half_scale'] for m in media)}))
