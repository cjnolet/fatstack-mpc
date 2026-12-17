from pathlib import Path
import numpy as np,json
from scipy.io import wavfile
D=Path(__file__).resolve().parent/'09-callback-diagnostic'
rows=json.loads((D/'RECORDS.json').read_text());scores=json.loads((D/'RESULTS.json').read_text())['rows']
for r,s in zip(rows,scores):
 y=np.load(D/'native'/f"{r['index']:02d}.npy")
 refs=[wavfile.read(D/f"reference-r{rep}-b{r['block']}"/r['case']/'fresh.wav')[1] for rep in range(2)]
 base=wavfile.read(D/'reference-r0-b128'/r['case']/'fresh.wav')[1]
 assert refs[0].tobytes()==refs[1].tobytes()==base.tobytes()
 for ref,m in zip(refs,s['native_reference']):
  e=y.astype(float)-ref.astype(float)
  assert float(np.sqrt(np.mean(e*e)))==m['rms_FS']
  assert float(np.max(abs(e)))==m['peak_FS']
(Path(__file__).resolve().parent/'AUDIT-CALLBACK.json').write_text(json.dumps({'records':len(rows),'licensed_waveforms':2*len(rows),'all_repeat_and_callback_words_exact':True,'score_discrepancies':0},indent=2)+'\n')
print('18 native predictions and36 reference waveforms independently verified; all scores match.')
