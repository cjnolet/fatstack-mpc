#!/usr/bin/env python3
"""Pixel and JSON provenance audit of the approved Gain-left caption move."""
from pathlib import Path
import hashlib,json,subprocess
import numpy as np
from PIL import Image
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
UI20=ROOT/'measurements/refinement-v8-2026-12-15/ui20-integration/project'
SIDE=Path('/Users/cnolet/.codex/worktrees/fatstack-gain-left/FATSTACK')
PROJECT=OUT/'project'
SKIN=PROJECT/'mpc-skin'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pixels(p):return np.array(Image.open(p).convert('RGBA'))
old=pixels(UI20/'mpc-skin/plugins/Fatstack/skins/artwork-background.png')
new=pixels(SKIN/'plugins/Fatstack/skins/artwork-background.png')
side=pixels(SIDE/'mpc-skin/plugins/Fatstack/skins/artwork-background.png')
mask=np.zeros(old.shape[:2],dtype=bool)
tiles=[]
for parameter,source,dest in [('Gain',729,206),('Fatness',206,470),('Color',470,729)]:
 box=(dest+30,404,dest+214,441);mask[404:441,dest+30:dest+214]=True
 tiles.append({'parameter':parameter,'source_x':source,'destination_x':dest,'box':box,'exact_original_caption_pixels':bool(np.array_equal(new[404:441,dest+30:dest+214],old[404:441,source+30:source+214]))})
gates={'background_exact_approved_side_layout':bool(np.array_equal(new,side)),
 'all_moved_caption_pixels_exact':all(x['exact_original_caption_pixels'] for x in tiles),
 'outside_caption_tiles_exact_UI20':bool(np.array_equal(new[~mask],old[~mask])),
 'header_brand_exact_UI20':bool(np.array_equal(new[:185],old[:185])),
 'TUI_exact_side_layout':(SKIN/'plugins/Fatstack/skins/TUI.json').read_bytes()==(SIDE/'mpc-skin/plugins/Fatstack/skins/TUI.json').read_bytes(),
 'QLinks_exact_side_layout':(SKIN/'plugins/Fatstack/skins/Q-Links.json').read_bytes()==(SIDE/'mpc-skin/plugins/Fatstack/skins/Q-Links.json').read_bytes(),
 'preview_gain_uses_31_over_72':"3: (31/72, '-5.0 dB')" in (SKIN/'build_skin.py').read_text()}
assembly=json.loads((OUT/'ASSEMBLY.json').read_text())
gates['all9_side_checkout_inputs_unchanged']=all(sha(Path(p))==h for p,h in assembly['inputs'].items() if str(SIDE) in p)
report={'gates':gates,'caption_tiles':tiles,'side_git_status_after':subprocess.check_output(['git','status','--short'],cwd=SIDE,text=True),'preview_policy':'Reference example Gain remains −5dB; only its normalized needle position changes19/48→31/72. No knob artwork, brand/header or typography generated anew.','source_assets':{str(p):sha(p) for p in [UI20/'mpc-skin/plugins/Fatstack/skins/artwork-background.png',SKIN/'plugins/Fatstack/skins/artwork-background.png',SIDE/'mpc-skin/plugins/Fatstack/skins/artwork-background.png']}}
(OUT/'LAYOUT-AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(gates,indent=2));assert all(gates.values())
