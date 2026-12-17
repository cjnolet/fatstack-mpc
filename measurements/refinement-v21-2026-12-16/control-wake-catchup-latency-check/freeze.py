"""Future Root-reviewed source freeze only; no native or numeric execution."""
from pathlib import Path
import common as c

p=c.read(c.OUT/'SOURCE-PREPARATION.json');a=c.read(c.OUT/'ROOT-GO-freeze.json')
assert a['authorized']is True and a['Root_reviewed_source']is True
assert a['source_preparation_sha256']==c.sha(c.OUT/'SOURCE-PREPARATION.json')
c.verify(p['files'])
assert not(c.OUT/'renders').exists()and not(c.OUT/'workers').exists()
c.dump(c.OUT/'SOURCE-FROZEN.json',{'files':p['files'],'source_preparation_sha256':c.sha(c.OUT/'SOURCE-PREPARATION.json'),
    'Root_GO_sha256':c.sha(c.OUT/'ROOT-GO-freeze.json'),'latency_pairs':54,'native_recordings':108,
    'artifact_binding_sha256':c.sha(c.OUT/'ARTIFACT-BINDING.json'),'H3_binding_explicit_not_old_H2_role_relabel':True,
    'no_native_numerical_or_reference_execution_before_freeze':True})
print('latency adapter source freeze',c.sha(c.OUT/'SOURCE-FROZEN.json'))
