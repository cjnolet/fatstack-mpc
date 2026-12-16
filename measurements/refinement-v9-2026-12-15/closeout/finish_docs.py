from pathlib import Path
import json, shutil
R=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V9=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v9-2026-12-15')
shutil.copy2(V9/'gain-ui21/package-source/README.md',R/'mpc-skin/plugins/Fatstack/README.md')
p=R/'mpc-skin/UI-LAYOUT.md'
s=p.read_text()
assert s.startswith('# Local 0.2.20 integration')
intro='''# Local 0.2.21 layout

The approved main order is Gain left (x206, parameter3), Fatness middle (x470, parameter1), Color right (x729, parameter2). Screen Q-Links13–16 map to3/1/2/0: Gain/Fatness/Color/Output. Parameter IDs/order and MPC Sample Knob FX mappings remain unchanged. Gain now spans −36…+36dB; the preview's −5dB value uses31/72.

The nine-file donor is committed as07839e23e3720a9cfef8b4f24d22d90377c93a11. Its layout is applied minimally to current UI20, preserving the newer wrapper and raw209 core. Caption tiles move exactly; pixels outside those three regions and the other28 runtime PNGs match UI20. The four previews use illustrative values, including Auto GainOn; the actual default staysOff.

Native/ARM builds and local skin/integration tests pass. UI21 is not hardware validated, installed or published. See [current integration](INTEGRATION.md) and [layout audit](../measurements/refinement-v9-2026-12-15/gain-ui21/LAYOUT-AUDIT.json). All sections below retain historical layout/version provenance; their positions and Q-Links describe their original release.

'''
p.write_text(intro+s)
p=R/'docs/MODEL-V2.md';s=p.read_text()
needle='# FATSTACK 0.2 response model\n'
assert s.startswith(needle)
s=s.replace(needle,needle+'\nCurrent status: raw0.2.9 corrects Gain to −36…+36dB and preserves decoded Gain targets through the desktop adapter. The [Gain report](../measurements/refinement-v9-2026-12-15/README.md) records validation and remaining errors. The [reference matching policy](REFERENCE-MATCHING-POLICY.md) supersedes historical static-control requirements discussed below; all supported measured reference behavior is now the target.\n',1)
s=s.replace('Gain remains an input control with the existing -24..+24 dB range. Independent measurements support the reference\'s normalized Gain mapping of approximately -36..+36 dB; the overlapping range is used for comparisons.', 'Gain remains an input control and now spans −36…+36dB in raw0.2.9. Earlier versions used −24…+24dB and restricted displayed-value comparisons to the overlap; the v9 correction validates equal normalized positions across the wider span.')
p.write_text(s)
# Add spaces in newly written live prose without changing frozen source/evidence.
replacements={'Default4x':'Default 4x','all39':'all 39','all17':'all 17','validated raw0.2.9':'validated raw 0.2.9','raw0.2.9':'raw 0.2.9','raw0.2.8':'raw 0.2.8','only41/42':'only 41/42','pass1e−6FS':'pass 1e−6 FS','bitwise identical. The remaining startup':'bitwise identical. The remaining startup'}
for rel in ['docs/USER_GUIDE.md','docs/REFERENCE-MATCHING-POLICY.md','mpc-skin/INTEGRATION.md','mpc-skin/CORE-SHARING.md','mpc-skin/CANDIDATE-UI21.md']:
 p=R/rel;s=p.read_text()
 for a,b in replacements.items():s=s.replace(a,b)
 p.write_text(s)
p=R/'mpc-skin/INTEGRATION.json';m=json.loads(p.read_text())
c=m['current_local_integration'];c['wrapper_info_version']=221;c['root_dsp_info_version']=209
c['wrapper_sha256']='34026ad38ceab9428d5bdb0e7c5368da04368eae6c5e9c39d5e5eb0bb1ac08dd'
c['source_checkpoint_base_commit']='1c395691d314054e343bd14843034448789d2838'
c['qlinks_13_to_16_parameter_indices']=[3,1,2,0]
c['MPC_Sample_KnobFX_mapping_unchanged']=True
c['parameter_ids_order_and_CnFs_UID_unchanged']=True
p.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
print('Completed layout, package README and model status documentation.')
