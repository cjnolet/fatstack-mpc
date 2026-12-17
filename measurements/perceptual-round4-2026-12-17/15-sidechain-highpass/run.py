from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent
SHARED=HERE.parent/'shared';sys.path.insert(0,str(SHARED))
import runner_store as runner
import perceptual

def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=(SHARED/'baseline.cpp').read_text()
changes=[('        envelope = 0; thresholdState = 1.f;','        envelope = 0; thresholdState = 1.f;\n        detectorHPPreviousInput[0]=detectorHPPreviousInput[1]=0;\n        detectorHPPreviousOutput[0]=detectorHPPreviousOutput[1]=0;'),('                const double level=std::max(std::abs(a[0][n]),std::abs(a[1][n]))*linear;','''                const double detectorHPCoefficient=std::exp(-2*3.14159265358979323846*10/sampleRate);
                double detectorHP[2];
                for(int ch=0;ch<2;++ch) {
                    const double input=a[ch][n];
                    detectorHP[ch]=detectorHPCoefficient*(detectorHPPreviousOutput[ch]+input-detectorHPPreviousInput[ch]);
                    detectorHPPreviousInput[ch]=input;
                    detectorHPPreviousOutput[ch]=detectorHP[ch];
                }
                const double level=std::max(std::abs(detectorHP[0]),std::abs(detectorHP[1]))*linear;'''),('    double sampleRate = 44100, smooth = .001, controlSmooth = .002, attack = .005, release = .001, envelope = 0;','    double detectorHPPreviousInput[2]={0,0}, detectorHPPreviousOutput[2]={0,0};\n    double sampleRate = 44100, smooth = .001, controlSmooth = .002, attack = .005, release = .001, envelope = 0;')]
candidate=base
for a,b in changes:
 assert candidate.count(a)==1,a
 candidate=candidate.replace(a,b)
(HERE/'CANDIDATE.cpp').write_text(candidate)
protocol={'experiment':'15 detector-only first-order 10 Hz highpass','physical_hypothesis':'Additional conventional sidechain subsonic suppression changes detector energy; fixed 10 Hz, no fitted parameters.','recurrence':'per-channel double y=a*(yPrevious+x-xPrevious), a=exp(-2*pi*10/sampleRate), both histories zero reset, unconditionally every compressor frame including sleep; level=max(abs(yL),abs(yR))*existing linear','audio':'Original compressor audio inputs unchanged before original reduction; controls, threshold, makeup, gates and shortwake helpers preserved.','budget':'one fixed candidate; no fitting or retuning','prior_review':'Reviewed three earlier experiment tables. Related pre-Color detector alternatives in dynamics-v3/color_detector_check.py use separate C0 F0 reference to bypass Color, worsening tones .277 FS/noise .040 FS. Added detector HP is a different fixed filter on existing post-Color/post-Gain input, not bypass of Color or existing audio HP. Historical failures retained. No novelty claimed for general sidechain filtering.','selection':'all159 known regression/selection records, not unseen validation','screen':'shared PERCEPTUAL-PROTOCOL.md; heuristic screening only, no inaudibility claim'}
dump(HERE/'PROTOCOL.json',protocol)
records=runner.datasets()
files=[Path(__file__),HERE/'CANDIDATE.cpp',HERE/'PROTOCOL.json',SHARED/'baseline.cpp',SHARED/'runner_store.py',SHARED/'runner.py',SHARED/'perceptual.py',SHARED/'bridge.cpp',SHARED/'FastApproxMath.h',SHARED/'DATASETS.json',HERE.parent/'COMMON.md',HERE.parent/'PERCEPTUAL-PROTOCOL.md']
for r in records: files.extend(Path(r[k]) for k in ['input','reference','golden'] if r.get(k))
freeze={str(p):sha(p) for p in files}
dump(HERE/'FROZEN-OUTER-BEFORE.json',{'before_build_and_outputs':True,'files':freeze})
runner.trial(HERE/'trial',candidate,protocol,records=records)
scores=perceptual.trial_scores(HERE/'trial')
print('PROXY',scores['status'],scores['baseline_mean_loss_dB'],scores['candidate_mean_loss_dB'],flush=True)
for p,h in freeze.items():assert sha(Path(p))==h,p
dump(HERE/'VERIFIED-FREEZES.json',{'all_outer_source_protocol_input_reference_golden_hashes_unchanged':True})
