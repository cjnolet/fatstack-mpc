from pathlib import Path
import json,hashlib
import numpy as np
p=Path(__file__).resolve().parent/'trial-complete'
results=json.loads((p/'RESULTS.json').read_text())
records=json.loads((p/'RECORDS.json').read_text())
index=[]
for i,r in enumerate(records):
    a=np.load(p/'audio/H0'/f'{i:03}.npy'); b=np.load(p/'audio/H1'/f'{i:03}.npy')
    index.append({'index':i,'id':r['id'],'cohort':r['cohort'],'source_index':r.get('source_index'),'shape':list(a.shape),'dtype':str(a.dtype),'H0':str(p/'audio/H0'/f'{i:03}.npy'),'H1':str(p/'audio/H1'/f'{i:03}.npy'),'words_changed':int(np.count_nonzero(a.view(np.uint32)!=b.view(np.uint32)))})
(p/'ARRAY-INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
audit={'records':len(records),'main114_H0_golden_exact':results['baseline_goldens_exact'],'unchanged_shared':sum(q['words_changed']==0 for q in index if not q['cohort'].startswith('offrate')),'shared_count':sum(not q['cohort'].startswith('offrate') for q in index),'anchor_controls_exact':sum(q['words_changed']==0 for q in index if q['cohort']=='offrate-anchor'),'offanchor_count':sum(q['cohort']=='offrate-test' for q in index),'all_regression_indices':[q['index'] for q in results['rows'] if not q['nonregression']]}
(p/'AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
assert audit['main114_H0_golden_exact']==114 and audit['unchanged_shared']==141 and audit['anchor_controls_exact']==8
print(json.dumps(audit))
