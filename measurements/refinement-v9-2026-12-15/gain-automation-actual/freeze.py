#!/usr/bin/env python3
"""Freeze exact reused automation plans, inputs, artifacts and golden outputs."""
from pathlib import Path
import driver as d


def main():
    out = d.OUT
    assert not (out / 'FROZEN-BEFORE.json').exists() and not (out / 'renders').exists()
    root = out.parents[2]
    candidate = out.parent / 'gain-parameter-candidate'
    bundle = candidate / 'project/build-mac/FATSTACK_artefacts/Release/VST3/Fatstack.vst3'
    host = root / 'measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender'
    assert d.sha(bundle / 'Contents/MacOS/Fatstack') == '60dca9648164b7601dc1b03803ab8b590214eafc6c70cbbbcbbd2c8afd071eaa'
    assert d.sha(candidate / 'ARTIFACT-LOCK.json') == '3bccc5455fb0e5addfdfce7b0977a25779e6578ad952fe6056abbfca93542d00'
    assert d.sha(host) == '245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341'
    d.known.check()
    d.known.verify_outputs()
    assert len(d.records()) == 6 and len(d.jobs()) == 4
    files = d.inventory(out) | d.inventory(bundle)
    files |= d.old.read(d.old.OUT / 'FROZEN-BEFORE.json')['files']
    for record in d.records():
        for filename in [d.KNOWN / 'renders/native-h2' / record['key'],
                         d.old.path('reference', record), d.old.path('candidate-arm64', record)]:
            files[str(filename)] = d.sha(filename)
    for filename in [host, d.old.OUT / 'driver.py', d.KNOWN / 'driver.py',
        d.KNOWN / 'FROZEN-BEFORE.json', d.KNOWN / 'PREDICTIONS-FROZEN.json', d.KNOWN / 'RESULTS.json',
        candidate / 'ARTIFACT-LOCK.json', candidate / 'SOURCE-FROZEN-BEFORE-BUILD.json']:
        files[str(filename)] = d.sha(filename)
    for folder in [candidate / 'native209-build', candidate / 'project/desktop']:
        files |= d.inventory(folder)
    d.dump(out / 'FROZEN-BEFORE.json', {
        'status': 'ROOT_AUTHORIZED_REUSED_ACTUAL_AUTOMATION_REGRESSION_FROZEN_BEFORE_OUTPUTS',
        'host': str(host), 'candidate_bundle': str(bundle),
        'candidate_executable_sha256': d.sha(bundle / 'Contents/MacOS/Fatstack'),
        'files': files, 'actual_roles': d.ROLES, 'outputs_per_role': 6, 'actual_outputs': 12,
        'new_reference_outputs': 0, 'new_inputs_or_conditions': 0,
        'selected_records': d.records(), 'selected_jobs': [j['name'] for j in d.jobs()],
        'gates_per_role': ['all6actualbyteequalknownH2native', 'quiet2byteequaloldreference', 'hot4byteequalH1actual'],
        'metadata_caveat': 'Initialpublichostcachenormalizedwordsandrequestedeventwordscheckedexactly. Eventmetadataisrequestedvalues;hosteventreadbacktolerance1e-5isnotclaimedexactreadback.',
        'comparison': 'Fullraworiginalstereofloat32samples;noalignment,scalar,trim,retune,rerenderoromission.',
        'scope': 'Reusedactualregressionevidenceonly,notfreshvalidationorwholeidentity.Hotreferencefailuresremain.',
        'no_new_outputs_yet': True})
    print('Automationfreeze:', d.sha(out / 'FROZEN-BEFORE.json'), 'files:', len(files))


if __name__ == '__main__':
    main()
