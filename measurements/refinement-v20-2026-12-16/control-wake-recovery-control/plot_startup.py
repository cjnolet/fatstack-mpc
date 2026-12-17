#!/usr/bin/env python3
"""Presentation only; preserve original sample coordinates and full scores."""
from pathlib import Path
import os,json,hashlib
os.environ['MPLCONFIGDIR']='/private/tmp/fatstack-v20-mpl'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile
B=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc/measurements/refinement-v20-2026-12-16')
H=B/'control-wake-recovery';out=B/'report';out.mkdir(exist_ok=True)
results=json.loads((H/'RAW-RESULTS.json').read_text())
row=next(r for r in results['rows']if r['key']==results['pictured_key'])
records=json.loads(Path(json.loads((H/'REFERENCES.json').read_text())['tables']['RECORDS.json']['path']).read_text())['records']
source=next(r for r in records if r['key']==row['key'])
paths={'Reference':Path(source['reference']),'Previous FATSTACK':Path(source['golden']),'Wake-recovery candidate':Path(row['output'])}
audio={};pins={}
for name,path in paths.items():
 rate,values=wavfile.read(path);assert rate==44100 and values.shape==(639674,2)and values.dtype==np.float32
 audio[name]=values;pins[name]={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
assert json.loads((B/'control-wake-recovery-data-review/known-results/AUDIT.json').read_text())['all_required_data_controls_pass']is True
start=353024;stop=start+882
time=np.arange(start,stop)/44.1-start/44.1
fig,axes=plt.subplots(3,2,figsize=(11,9),constrained_layout=True)
colors={'Reference':'#222c3d','Previous FATSTACK':'#e48532','Wake-recovery candidate':'#4978e0'}
for ch in range(2):
 window=np.concatenate([v[start:stop,ch]for v in audio.values()]);lim=max(.01,float(np.max(np.abs(window)))*1.08)
 for k,label in enumerate(('Previous FATSTACK','Wake-recovery candidate')):
  ax=axes[k,ch]
  ax.plot(time,audio['Reference'][start:stop,ch],color=colors['Reference'],lw=1.7,label='Sausage Fattener')
  ax.plot(time,audio[label][start:stop,ch],color=colors[label],lw=1.1,alpha=.85,label=label)
  ax.set(xlabel='Milliseconds after input starts',ylabel='Amplitude (FS)',ylim=(-lim,lim),title=('Left'if ch==0 else'Right')+' channel — '+('before'if k==0 else'candidate'))
  ax.legend(loc='lower right',fontsize=8);ax.grid(alpha=.16)
 ax=axes[2,ch]
 # Show the maximum absolute discrepancy in every consecutive 128-frame bin.
 # No samples are omitted from bin maxima; raw primary metrics use all samples.
 for label in ('Previous FATSTACK','Wake-recovery candidate'):
  delta=np.abs(audio[label][:,ch].astype(np.float64)-audio['Reference'][:,ch])
  starts=np.arange(0,len(delta),128);maximum=np.maximum.reduceat(delta,starts)
  ax.plot(starts/44100,maximum,label=label,color=colors[label],lw=.9)
 ax.set(xlabel='Original recording time (s)',ylabel='Max |error| per 128 frames (FS)',title=('Left'if ch==0 else'Right')+' channel — complete recording')
 ax.grid(alpha=.16)
fig.suptitle('Long-silence automation: startup spike reduced\nComplete-record peak error 0.967934 → 0.008568 FS · RMS error 0.018129 → 0.000338 FS',fontsize=13)
fig.savefig(out/'wake-recovery-comparison.png',dpi=170)
plt.close(fig)
with(out/'wake-recovery-comparison.json').open('x')as s:json.dump(dict(input_bindings=pins,primary_before=row['before']['all'],primary_after=row['after']['all'],view_window_original_frames=[start,stop],display_only_no_alignment_normalization_gain_fit_or_primary_score_change=True,candidate_not_yet_promoted=True),s,indent=2);s.write('\n')
print(out/'wake-recovery-comparison.png')
