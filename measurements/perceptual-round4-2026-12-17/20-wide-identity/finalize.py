from pathlib import Path
import json,hashlib,difflib,plistlib,re
import numpy as np
O=Path(__file__).resolve().parent;W=O.parents[1];P=W/'fatstack-twenty-round2-20261217/01-wide-gain';S=W/'FATSTACK-build/fatstack-mpc'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
for freeze in [O/'FROZEN-BEFORE.json',O/'fresh/FROZEN-BEFORE.json',O/'fresh/PREDICTIONS-BEFORE-REFERENCE.json',O/'HOST-FREEZE.json']:
 for p,h in json.loads(freeze.read_text())['files'].items():assert sha(Path(p))==h,p
assert sha(P/'H1.cpp')==sha(O/'project/plugins/Fatstack/src/Fatstack.cpp')
assert sha(P/'build/H1/FloatGainMapping.h')==sha(O/'project/plugins/Fatstack/src/FloatGainMapping.h')
patch=(O/'prior-candidate.patch').read_text()
for name in ['desktop/PluginProcessor.cpp','desktop/CMakeLists.txt']:
 b=(S/name).read_text();c=(O/'project'/name).read_text();patch+=''.join(difflib.unified_diff(b.splitlines(True),c.splitlines(True),fromfile='desktop original/'+name,tofile='private identity/'+name))
(O/'candidate.patch').write_text(patch)
r=json.loads((O/'RESULTS.json').read_text());raw=[]
for row in r['rows']:
 a,b=[row['models'][k] for k in ['H0','H1']]
 if b['rms_FS']>a['rms_FS'] or b['peak_FS']>a['peak_FS']:raw.append(row)
dump(O/'RAW-REGRESSIONS.json',raw)
known=json.loads((O/'PERCEPTUAL.json').read_text());fresh=json.loads((O/'fresh/PERCEPTUAL.json').read_text());wr=json.loads((O/'fresh/WRAPPER-RESULTS.json').read_text())
summary={'candidate':'Separate opt-in Fatstack Wide Experimental desktop VST3','exact_prior_H1_and_inverse':True,'freeze_recheck':True,'known_records':187,'known_goldens_exact':159,'known_raw_regressions':len(raw),'known_proxy':{k:v for k,v in known.items() if k!='rows'},'fresh_proxy':{k:v for k,v in fresh.items() if k!='rows'},'fresh_native_pass_1e6':sum(x['models']['H1']['raw_peak_FS']<=1e-6 for x in wr['rows']),'fresh_wrapper_pass_1e6':sum(x['wrapper']['raw_peak_FS']<=1e-6 for x in wr['rows']),'fresh_wrapper_native_max_difference':max(x['wrapper_vs_native_peak_FS'] for x in wr['rows']),'actual_host_parameters':json.loads((O/'HOST-PARAMETERS.json').read_text())['parameters'],'state_harness':'PASS','limitation':'Independent plugin coexistence prototype; no in-place automation migration, device/MPC/CPU or human ABX claim','build_caveat':'JUCE automatically ad-hoc signed local build as post-build; no explicit signing/install/release action was issued.'}
dump(O/'SUMMARY.json',summary)
report='''# Fatstack Wide Experimental: separate desktop coexistence prototype

Built and publicly hosted one private VST3 with distinct name, bundle ID `com.coreynolet.fatstack.wide.experimental`, and plugin code `CnFw`. Exact prior round2/01 c655-based H1 DSP and three-neighbor inverse are reused unchanged. This is an independent desktop identity, not an in-place normalized automation migration. Existing product/source/IDs/range and MPC wrapper were not edited.

The assigned “17 IDs” inherited constraint did not match the mandated sources: there are FOUR owned parameters. Root confirmed preserving those actual IDs/order: output,fatness,color,gain. Actual VST3 host enumerates SIX: those four plus JUCE Bypass and Program, with full public normalized mappings in HOST-PARAMETERS.json. Gain spans ±36. Private component CID `ABCDEF019182FAEB436E6C74436E4677` differs from existing FATSTACK CID ending `436E4673`. No installation was performed; the host opened the private build path.

Native H0/H1 rebuilt strictly and rendered all187 KNOWN selection/regression records (175 historical +12 prior-fresh now known). All159 current-c655 H0 goldens are word exact; all outputs finite. Seven tiny historical overlap RMS regressions remain, with every raw result in RESULTS.json and RAW-REGRESSIONS.json. Known current159 passes remain53/159 both; expanded/equal-position16 improves2/16→12/16, retaining4 hot failures. Prior-fresh12 gives6/6 overlap both,4/4 expanded static candidate passes and2 hot failures. Prior strict failure is not erased.

Frozen proxy on known187: mean heuristic loss0.995424284086→0.016188201740dB, no >.25dB p95 guard regressions,18 strong spectral improvements. This is largely expanded capability at equal normalized endpoints: H0 reaches±24 while H1/reference reach±36. Physical overlap schedules are separately mapped in RECORDS.json, with no gain fit, lag, trimming or normalization.

Genuinely fresh fixed-source validation adds8 records: two seconds of new seeded bass/drums/harmonic stereo with73ms startup silence,48/96k, per rate quiet static±36 F0C0, hot overlap+11.3 F50C25, hot±36 automation F50C25. New inputs/protocol/source/binary hashes froze before native predictions; all predictions then froze before licensed reference capture. Public host rendered actual private VST3 for all8. Full input/output stereo, commands, captures, masks/features and freeze documents are retained under fresh/.

Fresh native proxy mean loss7.911551209660→0.034193074995dB, no p95 guard failures. Only3/8 native and actual wrapper records pass1e−6FS. Failures retained: +36@96k peak5.5041164e−6; overlap48/96k peaks.008040369/.036784887 (H0/H1 unchanged); hot48/96k peaks.010698974/.062381148. Quiet−36 both rates and+36@48k pass. Expanded endpoint improvements are capability comparisons. Actual wrapper/native maximum difference5.9604645e−8FS. No inaudibility claim follows from these screening metrics.

Compiled processor state harness PASS: distinct getName, four IDs/order, tagged version1 save/restore, rejection of old FATSTACK XML, untagged new XML, and wrong-version XML. New root FATSTACK_WIDE_EXPERIMENTAL plus schemaVersion1 is required. The harness exercises actual compiled JUCE processor; external host state-chunk roundtrip was not separately tested. Public-host identity/parameter enumeration and full audio rendering are actual VST3 tests.

Build used SDK cmake/ninja, sibling JUCE, SDK framework, private copied desktop project and DSP headers. Initial configure lacked standard C++ headers (`algorithm` not found); retry succeeded with CPLUS_INCLUDE_PATH=/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1. The initial configure log was superseded by successful retry; final full configure/compile/state logs and exact final commands are retained. Build script must run with that environment setting. JUCE's post-build automatically replaced an invalid local signature with an ad-hoc signature (compile.log152–154). No explicit signing command, release certificate, notarization, install or device action was issued; automatic local ad-hoc signing is a deviation from the requested no-sign condition.

No product adoption, MPC/device/full host-migration/CPU claim is made. Real clipping/dynamics/Color discrepancies remain; human blinded ABX is still required to claim inaudibility. SUMMARY.json, candidate.patch, frozen project, native build logs, raw/proxy reports, raw audio arrays and public-host captures are the reviewable deliverable. All initial source/input/protocol freezes revalidated at completion.
'''
report+='\nPrivate VST3: `wrapper-build/FATSTACK_artefacts/Release/VST3/Fatstack Wide Experimental.vst3`. Blind self-test: `listening/index.html` reuses01 musical ABX page with8 randomized complete actual-wide/reference pairs including all hot failures.16 stereo PCM24 files all use the same fixed0.5 headroom gain; raw measurements unchanged. No answers/listening results are prefilled. PCM headers and JavaScript syntax verified; Node VM interaction test verifies concealed answers, replay, response export/reveal, and reset. Browser/OS may resample.\n'
(O/'REPORT.md').write_text(report)
files=[p for p in O.rglob('*') if p.is_file() and p.name!='FINAL-MANIFEST.json' and 'wrapper-build' not in p.parts]
dump(O/'FINAL-MANIFEST.json',{'files':{str(p.relative_to(O)):sha(p) for p in files},'wrapper_binary_sha256':sha(O/'wrapper-build/FATSTACK_artefacts/Release/VST3/Fatstack Wide Experimental.vst3/Contents/MacOS/Fatstack Wide Experimental')})
print(json.dumps({'known_proxy':known['status'],'fresh_proxy':fresh['status'],'native_raw_regressions':len(raw),'fresh_passes':summary['fresh_wrapper_pass_1e6'],'freeze_verified':True}))
