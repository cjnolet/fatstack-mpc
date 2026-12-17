from pathlib import Path
import hashlib,json,subprocess
import numpy as np
P=Path(__file__).resolve().parent; T=P/'trial'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
result=json.loads((T/'RESULTS.json').read_text()); records=json.loads((T/'RECORDS.json').read_text())
index=[]
for row,r in zip(result['rows'],records):
 i=row['index']; paths={k:T/'audio'/k/f'{i:03d}.npy' for k in ['H0','H1']}
 a,b=[np.load(paths[k],allow_pickle=False) for k in ['H0','H1']]
 index.append({'index':i,'id':r['id'],'records_index':i,'shape':list(a.shape),'dtype':str(a.dtype),'finite_H0':bool(np.isfinite(a).all()),'finite_H1':bool(np.isfinite(b).all()),'H0_H1_exact':a.tobytes()==b.tobytes(),'candidate_minus_baseline_peak_FS':float(np.max(np.abs(a.astype(float)-b.astype(float)))),'arrays':{k:{'path':str(p.relative_to(P)),'sha256':sha(p)} for k,p in paths.items()}})
(P/'ARRAY-INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
version=subprocess.check_output(['/Library/Developer/CommandLineTools/usr/bin/clang++','--version'],text=True)
(P/'COMPILER.txt').write_text(version)
exact=sum(r['H0_H1_exact'] for r in index)
lines=['# Double envelope explicit FMA backport','',f'No measured benefit: all {exact}/141 complete candidate arrays equal baseline bit for bit. RMS and peak improve on 0 records and regress on 0. Both pass 49/141 complete records at peak <= 1e-6 FS; 92 fail. All arrays are finite; 114/114 reused main H0 goldens reproduce exactly. Reject as a similarity improvement; no audibility claim is supported.','',
'The only source change is `envelope += coeff * (level - envelope)` to `envelope = std::fma(coeff, level - envelope, envelope)`, where `coeff` is the unchanged `level > envelope ? attack : release` expression. Level, envelope, attack/release remain Double. The level calculation, branch, coefficients, ratio, pow, and audio path are unchanged. This is a precision/portability study. The later independent H2 source contains this syntax at plugins/Fatstack/src/Fatstack.cpp:401; none of its other changes were copied.','',
'Baseline: main HEAD 8d9e96c656377c64c82282ad9dadf488b7f9218e, source SHA256 bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd. `trial/H1.patch` is the exact one-line patch. `run.py` is the executable experiment script. `trial/PROTOCOL.json`, `trial/RECORDS.json` and `trial/FROZEN-BEFORE.json` freeze source/protocol/all input/reference/golden hashes before builds or candidate outputs. The runner rechecked every frozen hash after rendering. The script SHA is inside the frozen protocol.','',
'Actual private native builds and all 141 renders completed with Apple clang 21.0.0 (clang-2100.3.34.2), arm64-apple-darwin25.6.0. `trial/BUILD.json` preserves exact compile commands/library hashes; per-build compile.log preserves diagnostics. Flags are C++17, -O3, -fno-fast-math, -ffp-contract=off, -fno-associative-math, with explicit macOS SDK/libc++ headers. Explicit std::fma requests fused product-plus-add independently of implicit contraction. Equal Float audio arrays do not establish equal internal Double envelopes.','',
'These actual strict native renders differ from the production SDK build configuration: SDK tools/build.py uses -O2 by default, without the three explicit strict FP flags above, with Zig default cross targets ARM32 cortex_a17 and ARM64 cortex_a55 (or GCC alternatives). This trial did not compile/run those target builds or the actual plugin binary, and does not establish target compiler/library equivalence. No device, installation, product source, or Git state was written.','',
'Evidence: `trial/RESULTS.json` contains every fullraw combined-stereo RMS/max/pass/exact result, `trial/SUMMARY.json` contains counts, and `ARRAY-INDEX.json` maps every zero-based RECORDS index and ID to both complete native float32 (frames,2) .npy arrays and SHA256 hashes. No fitting, normalization, alignment, trimming, or averaging across records was applied. All 141 are known selection data, not unseen validation. There are no metric regressions to enumerate.','',
'An initial process was terminated by the command runner after its one-second timeout before compilation completed and before results. Its frozen directory is retained as `interrupted-before-results/`; the complete fresh trial is `trial/`. No hypothesis/source changes occurred between attempts.','',
'Reproduce with `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python run.py` from this folder after choosing a fresh output path (the script deliberately refuses to overwrite frozen trial evidence).','',
'Every complete primary score follows. RMS/max are in FS over both stereo channels; P means max <= 1e-6.','',
'|Index|Record ID|H0 RMS|H1 RMS|H0 max|H1 max|H0/H1 pass|','|---:|---|---:|---:|---:|---:|---|']
for r in result['rows']:
 b,c=[r['models'][k]['full'] for k in ['H0','H1']]
 lines.append(f"|{r['index']}|{r['id']}|{b['rms_FS']:.17g}|{c['rms_FS']:.17g}|{b['peak_FS']:.17g}|{c['peak_FS']:.17g}|{b['pass_1e_6']}/{c['pass_1e_6']}|")
(P/'REPORT.md').write_text('\n'.join(lines)+'\n')
assert exact==141 and all(r['finite_H0'] and r['finite_H1'] for r in index)
print(json.dumps({'complete_arrays_exact':exact,'finite_arrays':282,'records':141,'goldens_exact':result['baseline_goldens_exact']}))
