#!/usr/bin/env python3
"""Source-only UI21 assembly. Frozen inputs and original checkouts stay read-only."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,shutil,subprocess

OUT=Path(__file__).resolve().parent
STAGING=OUT.parents[2]
UI20=STAGING/'measurements/refinement-v8-2026-12-15/ui20-integration/project'
RAW=OUT.parent/'gain-range-candidate/project'
SIDE=Path('/Users/cnolet/.codex/worktrees/fatstack-gain-left/FATSTACK')
PROJECT=OUT/'project'
LAYOUT=['mpc-skin/build_skin.py','mpc-skin/tests/skin_regressions.py',
 'mpc-skin/plugins/Fatstack/skins/TUI.json','mpc-skin/plugins/Fatstack/skins/Q-Links.json',
 'mpc-skin/plugins/Fatstack/skins/artwork-background.png',
 'mpc-skin/skin-preview.png','mpc-skin/clipping-preview.png',
 'mpc-skin/mix-popup-preview.png','mpc-skin/oversampling-popup-preview.png']

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def patch(path,old,new,count=1):
 text=path.read_text();assert text.count(old)==count,(path,old,text.count(old));path.write_text(text.replace(old,new))
def tree(src,dest):
 for root,dirs,files in os.walk(src):
  dirs[:]=[d for d in dirs if d not in ['build','build-mac','dist','cache','__pycache__','.git']]
  for name in files:
   p=Path(root)/name
   if p.suffix not in ['.h','.cpp','.py','.json','.md','.png','.txt','.otf','.ttf'] and name!='LICENSE':continue
   q=dest/p.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)

def main():
 a=argparse.ArgumentParser();a.add_argument('--helper',type=Path,required=True);args=a.parse_args()
 assert not PROJECT.exists();assert args.helper.name=='FloatGainMapping.h' and args.helper.is_file()
 source_pins={str(SIDE/p):sha(SIDE/p) for p in LAYOUT}
 source_pins.update({str(RAW/p):sha(RAW/p) for p in ['plugins/Fatstack/src/Fatstack.cpp','plugins/Fatstack/src/FastApproxMath.h','plugins/Fatstack/plugin.json','desktop/PluginProcessor.cpp','desktop/CMakeLists.txt']})
 source_pins[str(args.helper)]=sha(args.helper)
 PROJECT.mkdir(parents=True)
 for folder in ['mpc-skin','docs','desktop','plugins/Fatstack']:
  tree(UI20/folder,PROJECT/folder)
 for name in ['LICENSE','README.md']:shutil.copy2(UI20/name,PROJECT/name)
 # New raw core and raw metadata are exactly the range-only source snapshot.
 for folder in ['plugins/Fatstack','desktop']:tree(RAW/folder,PROJECT/folder)
 shutil.copy2(args.helper,PROJECT/'plugins/Fatstack/src/FloatGainMapping.h')
 for rel in LAYOUT:shutil.copy2(SIDE/rel,PROJECT/rel)
 s=PROJECT/'mpc-skin'
 patch(s/'build_skin.py',"3: (19/48, '-5.0 dB')","3: (31/72, '-5.0 dB')")
 sync=s/'sync_core.py'
 patch(sync,"'plugins/Fatstack/src/FastApproxMath.h': (project / 'src/FastApproxMath.h').read_bytes(),","'plugins/Fatstack/src/FastApproxMath.h': (project / 'src/FastApproxMath.h').read_bytes(),\n        'plugins/Fatstack/src/FloatGainMapping.h': (project / 'src/FloatGainMapping.h').read_bytes(),")
 wrapper=s/'plugins/Fatstack/src/Fatstack.cpp'
 patch(wrapper,'#include "FatstackCore.h"','#include "FatstackCore.h"\n#include "FloatGainMapping.h"')
 patch(wrapper,'info.version = 220;','info.version = 221;')
 patch(wrapper,'floatParam("gain", "Gain", -24, 24, 0, "dB", 1)','floatParam("gain", "Gain", -36, 36, 0, "dB", 1)')
 patch(wrapper,'void parameters(float fatness, float color, float gain) {','void parameters(float fatness, float color, float gainNormalised) {')
 patch(wrapper,'core.set(3, gain);','core.setNormalised(3, gainNormalised);')
 patch(wrapper,'engine.parameters(safe(1), safe(2), safe(3));','engine.parameters(safe(1), safe(2), getNormalised(3));')
 patch(wrapper,'const float fatness = safe(1), color = safe(2), gain = safe(3);','const float fatness = safe(1), color = safe(2), gain = getNormalised(3);')
 migration=(OUT/'legacy_gain_migration.inc').read_text()
 patch(wrapper,'namespace {\nVstIntPtr fatstackSkinDispatcher',migration+'\nnamespace {\nVstIntPtr fatstackSkinDispatcher')
 patch(wrapper,'    VstIntPtr result = 0;','    const auto legacyGain = opcode == effSetChunk\n        ? fatstackState::legacyGainRepair(data, value) : fatstackState::GainRepair{};\n    VstIntPtr result = 0;')
 patch(wrapper,'    if (skin && opcode == effOpen)', '    if (plugin && opcode == effSetChunk && result != 0 && legacyGain.apply)\n        plugin->setNormalised(3, fatstackParameters::gainNormalised(legacyGain.plain));\n    if (skin && opcode == effOpen)')
 metadata=s/'plugins/Fatstack/plugin.json';m=json.loads(metadata.read_text());assert m['version']=='0.2.20';m['version']='0.2.21';dump(metadata,m)
 # Extend parity to preserve the same exact incoming normalized Gain words.
 bridge=s/'tests/canonical_bridge.cpp'
 patch(bridge,'void canonical_reset(void* instance)', 'void canonical_set_normalised(void* instance, int index, float normalised) {\n    static_cast<Fatstack*>(instance)->setNormalised(index, normalised);\n}\nvoid canonical_reset(void* instance)')
 parity=s/'tests/core_parity.cpp'
 patch(parity,'void canonical_reset(void*);','void canonical_set_normalised(void*, int, float);\nvoid canonical_reset(void*);')
 patch(parity,'        skin.set(0, 0);','        require(skin.param(3).min == -36 && skin.param(3).max == 36, "Gain range differs from reference range");\n        skin.set(0, 0);')
 patch(parity,'        const int blocks[] =','        const float gainNormalised[] = {0.f, std::nextafter(.317f,0.f), .9082025289535522f, 1.f, std::nextafter(.5f,0.f), .071f};\n        const int blocks[] =')
 patch(parity,'for (int i = 0; i < 3; ++i)', 'for (int i = 0; i < 2; ++i)')
 patch(parity,'                if (event == 4) {','                skin.setNormalised(3, gainNormalised[event]);\n                canonical_set_normalised(canonical, 3, gainNormalised[event]);\n                if (event == 4) {')
 # Helper is part of every source/dependency pin and temporary source control.
 runner=s/'tests/run_core_checks.py'
 patch(runner,"SKIN / 'plugins/Fatstack/src/FastApproxMath.h',", "SKIN / 'plugins/Fatstack/src/FastApproxMath.h',\n             SKIN / 'plugins/Fatstack/src/FloatGainMapping.h',\n             REPOSITORY / 'plugins/Fatstack/src/FloatGainMapping.h',")
 runner=s/'tests/run_plugin_hosts.py'
 patch(runner,"('Fatstack.cpp', 'FatstackCore.h', 'FastApproxMath.h')", "('Fatstack.cpp', 'FatstackCore.h', 'FastApproxMath.h', 'FloatGainMapping.h')",count=2)
 patch(runner,"SKIN / 'plugins/Fatstack/src/FastApproxMath.h', SKIN / 'CORE-SYNC.json',", "SKIN / 'plugins/Fatstack/src/FastApproxMath.h', SKIN / 'plugins/Fatstack/src/FloatGainMapping.h', SKIN / 'CORE-SYNC.json',")
 spec=importlib.util.spec_from_file_location('ui21_sync',sync);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.synchronize()
 assert (s/'plugins/Fatstack/src/FloatGainMapping.h').read_bytes()==args.helper.read_bytes()
 # Audio-only diagnostic controls contain this same new core and Gain route.
 for name in ['pre-popup-new-core','meter-wake-current-new-core']:
  base=PROJECT/'baselines'/name
  tree(UI20/'baselines'/name,base)
  src=base/'src/Fatstack.cpp'
  patch(src,'floatParam("gain", "Gain", -24, 24, 0, "dB", 1)','floatParam("gain", "Gain", -36, 36, 0, "dB", 1)')
  patch(src,'core.set(3, gain);','core.setNormalised(3, gain);')
  patch(src,'engine.parameters(safe(1), safe(2), safe(3));','engine.parameters(safe(1), safe(2), getNormalised(3));')
  patch(src,'const float fatness = safe(1), color = safe(2), gain = safe(3);','const float fatness = safe(1), color = safe(2), gain = getNormalised(3);')
  for h in ['FatstackCore.h','FastApproxMath.h','FloatGainMapping.h']:shutil.copy2(s/'plugins/Fatstack/src'/h,base/'src'/h)
 # Legacy source and binary controls remain immutable read-only references.
 tree(UI20/'baselines/legacy-v0213',PROJECT/'baselines/legacy-v0213')
 dump(OUT/'ASSEMBLY.json',{'inputs':source_pins,'base_UI20_wrapper_sha256':sha(UI20/'mpc-skin/plugins/Fatstack/src/Fatstack.cpp'),'layout_checkout':str(SIDE),'layout_git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=SIDE,text=True).strip(),'layout9exact_snapshot_before_preview_range_update':{p:source_pins[str(SIDE/p)] for p in LAYOUT},'raw209_exact_source_sha256':sha(PROJECT/'plugins/Fatstack/src/Fatstack.cpp'),'helper_sha256':sha(args.helper),'source_only':True,'not_installed_or_published':True})
 assert all(sha(Path(p))==h for p,h in source_pins.items())
 print('Assembled UI21 source only; original layout checkout and frozen raw209 unchanged.')

if __name__=='__main__':main()
