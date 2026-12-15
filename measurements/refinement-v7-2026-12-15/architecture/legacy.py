#!/usr/bin/env python3
"""Crossarch own candidate versus 616 preexisting ARM recordings; no new reference."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,struct,subprocess
import numpy as np
from scipy.io import wavfile
import run as api
OUT=Path(__file__).resolve().parent
def main():
 api.check();matrix_path=api.FRESH/'actual-vst/MATRIX-EXPECTED.json';matrix=json.loads(matrix_path.read_text());rr=matrix['records']
 assert len(rr)==616
 deps={str(matrix_path):api.sha(matrix_path),str(Path(__file__)):api.sha(__file__)}
 groups={g['name']:g for g in matrix['groups']}
 for g in groups.values():deps[g['plan']]=api.sha(g['plan'])
 for arch in ['arm64','x86_64']:
  d=OUT/'build'/('local-decode-'+arch)
  for p in d.iterdir():
   if p.is_file():deps[str(p)]=api.sha(p)
 for r in rr:
  deps[r['input']]=api.sha(r['input']);assert deps[r['input']]==r['input_sha256']
  p=api.FRESH/'actual-vst/generated-renders'/('candidate-matrix-'+r['group'])/r['case']/r['probe'];deps[str(p)]=api.sha(p)
 api.dump(OUT/'LEGACY-FROZEN-BEFORE.json',{'files':deps,'scope':'616 preexisting own ARM golden recordings; no reference render/read, no fitting; exact bytes required on both architectures.'})
 inp=OUT/'legacy-binary-input';inp.mkdir()
 for r in rr:
  g=groups[r['group']];plan=json.loads(Path(g['plan']).read_text());case=next(c for c in plan['cases'] if c['name']==r['case'])
  rate,x=wavfile.read(r['input']);assert rate==r['rate'];names=('Output','Fatness','Color','Gain');v=np.array([case['parameters'][n] for n in names],np.float32);events=case.get('events',[])
  b=struct.pack('<iid',len(x),r['block'],float(rate))+v.tobytes()+struct.pack('<i',len(events))
  for e in events:
   for n,value in e['parameters'].items():v[names.index(n)]=value
   b+=struct.pack('<i',e['frame'])+v.tobytes()
  b+=np.ascontiguousarray(x,dtype=np.float32).tobytes();(inp/(r['group']+'-'+r['case']+'-'+r['probe'][:-4]+'.bin')).write_bytes(b)
 def one(job):
  r,arch=job;name=r['group']+'-'+r['case']+'-'+r['probe'][:-4];d=OUT/'legacy-renders'/arch;d.mkdir(parents=True,exist_ok=True);zpath=d/(name+'.f32')
  exe=OUT/'build'/('local-decode-'+arch)/'render';command=['/usr/bin/arch','-'+arch,str(exe),str(inp/(name+'.bin')),str(zpath)]
  p=subprocess.run(command,text=True,capture_output=True);assert p.returncode==0,(command,p.stderr)
  p=api.FRESH/'actual-vst/generated-renders'/('candidate-matrix-'+r['group'])/r['case']/r['probe'];rate,y=wavfile.read(p);assert rate==r['rate']
  assert hashlib.sha256(y.tobytes()).hexdigest()==r['expected_audio_sha256']
  z=np.fromfile(zpath,np.float32).reshape(y.shape);e=z.astype(float)-y.astype(float)
  return {k:r[k] for k in ['group','rate','block','case','probe']}|{'arch':arch,'audio_sha256':hashlib.sha256(z.tobytes()).hexdigest(),'expected_audio_sha256':r['expected_audio_sha256'],'exact':z.tobytes()==y.tobytes(),'samples':z.size,'max_abs':float(np.max(abs(e))),'rmse':float(np.sqrt(np.mean(e*e)))}
 with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(one,[(r,a) for r in rr for a in ['arm64','x86_64']]))
 for p,digest in deps.items():assert api.sha(p)==digest,p
 api.dump(OUT/'LEGACY-RESULTS.json',{'all_dependencies_unchanged':True,'rows':rows})
 for arch in ['arm64','x86_64']:
  rows2=[r for r in rows if r['arch']==arch];print(arch,len(rows2),'exact',sum(r['exact'] for r in rows2),'max',max(r['max_abs'] for r in rows2),'samples',sum(r['samples'] for r in rows2),flush=True)
if __name__=='__main__':main()
