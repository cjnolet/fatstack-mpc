from pathlib import Path
import hashlib,json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'shared'))
import runner

base=(ROOT/'shared/baseline.cpp').read_text()
old='''        if (argument >= 8) return std::copysign(ceiling, value);
        const double position = argument * (tableSize / 8.0);
        const auto index = static_cast<size_t>(position);
        const double fraction = position - double(index);
        const double shaped = tanhValues[index] + fraction * (tanhValues[index + 1] - tanhValues[index]);'''
new='''        // Conventional rational tanh approximation, saturated at argument 3.
        if (argument >= 3.0) return std::copysign(ceiling, value);
        const double squared = argument * argument;
        const double shaped = argument * (27.0 + squared) / (27.0 + 9.0 * squared);'''
assert base.count(old)==1
candidate=base.replace(old,new)
protocol={
 'experiment':'08-rational-knee',
 'hypothesis':'Standard rational tanh soft knee may better model public limiter response than the current interpolated tanh table.',
 'formula':'u=(abs(value)-start)/span; shaped=u*(27+u*u)/(27+9*u*u) for 0<u<3, shaped=1 for u>=3; output=copysign(start+span*shaped,value).',
 'rationale':'Conventional odd rational tanh approximation, slope 1 at zero; saturation makes limiting value 1 and meets the rational curve with zero slope at u=3. Coefficients fixed a priori, no fitting.',
 'scope':'Only normalized knee shape and saturation boundary change. All knee smoothing, start/span, ceiling, pass-through, hard-clip endpoint, wake recovery, filters, gain and compressor remain unchanged.',
 'prior_review':[
  'FATSTACK-build/fatstack-mpc/measurements/refinement-v8-2026-12-15/limiter-transcendental/README.md and H1.cpp: std::tanh(argument) with argument>=8 saturation; rejected.',
  'fatstack-parallel-20261217/limiter-shaping/REPORT.md and H1.patch: Float32 knee and existing 4096-interval tanh interpolation with Float32 FMA; rejected.',
  'fatstack-twenty-agents-20261217/EXPERIMENT-TABLE.md: limiter audio-boundary experiment differs from rational shape.'
 ],
 'selection':'All shared159 known selection/regression records, full raw stereo, no alignment/trimming/normalization/corrections.',
 'gate':'All finite; all159 applicable H0 goldens exact; every complete RMS and peak nonregression; no lost1e-6 pass. Any regression rejects.',
 'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'no_retuning':True,
}
runner.trial(Path(__file__).resolve().parent/'trial',candidate,protocol)
