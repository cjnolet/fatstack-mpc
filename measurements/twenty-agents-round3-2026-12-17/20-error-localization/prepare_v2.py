from pathlib import Path
p=Path(__file__).parent
s=(p/'analyze.py').read_text().replace("Path(__file__),HERE/'PROTOCOL.json',HERE/'run.py'","Path(__file__),HERE/'analyze.py',HERE/'PROTOCOL.json',HERE/'run.py'")
s=s.replace("ANALYSIS-CONTINUATION-FROZEN-BEFORE.json","ANALYSIS-V2-FROZEN-BEFORE.json")
s=s.replace("No bands, data, metrics, decomposition or DSP altered.","Continuation halted at index147 on rfftfreq endpoint roundoff exceeding mathematical Nyquist; V2 clamps floating frequencies to mathematical Nyquist to implement the frozen closed last edge. Prior failures and logs retained. No data, metrics, decomposition or DSP altered.")
s=s.replace("freq=np.fft.rfftfreq(n,1/r['rate']);", "freq=np.minimum(np.fft.rfftfreq(n,1/r['rate']),r['rate']/2);")
(p/'analyze_v2.py').write_text(s)
