from pathlib import Path
import json
p=Path(__file__).resolve().parent
j=json.loads((p/'trial/RESULTS.json').read_text()); rows=j['rows']
out=[]
for r in rows:
 b=r['models']['H0']['full'];c=r['models']['H1']['full']
 out.append({'index':r['index'],'id':r['id'],'cohort':r['cohort'],'rate':r['rate'],'H0_rms':b['rms_FS'],'H1_rms':c['rms_FS'],'delta_rms':c['rms_FS']-b['rms_FS'],'H0_peak':b['peak_FS'],'H1_peak':c['peak_FS'],'delta_peak':c['peak_FS']-b['peak_FS'],'rms_relative_change':(c['rms_FS']/b['rms_FS']-1) if b['rms_FS'] else None})
(p/'RAW-ALL.json').write_text(json.dumps(out,indent=2)+'\n')
for name,items in [('largest absolute rms improvements',sorted(out,key=lambda x:x['delta_rms'])[:6]),('largest absolute rms losses',sorted(out,key=lambda x:x['delta_rms'],reverse=True)[:6]),('largest peak losses',sorted(out,key=lambda x:x['delta_peak'],reverse=True)[:6])]:
 print(name)
 for r in items:print(r)
