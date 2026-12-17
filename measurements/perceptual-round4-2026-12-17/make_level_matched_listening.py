from pathlib import Path
import numpy as np,json,wave,hashlib
from scipy.io import wavfile
R=Path(__file__).resolve().parent;S=R/'01-musical-abx/listening';D=R/'listening-level-matched';D.mkdir(exist_ok=True);rows=[]
for i in range(12):
 clips=[];sr0=None
 for role in ['u','v','w']:
  p=S/f'clip-{i:02d}-{role}.wav';sr,a=wavfile.read(p);assert a.dtype==np.int32
  a=a.astype(np.float64)/2147483648.;assert sr0 is None or sr==sr0;sr0=sr;clips.append(a)
 target=float(np.sqrt(np.mean(clips[1]**2)));gains=[target/float(np.sqrt(np.mean(a*a))) for a in clips]
 matched=[a*g for a,g in zip(clips,gains)];common=min(1.,.9/max(float(np.max(abs(a))) for a in matched))
 for role,a,g in zip(['u','v','w'],matched,gains):
  out=D/f'clip-{i:02d}-{role}.wav';pcm=np.rint(np.clip(a*common,-1.,1.)*8388607).astype('<i4').reshape(-1)
  payload=pcm.view(np.uint8).reshape(-1,4)[:,:3].tobytes()
  with wave.open(str(out),'wb') as w:w.setnchannels(2);w.setsampwidth(3);w.setframerate(sr0);w.writeframes(payload)
  checkSr,check=wavfile.read(out);assert checkSr==sr0 and np.max(abs(check.astype(float)/2147483648.))<=.90001
  rows.append({'file':out.name,'source':str(S/out.name),'source_sha256':hashlib.sha256((S/out.name).read_bytes()).hexdigest(),'gain_for_level_matching':g,'common_headroom':common,'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'rms_after':float(np.sqrt(np.mean((check.astype(float)/2147483648.)**2)))})
html=(S/'index.html').read_text().replace('Blinded musical ABX','Level-matched musical ABX').replace('Musical ABX listening','Level-matched musical ABX listening').replace('<p id="position">','<p>Listening-only copies: each pair is matched to the reference stereo RMS with one gain shared by both channels, then common headroom is applied. These gains never enter numerical matching scores. Original raw-level ABX is available separately. No human results are prefilled.</p><p id="position">')
(D/'index.html').write_text(html);(D/'manifest.json').write_text(json.dumps({'listening_only':True,'never_used_for_primary_scores':True,'method':'Per-file one stereo-linked RMS gain to reference; common per-triple headroom, no time/frequency matching; PCM24.','files':rows},indent=2)+'\n')
for i in range(12):
 a=rows[3*i:3*i+3];assert max(x['rms_after'] for x in a)-min(x['rms_after'] for x in a)<1e-7
print('36 level-matched PCM24 WAVs validated; original ABX/raw scores untouched.')
