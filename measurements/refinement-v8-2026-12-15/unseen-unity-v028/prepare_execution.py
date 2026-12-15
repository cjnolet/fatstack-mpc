#!/usr/bin/env python3
"""Create the corrected driver/bridge from closed, reviewed own-source evidence.

This preparation does not bind artifacts, load DSP or generate output audio.
"""
import ast
import difflib
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
PRIOR=OUT.parent/'unseen-scalar-v028'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    original=(PRIOR/'driver.py').read_text()
    assert sha(PRIOR/'driver.py')=='81bff041466163743020df3484e6059e5972906dab784ea6b6f72427bb96b42e'
    text=original
    def once(before,after):
        nonlocal text
        assert text.count(before)==1,before
        text=text.replace(before,after)
    def function(name,replacement):
        nodes={node.name:node for node in ast.parse(text).body if isinstance(node,ast.FunctionDef)}
        once(ast.get_source_segment(text,nodes[name]),replacement.strip())
    once("FROZEN_SHA = '8dd4f491a4de0e37b9a422157247e69214ebcc50b1abbd3714e082bff30b9872'",
         "FROZEN_SHA = (hashlib.sha256((OUT / 'FROZEN-BEFORE.json').read_bytes()).hexdigest()\n"
         "              if (OUT / 'FROZEN-BEFORE.json').exists() else None)\n"
         "INPUT_PLAN_SHA = '3ac8d387f2bec2a18f81b8034f7b76e5b3386991f41ca5b6d641b491cba0119a'\n"
         "PLANREV1_SHA = '0811ff03ba8b436c6c8cfc8924b04a703e8ec6e58f94a2523b325a13a96b467f'\n"
         "SELECTOR_SHA = 'de382270ed5b7331a74b62c537a396af42ca3bc67e43dd56b3ba8ae3f5e6fe24'")
    function('check_base','''
def check_base():
    assert FROZEN_SHA is not None
    assert sha(OUT / 'FROZEN-BEFORE.json') == FROZEN_SHA
    frozen = read(OUT / 'FROZEN-BEFORE.json')
    assert frozen['original_input_plan_sha256'] == INPUT_PLAN_SHA
    assert frozen['planrev1_sha256'] == PLANREV1_SHA
    assert frozen['selector_sha256'] == SELECTOR_SHA
    verify_files(frozen['files'])
    for name, target in frozen['bus_input_symlinks'].items():
        assert os.readlink(name) == target
    return frozen
''')
    function('jobs','''
def jobs():
    assert sha(OUT / 'PLAN-SELECTOR-REV1.json') == SELECTOR_SHA
    selector = read(OUT / 'PLAN-SELECTOR-REV1.json')
    assert selector['selected_revision'] == 1 and selector['conditions_per_role'] == 102
    result = []
    for entry in selector['jobs']:
        reference_plan = OUT / entry['reference_plan']
        fatstack_plan = OUT / entry['fatstack_and_native_plan']
        assert reference_plan.resolve().parent == (OUT / 'planrev1').resolve()
        assert fatstack_plan.resolve().parent == (OUT / 'planrev1').resolve()
        result.append({'suite': entry['suite'], 'rate': entry['rate'], 'block': entry['block'],
                       'name': f"{entry['suite']}-{entry['rate']}-b{entry['block']}",
                       'input': OUT / entry['input'], 'fatstack_plan': fatstack_plan,
                       'reference_plan': reference_plan})
    assert [(j['rate'], j['suite'], j['block']) for j in result] == [
        (rate, suite, block) for rate in RATES for suite, block in [('main',128),('odd',63),('odd',65)]]
    return result
''')
    once("STATIC_C0 = {'F0_C0_G0', 'F0_C0_Gn1137', 'F0_C0_Gp583',\n             'F317_C0_Gn279', 'F863_C0_Gp237'}",
         "STATIC_C0 = {'F0_C0_G0', 'F0_C0_Gn1079', 'F0_C0_Gp617',\n             'F283_C0_Gn311', 'F917_C0_Gp183'}")
    function('expected_public_normalized','')
    once("expected = (np.float32(normalized) if role == 'reference' else\n                    expected_public_normalized(normalized, NAMES.index(name)))",
         'expected = np.float32(normalized)')
    once("assert np.isclose(row['peak'], peak, rtol=1e-12, atol=1e-18)",
         "assert bits(row['peak']) == bits(peak), (row['peak'], peak)")
    once("assert metadata['plugin_name'] == ('SausageFattener' if role == 'reference' else 'FATSTACK')\n    version = '1.4.1.0' if role == 'reference' else '0.2.7' if role == 'old-arm64' else '0.2.8'\n    assert metadata['plugin_version'] == version",
         "expected_metadata = frozen['actual_expected_metadata'][role]\n    assert metadata['plugin_name'] == expected_metadata['plugin_name']\n    assert metadata['plugin_version'] == expected_metadata['plugin_version']")
    assert text.count('2.65')==2 and text.count('+ 29')==2
    text=text.replace('2.65','2.79').replace('+ 29','+ 37')
    text=text.replace('# Fresh scalar v0.2.8 validation','# Fresh unity v0.2.8 validation')
    once("'C0_gate': 'Five static Color=0 cases only,15main audio conditions/rate; combined_events excluded.',",
         "'C0_gate': 'Five static Color=0 cases only,15main audio conditions/rate; combined_events excluded.',\n"
         "        'plan_selector_sha256': SELECTOR_SHA, 'plan_revision_sha256': PLANREV1_SHA,\n"
         "        'metadata_corrections_upfront': 'Exact peak float32 word and requested public host-cache normalized float32 words.',")
    ast.parse(text)
    with (OUT/'driver.py').open('x') as stream:stream.write(text)
    patch=''.join(difflib.unified_diff(original.splitlines(keepends=True),text.splitlines(keepends=True),
                                     fromfile='closed-scalar-driver.py',tofile='fresh-unity-driver.py'))
    with (OUT/'driver-lineage.patch').open('x') as stream:stream.write(patch)
    old_manifest=json.loads((PRIOR/'CHECKPOINT-MANIFEST.json').read_text())
    bridge=PRIOR/'native-bridge.cpp'
    assert sha(bridge)==old_manifest['files']['native-bridge.cpp']
    with (OUT/'native-bridge.cpp').open('xb') as stream:stream.write(bridge.read_bytes())
    provenance={'source_driver':str(PRIOR/'driver.py'),'source_driver_sha256':sha(PRIOR/'driver.py'),
                'new_driver_sha256':sha(OUT/'driver.py'),'new_driver_patch_sha256':sha(OUT/'driver-lineage.patch'),
                'bridge_source':str(bridge),'bridge_sha256':sha(bridge),
                'scope':'Correct proven metadata semantics upfront; selectedplanrev1 only; newframecounts/staticC0names/identityfromboundmetadata. Original raw metric/summarize/analyze acceptance arithmetic unchanged.',
                'no_binding_loading_processing_or_audio_outputs':True}
    with (OUT/'DRIVER-PREPARATION.json').open('x') as stream:stream.write(json.dumps(provenance,indent=2)+'\n')
    print(json.dumps(provenance,indent=2))


if __name__=='__main__':main()
