"""Minimal public-audio fixture source preparation; no sync/build/run."""
from pathlib import Path
import difflib
import hashlib
import json

OUT=Path(__file__).resolve().parent
CANONICAL=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
H3=OUT.parent/'control-wake-catchup/h3/model.cpp'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:f.write(data)
def dump(path,value):write(path,(json.dumps(value,indent=2,allow_nan=False)+'\n').encode())


test=CANONICAL/'mpc-skin/tests/core_parity.cpp';original=test.read_text()
start=original.index('void longIdleGainRegression() {');end=original.index('\nint main()',start)
long_body=original[start:end]
short_body=long_body.replace('longIdleGainRegression','shortWakeGainRegression')
short_body=short_body.replace('const int prefix = ((rate + 127) / 128) * 128 + 128;','const int prefix = rate / 4;')
short_body=short_body.replace('// Keep the late setter off the 128-frame prefix boundary, before\n            // any nonzero input. This is still one continuous long silence.',
    '// One extra zero frame places the late setter off the prefix boundary.\n            // Total initial silence is floor(rate/4)+1, less than one second.')
short_body=short_body.replace('long-idle','short-wake').replace('Long-idle','Short-wake').replace('LONG_IDLE_GAIN_MISMATCH','SHORT_WAKE_GAIN_MISMATCH')
short_body=short_body.replace('Short-wake Gain wake must use current Gain before first audio sample',
    'Short-wake Gain target replay must match its fixed-target initial history')
assert short_body!=long_body
extended=original[:end]+'\n'+short_body+original[end:]
assert extended.count('    longIdleGainRegression();')==1
extended=extended.replace('    longIdleGainRegression();','    longIdleGainRegression();\n    shortWakeGainRegression();')
assert long_body in extended
write(OUT/'baseline/core_parity.cpp',test.read_bytes())
write(OUT/'SHORT-REGRESSION-DIFF.patch',''.join(difflib.unified_diff(original.splitlines(True),extended.splitlines(True),
    fromfile='H2/core_parity.cpp',tofile='H3/core_parity.cpp')).encode())
names=['plugins/Fatstack/src/Fatstack.cpp','plugins/Fatstack/src/FastApproxMath.h','plugins/Fatstack/src/FloatGainMapping.h',
    'plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt','mpc-skin/sync_core.py','mpc-skin/CORE-SYNC.json',
    'mpc-skin/plugins/Fatstack/src/Fatstack.cpp','mpc-skin/plugins/Fatstack/src/FatstackCore.h',
    'mpc-skin/plugins/Fatstack/src/FastApproxMath.h','mpc-skin/plugins/Fatstack/src/FloatGainMapping.h',
    'mpc-skin/plugins/Fatstack/Content/THIRD_PARTY_NOTICES.txt','mpc-skin/tests/canonical_bridge.cpp']
origins={str(CANONICAL/n):sha(CANONICAL/n)for n in names};origins[str(test)]=sha(test);origins[str(H3)]=sha(H3)
assert sha(H3)=='6992c4cf69319d091e82a9c26aaf1653ecc0df0eb93c41a1ebe97da2522765b2'
assert sha(CANONICAL/'plugins/Fatstack/src/Fatstack.cpp')=='677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6'
for label in('project','negative-project'):
    root=OUT/label
    for name in names:
        source=H3 if label=='project'and name=='plugins/Fatstack/src/Fatstack.cpp'else CANONICAL/name
        write(root/name,source.read_bytes())
    write(root/'mpc-skin/tests/core_parity.cpp',extended.encode())
dump(OUT/'SOURCE-ORIGIN.json',{'files':origins,'canonical_H2_head':'74a41459e2fe61e1b23364b6e621b45af96271ea',
    'only_test_delta_added_short_function_and_final_call':True,'existing_long_function_bytes_identical':long_body in extended,
    'H3_project_raw_core_is_candidate_but_generated_header_intentionally_still_H2_until_later_Root_sync_GO':True,
    'negative_project_raw_and_generated_core_both_exact_H2':True,
    'no_UI_artwork_assets_package_or_artifact_copied':True,'no_generator_sync_compile_or_execution':True})
print('public-audio short-wake test source',hashlib.sha256(extended.encode()).hexdigest())
print('minimal test diff',sha(OUT/'SHORT-REGRESSION-DIFF.patch'))
