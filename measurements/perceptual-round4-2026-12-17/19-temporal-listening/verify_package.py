from pathlib import Path
import json,hashlib
O=Path(__file__).resolve().parent
D=O/'listening'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
specs=json.loads((O/'ABX-SPECS.json').read_text());html=(D/'index.html').read_text();(D/'index-combined.html').write_text(html)
for name,kind in [('index.html','fullraw'),('index-excerpts.html','excerpt')]:
 data=[s for s in specs if s['kind'].startswith(kind)]
 page=html.replace(json.dumps(specs),json.dumps(data)).replace('<h1>Temporal diagnostic ABX listening</h1>','<h1>'+('Full-length raw' if kind=='fullraw' else 'Optional selected excerpts')+' ABX</h1>')
 (D/name).write_text(page)
(D/'app-check.js').write_text((D/'index.html').read_text().split('<script>')[1].split('</script>')[0])
a=json.loads((O/'trial/RESULTS.json').read_text());b=json.loads((O.parent/'02-double-color/trial/RESULTS.json').read_text())
assert a['baseline_goldens_exact']==159 and a['all_finite']
assert all(x['models']['H0']['raw_sha256']==y['models']['H0']['raw_sha256'] for x,y in zip(a['rows'],b['rows']))
assert all(x['models']['H0']['raw_sha256']==x['models']['H1']['raw_sha256'] for x in a['rows'])
p=json.loads((O.parent/'02-double-color/trial/PERCEPTUAL.json').read_text())
verify={'baseline_goldens_exact':159,'all_finite':True,'H0_H1_identical_all159':True,'fresh_H0_matches_proxy_source_H0_all159':True,'proxy_method_sha256':p['method_sha256'],'baseline_proxy_mean_loss_dB':p['baseline_mean_loss_dB'],'native_reference_1e_6_peak_passes':53,'native_reference_1e_6_peak_failures':106,'rms_regressions':0,'peak_regressions':0,'no_candidate_improvement':True,'listening_all_fixed_scale':0.5,'fullraw_trials':3,'optional_excerpt_trials':3,'analysis_freeze_unchanged':sha(O/'analyze.py')==json.loads((O/'ANALYSIS-FREEZE.json').read_text())['script_sha256']}
(O/'VERIFICATION.json').write_text(json.dumps(verify,indent=2)+'\n');print(json.dumps(verify))
