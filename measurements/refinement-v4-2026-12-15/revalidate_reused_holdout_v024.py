"""Reused108-audio-case regression check; no fitting and no DSP edits."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import research_sample_holdout as h
HOLDOUT=ROOT/'measurements/sample-accuracy-2026-12-14/holdout'
OUT=ROOT/'measurements/refinement-v4-2026-12-15/reused-holdout-v024'
LABEL='release024final'
HOST=ROOT/'build-mac/FatstackRender_artefacts/Release/FatstackRender'
PLUGIN=ROOT/'dist/0.2.4/FATSTACK.vst3'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(path,x):path.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')

def invariants():
 files=[Path(__file__),ROOT/'plugins/Fatstack/src/Fatstack.cpp',ROOT/'plugins/Fatstack/src/FastApproxMath.h',ROOT/'tools/research_sample_holdout.py',HOST]
 for version in ['0.2.3','0.2.4']:
  files.extend(p for p in (ROOT/f'dist/{version}/FATSTACK.vst3').rglob('*') if p.is_file())
  files.append(ROOT/f'dist/{version}/SOURCE-SHA256.json')
 for rate in h.RATES:
  files += list((HOLDOUT/f'input-{rate}').glob('*'))+[HOLDOUT/f'plan-reference-{rate}.json',HOLDOUT/f'plan-candidate-{rate}.json',HOLDOUT/f'provenance-reference-{rate}.json',HOLDOUT/f'provenance-release023-{rate}.json']
 return {str(p):sha(p) for p in sorted(files) if p.is_file()}


def main():
 if OUT.exists():raise FileExistsError(OUT)
 OUT.mkdir(parents=True);before=invariants();dump(OUT/'frozen-before.json',before)
 baseline_hash=sha(ROOT/'dist/0.2.3/FATSTACK.vst3/Contents/MacOS/FATSTACK')
 for rate in h.RATES:
  if json.loads((HOLDOUT/f'provenance-release023-{rate}.json').read_text())['binary_sha256']!=baseline_hash:raise ValueError('Saved baseline is not the frozen0.2.3 binary')
 h.render(HOLDOUT,HOST,PLUGIN,LABEL,False)
 h.analyze(HOLDOUT,'release023','reference',OUT/'baseline-analysis')
 h.analyze(HOLDOUT,LABEL,'reference',OUT/'candidate-analysis')
 baseline=json.loads((OUT/'baseline-analysis/results.json').read_text());candidate=json.loads((OUT/'candidate-analysis/results.json').read_text())
 old={(r['sample_rate'],r['case'],r['probe']):r for r in baseline['rows']};comparison=[]
 for row in candidate['rows']:
  previous=old[row['sample_rate'],row['case'],row['probe']]
  comparison.append({'rate':row['sample_rate'],'case':row['case'],'probe':row['probe'],'silent_input':row['silent_input'],
   'max_before':previous['max_sample_error'],'max_after':row['max_sample_error'],
   'rms_before':previous['raw_error_rms'],'rms_after':row['raw_error_rms'],
   'max_improved':row['max_sample_error']<previous['max_sample_error'],'max_regressed':row['max_sample_error']>previous['max_sample_error'],
   'rms_improved':row['raw_error_rms']<previous['raw_error_rms'],'rms_regressed':row['raw_error_rms']>previous['raw_error_rms'],
   'within_1e_minus6_before':previous['within_1e_minus6'],'within_1e_minus6_after':row['within_1e_minus6']})
 summaries=[]
 for rate in [None,*h.RATES]:
  for kind in ['all','audio','silence']:
   choose=lambda r:(rate is None or r.get('sample_rate',r.get('rate'))==rate) and (kind=='all' or r.get('silent_input')==(kind=='silence'))
   a=[r for r in baseline['rows'] if choose(r)];b=[r for r in candidate['rows'] if choose(r)];c=[r for r in comparison if choose(r)]
   summaries.append({'rate':rate,'kind':kind,'baseline':h.summary(a),'candidate':h.summary(b),
    'rms_improved':sum(r['rms_improved'] for r in c),'rms_regressed':sum(r['rms_regressed'] for r in c),
    'max_improved':sum(r['max_improved'] for r in c),'max_regressed':sum(r['max_regressed'] for r in c),
    'either_metric_regressed':sum(r['rms_regressed'] or r['max_regressed'] for r in c)})
 after=invariants();dump(OUT/'frozen-after.json',after)
 if before!=after:raise RuntimeError('Frozen inputs/plans/source/plugin changed during regression run')
 outputs={}
 for rate in h.RATES:
  for label in ['reference','release023',LABEL]:
   provenance=json.loads((HOLDOUT/f'provenance-{label}-{rate}.json').read_text())
   for record in provenance['files']:
    path=HOLDOUT/record['file'];actual=sha(path)
    if actual!=record['sha256']:raise ValueError('Saved/rendered output does not match provenance')
    outputs[str(path)]=actual
 dump(OUT/'outputs-sha256.json',outputs)
 report={'scope':'REUSED selection/regression suite, not a fresh holdout; raw complete recordings; no alignment, trim, level fit or model changes.',
  'baseline':'frozen0.2.3; saved binary hash matches current frozen bundle','candidate':'frozen0.2.4',
  'tolerance':1e-6,'summaries':summaries,'regressions':[r for r in comparison if r['rms_regressed'] or r['max_regressed']],
  'comparison':comparison,'baseline_summary':{k:baseline[k] for k in ['all','audio','silence','by_rate']},
  'candidate_summary':{k:candidate[k] for k in ['all','audio','silence','by_rate']}}
 dump(OUT/'comparison.json',report)
 lines=['# Reused 108-case regression:0.2.3 versus0.2.4','',report['scope'],'',
  '| Rate | Kind | Cases | Max before | Max after | Mean RMS before | Mean RMS after | RMS improved/regressed | Max improved/regressed |',
  '|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for row in summaries:
  a,b=row['baseline'],row['candidate'];lines.append(f"| {row['rate'] or 'all'} | {row['kind']} | {a['cases']} | {a['max_sample_error']:.9g} | {b['max_sample_error']:.9g} | {a['mean_raw_error_rms']:.9g} | {b['mean_raw_error_rms']:.9g} | {row['rms_improved']}/{row['rms_regressed']} | {row['max_improved']}/{row['max_regressed']} |")
 lines +=['','All individual failures and regressions are retained in comparison.json. Full raw per-case metrics and hashes are in baseline-analysis and candidate-analysis. Source/input/plan/plugin hashes remained unchanged. This reused suite does not replace the new unseen-v024 validation.']
 (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n')
 print(json.dumps(summaries,indent=2))

if __name__=='__main__':main()
