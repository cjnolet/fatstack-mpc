"""Future Root-authorized source freeze only; no compiler/native/audio call."""
from pathlib import Path
import recurrence_only as r

OUT=Path(__file__).resolve().parent
p=r.read(OUT/'AUDIO-SOURCE-PREPARATION-v2.json')
a=r.read(OUT/'ROOT-GO-audio-freeze.json')
assert a['authorized']is True and a['Root_reviewed_source']is True
assert a['source_preparation_sha256']==r.sha(OUT/'AUDIO-SOURCE-PREPARATION-v2.json')
assert a['canonical_head']=='74a41459e2fe61e1b23364b6e621b45af96271ea'
r.verify(p['files']);runtime=r.check()
assert not(OUT/'renders').exists()and not(OUT/'inputs').exists()
assert not(OUT.parent/'h3/render.dylib').exists()
r.dump(OUT/'AUDIO-SOURCE-FROZEN.json',{'files':p['files'],
    'canonical_head':a['canonical_head'],'source_preparation_sha256':r.sha(OUT/'AUDIO-SOURCE-PREPARATION-v2.json'),
    'Root_GO_sha256':r.sha(OUT/'ROOT-GO-audio-freeze.json'),'runtime':runtime,
    'no_new_prediction_or_reference_yet':True,'one_H3_model_only':True})
print('AUDIO source freeze',r.sha(OUT/'AUDIO-SOURCE-FROZEN.json'))
