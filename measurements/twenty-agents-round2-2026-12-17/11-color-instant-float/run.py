from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(runner.HERE/'baseline.cpp').read_text()
point='                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);'
assert base.count(point)==1
candidate=base.replace(point,point+'''
                p[n].eq.b0=static_cast<float>(p[n].eq.b0);
                p[n].eq.b1=static_cast<float>(p[n].eq.b1);
                p[n].eq.b2=static_cast<float>(p[n].eq.b2);
                p[n].eq.a1=static_cast<float>(p[n].eq.a1);
                p[n].eq.a2=static_cast<float>(p[n].eq.a2);''')
protocol={
 'experiment':'11-color-instant-float',
 'hypothesis':'Round each of five instantaneous Color coefficients to float immediately after existing double interpolation; retain double endpoint construction, endpoint storage, interpolation itself, filter audio/state and all clocks/helpers.',
 'candidate_count':1,'fit':False,'dataset':'all shared159 reused selection/regression controls, not unseen validation',
 'strict_gate':'All finite; every H0 currentmain golden exact; all complete raw stereo RMS/peak nonregression, no lost 1e-6FS passes. Any regression rejects; preserve all.',
 'prior_scope_review':['Earlier20 EXPERIMENT-TABLE reviewed; Double FMA Color changes operation order only.', 'research_color_v4.py uses float targets and float cumulative additions, different from rounding double interpolation at every emitted sample.', 'trial_color_ramp_v6.py jointly changes target math, float accumulation, first-wake, zero gain target and float DFI/FMA.', 'trial_color_precision_v6.py extends processMeasured to Color, rounding states/audio and using FMA, unlike this candidate.'],
 'unchanged':['short-initial-silence and long-idle fixes','gain +/-24dB','all target construction','colorStart/colorEnd doubles','double filter audio/state','HP stages','all clocks/helpers'],
 'command':'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python fatstack-twenty-round2-20261217/11-color-instant-float/run.py',
 'script_sha256':runner.sha(Path(__file__))}
runner.trial(HERE/'trial',candidate,protocol)
