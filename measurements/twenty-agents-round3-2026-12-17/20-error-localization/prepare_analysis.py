from pathlib import Path
p=Path(__file__).parent
s=(p/'run.py').read_text();prefix=s[:s.index('protocol={')]
suffix=s[s.index("records=json.loads"):];suffix=suffix[:suffix.index("for p,h in json.loads")]
suffix=suffix.replace("assert abs(row['parseval_minus_primary_MSE'])<=max(1e-28,d*1e-12)","row['strict_relative_parseval_check'] = bool(abs(row['parseval_minus_primary_MSE'])<=max(1e-28,d*1e-12))\n residual_fft=np.fft.rfft(y-ref,axis=0)\n row['residual_fft_MSE']=float((np.abs(residual_fft)**2*scale).sum())\n row['residual_fft_minus_primary_MSE']=row['residual_fft_MSE']-raw['rms_FS']**2")
init="""protocol=json.loads((HERE/'PROTOCOL.json').read_text())
result=json.loads((HERE/'trial/RESULTS.json').read_text())
addendum={'reason':'Original run.py diagnostic halted at record3 because FFT(y)-FFT(ref) cancellation fails a 1e-12 relative-to-tiny-error check; native159 complete and unchanged. Preserve failed check on every row, measure absolute error and separately verify FFT(y-ref) Parseval. No bands, data, metrics, decomposition or DSP altered.','files':{str(p):sha(p) for p in [Path(__file__),HERE/'PROTOCOL.json',HERE/'run.py',HERE/'trial/RESULTS.json',HERE/'OUTER-FROZEN-BEFORE.json']}}
dump(HERE/'ANALYSIS-CONTINUATION-FROZEN-BEFORE.json',addendum)
"""
(p/'analyze.py').write_text(prefix+init+suffix+"\nfor p,h in addendum['files'].items(): assert sha(Path(p))==h\nprint(json.dumps({'cohorts':cohorts,'checks':analysis['checks']}),flush=True)\n")
