"""Root-owned final documentation; requires the complete rejected-trial result."""
import json
from pathlib import Path

ROOT = Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
V11 = Path(__file__).resolve().parents[1]
r = json.loads((V11/'color-own-wake/RESULTS.json').read_text())
assert len(r['rows']) == 822
assert r['passed_existing_data_mechanism_gate'] is False, 'Passing trial needs further validation, not this rejection closeout'
target = next(x for x in r['rows'] if x['key'] == 'main-r44100-delayed/automation_jumps/probe.wav')
parity = json.loads((V11/'color-own-wake/BASELINE-REFACTOR-PARITY.json').read_text())
assert parity['all822_byte_exact']
words = sum(x['native_vs_actual_golden']['words'] for x in parity['records'])
overview = V11/'README.md'
s = overview.read_text()
old = '''Production remains raw/Desktop **0.2.9** and MPC **0.2.21**. No iteration-11
algorithm is accepted at this checkpoint. The own-first-Color-wake trial below
is still running; this index will be finalized after its complete selection
results. The installed MPC is unchanged.'''
new = '''Production remains raw/Desktop **0.2.9** and MPC **0.2.21**. No iteration-11
algorithm is accepted. The separate-log compressor graphs are rejected, and the
isolated first-Color-wake candidate fails its original complete selection gates.
The installed MPC is unchanged.'''
assert s.count(old) == 1
s = s.replace(old, new)
old = '**Trial result pending.** No provisional source in this directory is a release.'
failed = [k for k, v in r['gates'].items() if not v]
new = (f'**Rejected.** All 822 unchanged/native/refactor recordings first matched the actual\n'
       f'H2 goldens over **{words:,} sample words exactly**. The candidate then\n'
       f'failed {len(failed)} of its five original gates. Complete mean RMS changes\n'
       f'from `{r["before_overall_mean_RMS_FS"]:.12g}` to `{r["after_overall_mean_RMS_FS"]:.12g}` FS.\n'
       f'The targeted delayed-jump peak changes from `{target["before"]["peak_FS"]:.12g}`\n'
       f'to `{target["after"]["peak_FS"]:.12g}` FS; its RMS changes from\n'
       f'`{target["before"]["rms_FS"]:.12g}` to `{target["after"]["rms_FS"]:.12g}` FS.\n\n'
       'See [the complete trial report](color-own-wake/REPORT.md) and\n'
       '[independent score audit](color-own-wake-audit/REPORT.md) for every cohort,\n'
       'regression, tie and gate. No candidate source is synchronized into the raw\n'
       'plugin, desktop or MPC wrapper; no release follows from this trial.')
assert s.count(old) == 1
overview.write_text(s.replace(old, new))

p = ROOT/'README.md'
s = p.read_text()
old = 'Iteration10 retains raw0.2.9/MPC0.2.21. Two compressor candidates failed complete-record regression gates and were rejected. New paired measurements constrain the active-compression difference, but improvements in a diagnostic or one startup case did not generalize to hot Gain automation and Color. No replacement DSP is released or installed. See [the investigation and all retained failures](measurements/refinement-v10-2026-12-15/README.md).'
new = 'Iteration11 retains raw0.2.9/MPC0.2.21 and reconciles the other chat’s three-knob benchmark. That benchmark exposes substantial Color and startup/automation gaps; 84/978 primary comparisons pass the strict 1e−6 FS peak limit, which is not a sonic-similarity percentage. An isolated first-Color-wake candidate fails its original 822-record selection gates and is rejected. Exact compressor constraints also rule out fixing the current rounded-ratio graph by replacing its helper alone. No replacement DSP is released or installed. See [the investigation, full raw results and retained failures](measurements/refinement-v11-2026-12-15/README.md) and [the joint-control benchmark](measurements/three-knob-benchmark-2026-12-15/REPORT.md).'
assert s.count(old) == 1
p.write_text(s.replace(old, new))

p = ROOT/'docs/REFERENCE-MATCHING-POLICY.md'
s = p.read_text()
assert 'Iteration11' not in s
s += '''
Iteration11 reconciles the independently recorded three-knob benchmark and
rejects an isolated first-Color-wake change under its original 822-record gates.
All 822 baseline/refactor recordings first reproduce the current actual VST3
exactly. Preserve the broad joint-control failures alongside isolated-path
successes. A silent-first Color instrument fails its declared matched-zero
sign predicate; its small floor explanation does not retroactively pass that
gate or authorize coefficient extraction. A new current209 trace replay also
preserves the conditional same-rounded-ratio/different-reference-reduction
conflict, so a helper-only retune cannot solve that fixed graph. No new DSP is
accepted. See measurements/refinement-v11-2026-12-15/README.md.
'''
p.write_text(s)
print('Final rejected-trial overview and live documentation updated; runtime unchanged.')
