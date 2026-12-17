from pathlib import Path
import json
from local_runner import trial,sha
O=Path(__file__).resolve().parent
p=json.loads((O/'ANALYSIS-RULE-FROZEN.json').read_text());p['outer_script_sha256']=sha(__file__);p['analysis_rule_sha256']=sha(O/'ANALYSIS-RULE-FROZEN.json')
trial(O/'trial',(O.parent/'shared/baseline.cpp').read_text(),p)
