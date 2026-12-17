from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared'
sys.path.insert(0,str(SHARED))
import runner
base=(SHARED/'baseline.cpp').read_text()
old='            for(int stage=0;stage<3;++stage) {'
assert base.count(old)==1
candidate=base.replace(old,'            for(int stage=0;stage<2;++stage) {',1)
anchor='            const bool compWasAsleep=!idleGates[4].awake;'
insert='''            // Color keeps role index 2, now after Input Gain (role 3).
            {
                const bool awake=idleGates[2].begin(a[0],a[1],count);
                for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                    filters[ch][2].c=p[n].eq;
                    b[ch][n]=!awake?a[ch][n]:filters[ch][2].process(a[ch][n]);
                }
                idleGates[2].end(a[0],a[1],b[0],b[1],count,sampleRate);
                for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            }
'''
assert candidate.count(anchor)==1
candidate=candidate.replace(anchor,insert+anchor,1)
(HERE/'candidate.cpp').write_text(candidate)
protocol={'experiment':'07-gain-position','hypothesis':'HP1 -> HP2 -> Input Gain -> Color -> compressor/makeup -> limiter','candidate_count':1,'scope':'Only relocate Color audio processing after existing Input Gain. Keep role indices HP0/1 Color2 Gain3 compressor4 limiter5, all smooth/control updates and replay helpers unchanged. Gain span stays +/-24dB.','prior_scope':'Reviewed previous20 EXPERIMENT-TABLE.md; this is distinct from earlier gain-before-all-filters and arithmetic/Color-realization changes.','selection':'All shared159 known records, complete original raw samples; reused selection/regression data, not independent validation.','gate':'Every RMS/peak nonregression, no lost1e-6 FS pass, all finite, every current H0 golden exact; any failure rejects.','no_tuning':True,'script_sha256':runner.sha(__file__),'candidate_sha256':hashlib.sha256(candidate.encode()).hexdigest()}
runner.trial(HERE/'trial',candidate,protocol)
