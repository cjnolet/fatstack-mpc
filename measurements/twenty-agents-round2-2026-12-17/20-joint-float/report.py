from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent
t=HERE/'trial';r=json.loads((t/'RESULTS.json').read_text());s=json.loads((t/'SUMMARY.json').read_text())
rows=r['rows'];bad=[x for x in rows if not x['nonregression']]
(HERE/'REGRESSIONS.json').write_text(json.dumps(bad,indent=2)+'\n')
def delta(x,k):return x['models']['H1']['full'][k]-x['models']['H0']['full'][k]
worst={k:max(rows,key=lambda x:delta(x,k)) for k in ['rms_FS','peak_FS']}
same=sum(x['models']['H0']['raw_sha256']==x['models']['H1']['raw_sha256'] for x in rows)
f=json.loads((t/'FROZEN-BEFORE.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in f['files'].items())
assert hashlib.sha256((HERE/'run.py').read_bytes()).hexdigest()==json.loads((t/'PROTOCOL.json').read_text())['script_sha256']
text=f'''# Joint compressor and limiter Float audio graph: rejected

The single frozen candidate fails strict raw nonregression on {len(bad)}/159 reused selection/regression records. RMS improves on {s['rms_improved']}, regresses on {s['rms_regressed']}; peak regresses on {s['peak_regressed']}. Complete-record 1e-6 FS passes remain {s['baseline_passes']} -> {s['candidate_passes']}. All outputs are finite. All {r['baseline_goldens_exact']}/159 current-main H0 goldens reproduce word-exactly. {same} full H1 arrays remain word-exact to H0.

Hypothesis: the compressor audio realization and its adjacent limiter audio realization jointly use Float32 boundaries. This is one coherent joint graph, not per-setting selection. run.py transfers precisely and without arithmetic modification the diffs from prior02-float-compressor and05-limiter-boundaries onto current c655. Compressor input, reduction multiply and raw makeup multiply use the exact prior Float graph; limiter input and drive use its exact bounded Float helper followed by unchanged double table limiting and Float output. The two prior source hashes are in PROTOCOL.json. The resulting exact patch is trial/H1.patch. All Color, HP, envelope/control/parameter math, +/-24dB range and current short/long-idle helpers are unchanged. No other candidate was tested.

The largest RMS increase is {delta(worst['rms_FS'],'rms_FS'):.17g} FS on `{worst['rms_FS']['id']}`. The largest peak increase is {delta(worst['peak_FS'],'peak_FS'):.17g} FS on `{worst['peak_FS']['id']}`. Small increases still fail the prospective strict gate. REGRESSIONS.json preserves every failing complete record, including both raw H0/H1 metrics.

The shared runner completed strict private native H0/H1 builds and all159 complete stereo recordings. No alignment, trimming, normalization or gain fit was applied. This is known selection data, not unseen validation or an actual VST3/device result. No promotion is recommended.

Reproduce with `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python fatstack-twenty-round2-20261217/20-joint-float/run.py` from the workspace root, targeting a new trial directory because trial/ is sealed. trial/BUILD.json records exact clang++ commands, strict arithmetic flags, and library hashes. trial/FROZEN-BEFORE.json hashes source, patch, protocol, records, shared runner/bridge/header, SDK headers, input/reference and all current goldens before build/output; protocol also pins run.py hash. All frozen file hashes and run.py were rechecked after scoring. trial/RECORDS.json indexes trial/RESULTS.json and all318 complete native arrays in trial/audio/H0 and trial/audio/H1 (000.npy through158.npy). execution.log retains the actual completed run. report.py only summarizes frozen results.

Only this assigned folder was written. No Git actions, source-tree changes, proprietary inspection, device/install actions or new reference capture occurred. The outside-identified-rate fallback is preserved but these records do not establish its behavior, and compressor Float casts retain their previous finite-range limitation. These selection failures do not establish audibility or whole-plugin identity.
'''
(HERE/'REPORT.md').write_text(text)
print(text)
