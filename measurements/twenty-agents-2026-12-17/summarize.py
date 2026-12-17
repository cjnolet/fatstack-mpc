from pathlib import Path
import collections,hashlib,json,subprocess
O=Path(__file__).resolve().parent
A=json.loads((O/'COORDINATOR-METRIC-AUDIT.json').read_text());groups=collections.defaultdict(dict)
for r in A['rows']:groups[r['experiment']].setdefault(r['record'],{})[r['model']]=r
names={1:'Gain range and inverse',2:'Float compressor audio',3:'Exact Color unity subspace',4:'Double FMA Color kernel',5:'Limiter audio boundaries',6:'Half-angle Color trig',7:'Residual Color realization',8:'Power-coordinate Color smoothing',9:'Log-frequency smoothing',10:'Smoothstep coefficient interpolation',11:'Public-fastapprox sinh alpha',12:'Double exp2 amplitude',13:'Explicit envelope FMA',14:'Normalized Fatness decode',15:'Normalized Color decode',16:'Float attack coefficient',17:'Double expm1 release',18:'Exact short-initial-idle recovery',19:'Bilinear measured-HP rate warp',20:'Off-anchor public scalar'}
rows=[]
for folder,records in sorted(groups.items()):
 n=int(folder[:2]);items=list(records.values());im=sum(p['H1']['rms_FS']<p['H0']['rms_FS'] for p in items);reg=sum(p['H1']['rms_FS']>p['H0']['rms_FS'] for p in items);pk=sum(p['H1']['peak_FS']>p['H0']['peak_FS'] for p in items);passes=[sum(p[m]['peak_FS']<=1e-6 for p in items) for m in ['H0','H1']]
 rows.append({'agent':n,'folder':folder,'hypothesis':names[n],'primary_records':len(items),'rms_improved':im,'rms_regressed':reg,'peak_regressed':pk,'numeric_passes_H0_H1':passes})
assert len(rows)==20 and {r['agent'] for r in rows}==set(range(1,21))
(O/'EXPERIMENT-SUMMARY.json').write_text(json.dumps({'agents':20,'primary_complete_outputs_independently_rescored':A['outputs'],'rows':rows},indent=2)+'\n')
lines=['| Agent | Tested idea | Records | RMS better / worse | Peak regressions | Outcome |','| --- | --- | ---: | ---: | ---: | --- |']
for r in rows:
 n=r['agent'];outcome='Strict numerical rejection' if r['rms_regressed'] or r['peak_regressed'] else 'No measurable output benefit' if not r['rms_improved'] else 'Promising; see fixed-source follow-ups'
 if n==1:outcome='Real range benefit; strict regression and compatibility limits'
 if n==19:outcome='6/8 off-anchor improvements; 2 regressions'
 lines.append(f"| {n:02d} | [{r['hypothesis']}]({r['folder']}/REPORT.md) | {r['primary_records']} | {r['rms_improved']} / {r['rms_regressed']} | {r['peak_regressed']} | {outcome} |")
(O/'EXPERIMENT-TABLE.md').write_text('\n'.join(lines)+'\n')
base=json.loads((O/'SESSION-SOURCE-BASELINE.json').read_text());repo=Path(base['path']);changed=[p for p,h in base['files'].items() if not (repo/p).is_file() or hashlib.sha256((repo/p).read_bytes()).hexdigest()!=h]
assert not changed,changed
report={'all_original_inventoried_sources_unchanged':True,'files':len(base['files']),'head_unchanged':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==base['head'],'status_unchanged':subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True)==base['status'],'review_checkout':'/Users/cnolet/.codex/worktrees/fatstack-twenty-short-wake/fatstack-mpc','raw_candidate_sha256':'c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6'}
(O/'SOURCE-AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
print({'agents':len(rows),'independently_rescored':A['outputs'],'source_audit':report})
