from pathlib import Path
import json,sys,hashlib
import numpy as np
from scipy.io import wavfile
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner
T=ROOT/'trial';records=json.loads((T/'RECORDS.json').read_text());results=json.loads((T/'RESULTS.json').read_text())
for p,h in json.loads((T/'FROZEN-BEFORE.json').read_text())['files'].items():assert runner.sha(p)==h,p
detail=[];anchor=gold=0
for i,(r,row) in enumerate(zip(records,results['rows'])):
 ref=wavfile.read(r['reference'])[1];ys={};d={'index':i,'id':r['id'],'models':{}}
 for label in ['H0','H1']:
  y=np.load(T/'audio'/label/f'{i:03d}.npy');ys[label]=y
  assert y.shape==ref.shape and np.isfinite(y).all()
  assert runner.metric(y,ref)==row['models'][label]['full']
  assert hashlib.sha256(y.tobytes()).hexdigest()==row['models'][label]['raw_sha256']
  d['models'][label]={'stereo':runner.metric(y,ref),'L':runner.metric(y[:,0],ref[:,0]),'R':runner.metric(y[:,1],ref[:,1])}
 if r.get('golden'):
  g=np.load(r['golden']) if Path(r['golden']).suffix=='.npy' else wavfile.read(r['golden'])[1]
  assert ys['H0'].tobytes()==g.tobytes();gold+=1
 if r['rate'] in [44100,48000,96000]:assert ys['H0'].tobytes()==ys['H1'].tobytes();anchor+=1
 detail.append(d)
runner.dump(ROOT/'CHANNEL-METRICS.json',detail)
runner.dump(ROOT/'AUDIT.json',{'frozen_files_unchanged':True,'all_metrics_recomputed':True,'all_finite':True,'records':len(records),'exact_H0_goldens':gold,'exact_anchor_H0_H1':anchor,'candidate_sha256':runner.sha(T/'H1.cpp'),'baseline_sha256':runner.sha(T/'H0.cpp')})
lines=['# Measured96k HP bilinear warp','',
'**Reject as a general replacement.** Six of eight offanchor recordings improve, but both 192kHz quiet multisines regress in fullraw RMS and peak. The strict predeclared nonregression gate fails. No retune follows.', '',
'Current main baseline is `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`, not prior sonic H2. Both sources were privately compiled with the strict commands retained in `trial/BUILD.json`. All 114 cached main H0 goldens reproduce exactly; all 149 tested 44.1/48/96kHz H0/H1 recordings preserve complete output words. All 314 native arrays are finite.', '',
'The fixed law inverse-bilinear maps each measured96kHz section (the existing six coefficient words) to an analog second-order highpass, then forward-bilinear maps to the new rate and rounds to Float. Numerator zeros remain exactly the highpass form. Offanchors use existing measured FloatDFI/FMA arithmetic; established anchor branches remain unchanged. This combines HP coefficient design and HP signal precision, so their contributions cannot be separated by this trial. Main fallback gain calibration, Color, compressor and limiter remain unchanged. No fit, per-rate correction, gain normalization, alignment or trimming occurs.', '',
'The 16 reference recordings from the prior round are known selection data. This trial uses them plus shared141. No fresh device/plugin captures or reserved/sealed/offgrid-heldout data were used. The 88.2kHz F0 improvement is numerical evidence on this selection set, not independent validation or a claim of audible identity.', '',
'Prior work reviewed: round2 sample-rates nominal20/30Hz Q2/3 Float law was rejected and differs from this measured-transfer law. V5 public arithmetic/prewarp exploration and V6 bilinear-variable real transfer inference precede causal coefficient isolation; the V6 inference failed its coefficient-bit gate. Search of admitted research descriptions found no exact prior measured96kHz inverse/forward-bilinear candidate; no mathematical novelty is claimed.', '',
'## Complete offanchor outcomes','',
'All errors below use every stereo sample, including startup and tails; FS units. Full157 case results and every regression are retained in `trial/RESULTS.json`; independent per-channel and pooled metrics are in `CHANNEL-METRICS.json`.', '',
'|Rate|Fatness|Probe|H0 RMS|H1 RMS|H0 peak|H1 peak|Nonregression|','|---:|---:|---|---:|---:|---:|---:|---|']
for row,r in zip(results['rows'],records):
 if r['rate'] in [44100,48000,96000]:continue
 b,c=[row['models'][k]['full'] for k in ['H0','H1']]
 lines.append(f"|{r['rate']}|{r['case']['parameters']['Fatness']*100:g}|{r['probe']}|{b['rms_FS']:.10g}|{c['rms_FS']:.10g}|{b['peak_FS']:.10g}|{c['peak_FS']:.10g}|{row['nonregression']}|")
lines+=['',
'Pooled157 passes at peak <=1e-6FS: H0 57/157, H1 59/157. Fresh16: H0 8/16, H1 10/16. Offanchor8: H0 0/8, H1 2/8. Six offanchor RMS and peaks improve; two regress, with no lost passes. Unchanged anchors account for the other149 outcomes.', '',
'## Frozen evidence and reproduction','',
'`run.py` writes the precise source, complete patch, adapted records, protocol and all source/input/reference/golden hashes before compilation or native output. `trial/FROZEN-BEFORE.json` is the immutable pre-output freeze; `trial/BUILD.json` retains exact commands and binary hashes. `COEFFICIENTS.json` records finite stable poles at 8/44.1/48/88.2/96/192/384kHz diagnostic rates; only offanchor coefficients are used. This finite check does not assert every real-valued host rate is proven stable. `trial/audio/H0` and `H1` contain complete Float32 stereo .npy arrays indexed by zero-based `trial/RECORDS.json` order. `AUDIT.json` checks all frozen hashes, reloads all314 arrays, recomputes raw errors and verifies goldens and anchor parity.', '',
'Reproduce in a fresh owned folder using the recorded Python environment and `run.py`; `audit.py` independently verifies saved outputs. The initial 1-second tool invocation was terminated before freeze/build/output; its incomplete preparation directory is retained as `interrupted-before-freeze`. A second invocation encountered that preexisting directory and stopped; the actual frozen trial then ran once to completion. No candidate law or parameter changed.', '',
'No shared source/data, product, Git, installed device or plugin was modified.']
(ROOT/'REPORT.md').write_text('\n'.join(lines)+'\n')
