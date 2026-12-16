from pathlib import Path
import copy,hashlib,json,subprocess
R=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
BASE=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build')
D=BASE/'deployments/fatstack-0.2.21-ep1knep5'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def change(rel,a,b):
    p=R/rel;s=p.read_text();assert s.count(a)==1,(rel,a);p.write_text(s.replace(a,b))
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='30ac3e959d77d0dabc5dd3a1bf74b753a89833ea'
assert not subprocess.check_output(['git','status','--porcelain'],cwd=R)
installation=json.loads((D/'INSTALLATION-VERIFIED.json').read_text())
backup=json.loads((D/'BACKUP-VERIFIED.json').read_text())
assert installation['status']=='PASS' and installation['app_restarted'] and len(installation['installed_files'])==37
assert installation['source_commit']=='30ac3e959d77d0dabc5dd3a1bf74b753a89833ea'
assert installation['package_sha256']=='5914e1447ed1f32d1872678c65f731e8c2c84ab0b376821e05d68532226b5eee'
assert sha(Path(backup['archive']))==backup['sha256']
record={
 'version':'0.2.21','raw_core_version':'0.2.9','source_commit':installation['source_commit'],
 'scope':'Historical deployment completed in the preceding user-authorized install turn; refinement-v10 performs no device operations.',
 'device':{'model':'MPC XL','address':'192.168.1.20','os':'3.11.0.12','drive':'Samsung USB','plugin_folder':'/media/Samsung USB/VST2 Plugins/FreqHeads - VST - Fatstack'},
 'tool':'Official MPC SDK tools/mpc_remote.py (export, update, list, restart)',
 'package_sha256':installation['package_sha256'],
 'authorization':{'install':'User: Please install on my mpc','restart':'User: Project saved—restart now, after the completed installation.'},
 'backup':{'previous_version':'0.2.18','archive_sha256':backup['sha256'],'files':backup['file_count'],'retained_locally':True},
 'installation':{'official_copy_file_sizes_verified':37,'official_export_file_sha256_verified':37,'installed_files':installation['installed_files'],
   'installed_folder_case_transition':'FATSTACK to Fatstack on the existing exFAT Samsung USB drive; exactly one listed Fatstack entry after install/restart.'},
 'restart':{'exit_code':0,'result':'running again','post_restart_listed_version':'0.2.21'},
 'hardware_UI_audio_and_performance_feedback':'pending; file integrity and running service do not establish editor touch behavior or sonic identity',
 'runtime_source_unchanged_by_refinement_v10':True,
 'local_receipt_sha256':sha(D/'INSTALLATION-VERIFIED.json'),
 'local_backup_receipt_sha256':sha(D/'BACKUP-VERIFIED.json'),
 'binary_release_or_catalog_publication':False}
p=R/'mpc-skin/integration-v0221/deployment.json';assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(record,indent=2)+'\n')
change('README.md',
 'No 0.2.21 device installation or binary release was performed here.',
 'The exact 0.2.21 package was subsequently installed on the user\'s MPC XL (OS 3.11.0.12): all 37 plugin file hashes verified, followed by a user-approved app restart. Editor/audio feedback remains pending; [deployment record](mpc-skin/integration-v0221/deployment.json). No binary release was published.')
p=R/'README.md';s=p.read_text();s+='''
## Latest reference investigation

Iteration10 retains raw0.2.9/MPC0.2.21. Two compressor candidates failed complete-record regression gates and were rejected. New paired measurements constrain the active-compression difference, but improvements in a diagnostic or one startup case did not generalize to hot Gain automation and Color. No replacement DSP is released or installed. See [the investigation and all retained failures](measurements/refinement-v10-2026-12-15/README.md).
''';p.write_text(s)
change('mpc-skin/README.md',
 'This build has not been installed or published.',
 'This exact build was subsequently installed on Samsung USB in the user\'s MPC XL and its app restarted with explicit approval. All37 device file hashes matched the tested package; [deployment record](integration-v0221/deployment.json). Hardware UI/audio feedback remains pending, and no binary release was published.')
change('mpc-skin/README.md',
 'This checkpoint performs no device deployment or publication.',
 'The build/validation checkpoint preceded the separately authorized installation recorded above. The subsequent refinement-v10 candidates were rejected; they do not replace this installed build.')
change('mpc-skin/INTEGRATION.md',
 'The exact package remains local. UI0.2.18 hardware feedback is historical and does not validate UI21. No device installation/restart, binary release or catalog publication was performed.',
 'The build checkpoint initially retained this exact package locally. In a subsequent explicit install request, it was installed on Samsung USB in MPC XL OS3.11.0.12; all37 exported device files matched package hashes, and the user approved a successful app restart. UI/audio feedback for0.2.21 remains pending. See [the deployment record](integration-v0221/deployment.json). No binary release or catalog publication was performed. Refinement-v10 accepts no DSP change.')
change('mpc-skin/CANDIDATE-UI21.md',
 'This build has not been installed, restarted or published and is not claimed sonically identical to the reference.',
 'It was subsequently installed and the MPC app restarted with explicit user approval; [deployment record](integration-v0221/deployment.json). UI/audio feedback remains pending. It has not been published as a binary release and is not claimed sonically identical to the reference.')
change('mpc-skin/UI-LAYOUT.md',
 'UI21 is not hardware validated, installed or published.',
 'UI21 was subsequently installed with a user-approved restart; all37 device file hashes verify, while hardware UI/audio feedback remains pending. See [deployment record](integration-v0221/deployment.json). No binary release was published.')
change('docs/USER_GUIDE.md',
 'its hardware behavior remains untested.',
 'the exact package was subsequently installed with a user-approved app restart, and its hardware UI/audio feedback remains pending ([deployment record](../mpc-skin/integration-v0221/deployment.json)).')
p=R/'docs/REFERENCE-MATCHING-POLICY.md';s=p.read_text()
needle='The other chat owns MPC UI, catalog publication and device feedback. Do not\ninstall or restart the MPC from this work stream.'
assert needle in s
s=s.replace(needle,'The other chat owns MPC UI, catalog publication and device feedback. Device\ninstallation/restart requires an explicit instruction for that action and build.\nThe user subsequently requested the exact0.2.21 installation here and approved\nrestart after saving; see mpc-skin/integration-v0221/deployment.json. That completed\nauthorization does not cover a new candidate or automatic future updates.')
s+='''
Iteration10 rejects detector-input rounding and the standard-log compressor
candidate under their original complete-record gates. The latter improves a
startup case and isolated reduction constraints but regresses hot automation,
Color and temporal conditions. Keep raw209/MPC0.2.21; do not promote from a
diagnostic improvement alone. The new all-float reduction constraints remain
conditional on their documented reference graph, not observations of private
reference state. Complete raw scoring, all failed gates and lossless evidence
storage remain mandatory. See measurements/refinement-v10-2026-12-15/README.md.
''';p.write_text(s)
p=R/'mpc-skin/INTEGRATION.json';m=json.loads(p.read_text())
assert m['current_local_integration']['version']=='0.2.21'
m['latest_recorded_device_deployment']={
 'version':'0.2.21','source_commit':record['source_commit'],'record':'integration-v0221/deployment.json',
 'package_sha256':record['package_sha256'],'verified_device_file_hashes':37,'restart':'running again after explicit user approval',
 'hardware_UI_audio_feedback':'pending','refinement_v10_device_operations':False}
m['record_scope']='Top-level legacy deployment fields and current_local_integration retain their original source/build snapshots. latest_recorded_device_deployment records the subsequent user-approved device update; research candidates are not automatic device updates.'
m['current_local_integration']['subsequent_deployment_record']='integration-v0221/deployment.json'
m['latest_reference_research']={'iteration':10,'evidence':'../measurements/refinement-v10-2026-12-15/README.md',
 'accepted_DSP_change':False,'raw_core_version_retained':'0.2.9','MPC_version_retained':'0.2.21',
 'standard_log_candidate':'Rejected:6/9 full-record selection gates pass; startup improves while hot automation/Color/temporal regress.',
 'whole_plugin_sonic_identity_established':False}
p.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
print('Updated current docs and added a redacted historical deployment record; runtime files untouched.')
