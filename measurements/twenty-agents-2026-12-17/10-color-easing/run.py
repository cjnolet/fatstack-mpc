from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(HERE.parent/'shared/baseline.cpp').read_text()
old='                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);'
new='''                const double colorT=double(frameCount&31u)/32;
                const double colorU=colorT*colorT*(3-2*colorT);
                p[n].eq=interpolate(colorStart,colorEnd,colorU);'''
assert base.count(old)==1
candidate=base.replace(old,new)
protocol={
 'hypothesis':'Use smoothstep u=t*t*(3-2*t), t=double(frameCount&31u)/32, only for the Color EQ coefficient interpolation weight.',
 'invariants':'Same global32 clock, endpoints, targets, smoothers, first activation snap, HP startup/shared interpolate, and audio arithmetic. No other change.',
 'prior_check':'Case-insensitive smoothstep search over retained tools and measurements (*.py,*.md,*.json,*.cpp; excluding project copies) returned no matches. Model-v2 startup/color-schedule README explicitly describes a coefficient-linear ramp at measured onsets32,40,48,56,63; this alternative is therefore falsifiable and not an identified private algorithm.',
 'prior_path':'FATSTACK-build/fatstack-mpc/measurements/model-v2-2026-12-14/nonlinear/startup/color-schedule/README.md',
 'candidate_count':1,
 'scoring':'All shared141 records, fullraw stereo RMS and max against reference; exact H0 parity on114 goldens; all finite. Any peak/RMS regression or lost1e-6 pass rejects promotion.',
 'prohibitions':'No fitting, alignment, normalization, trimming, per-record correction, reserved/sealed/offgrid-heldout data, product/Git/device writes.',
 'status':'Known selection data, not independent validation.'
}
runner.trial(HERE/'trial',candidate,protocol)
