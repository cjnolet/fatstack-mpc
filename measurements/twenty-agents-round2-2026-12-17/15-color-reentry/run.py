from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'shared'))
import runner
base=(ROOT.parent/'shared/baseline.cpp').read_text()
old='''                const bool awake=idleGates[stage].begin(a[0],a[1],count);
                if(stage<2)hpAwake=hpAwake||awake;'''
new='''                // Reset only Color audio memory on a wake after expired silence.
                // Coefficient targets, ramps, clocks, and all other stages survive.
                const bool colorExpired = stage==2 && !idleGates[stage].awake
                    && idleGates[stage].quiet>=static_cast<uint64_t>(sampleRate);
                const bool awake=idleGates[stage].begin(a[0],a[1],count);
                if(colorExpired && awake)
                    for(int ch=0;ch<2;++ch) filters[ch][2].reset();
                if(stage<2)hpAwake=hpAwake||awake;'''
assert base.count(old)==1
candidate=base.replace(old,new)
protocol={'experiment':'15-color-reentry','hypothesis':'Expired Color gate reentry resets stereo Color biquad audio memory only.','trigger':'stage==2; asleep before begin; quiet>=sampleRate before begin; awake after begin','reset':['Color x1','Color x2','Color y1','Color y2'],'preserve':'All coefficient targets and control clocks; HP, gain, compressor and limiter states; short-initial-wake helpers.','prior_scope':'Prior general keep/reset v5 work exists; this is a narrower Color-only state-reset scope, not a new reset concept.','baseline_review':'IdleGate::begin wakes and clears quiet only; baseline Color stage does not reset filter memory on reentry.','data_role':'shared159 reused selection/regression records, not independent unseen validation','acceptance':'All full raw RMS and peak nonregression; no lost 1e-6 FS passes; all finite; exact current H0 goldens. No tuning after output.'}
runner.trial(ROOT/'trial',candidate,protocol)
