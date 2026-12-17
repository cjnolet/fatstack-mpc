from pathlib import Path
import sys,json,hashlib,itertools,time
P=Path(__file__).resolve().parent; S=P.parent/'shared';sys.path.insert(0,str(S))
import runner_store as rs
import perceptual as pm

def dump(n,x):rs.dump(P/n,x)
def source(bw,slope):
 s=(S/'baseline.cpp').read_text()
 if bw!=1.893:s=s.replace('* 1.893 * w / sine','* '+repr(bw)+' * w / sine')
 if slope!=8.:s=s.replace('targetColorGain=8*color','targetColorGain='+repr(slope)+'*color')
 return s

def main():
 records=rs.datasets(); train=[i for i,r in enumerate(records) if r['rate']==48000 and r['case']['parameters']['Fatness']==0 and r['case']['parameters']['Color']>0 and not r['case'].get('events')];validation=[i for i in range(len(records)) if i not in train]
 grid=list(itertools.product([1.75,1.893,2.05],[7.6,8.,8.4])); protocol={'mechanism':'Two globally fixed physical Color filter bandwidth and boost slope constants; preserve frequency law and all other math','prior':'Prior raw MSE bandwidth fit failed. Deliberate new perceptual-shape objective; historical failure retained.','train_indices':train,'train_ids':[records[i]['id'] for i in train],'known_validation_indices':validation,'known_validation_ids':[records[i]['id'] for i in validation],'bounds':{'bandwidth_octaves':[1.75,2.05],'boost_dB_per_Color':[7.6,8.4]},'fixed_grid':grid,'budget':9,'objective':'Equal-record arithmetic mean shared/perceptual.py loss_dB_heuristic over active train records only','selection':'Minimum objective including baseline; exact ties prefer baseline then squared normalized distance to baseline then lexicographic constants. No forced changed candidate. Freeze one constant source before all known validation. No retuning.','scoring':'All fullraw and shared proxy; no output gain, alignment, normalization, trimming, per-setting tables or sealed data.','limits':'Known selection/regression data, not unseen; proxy is not audibility proof.'}
 dump('PROTOCOL.json',protocol);dump('SPLIT.json',{'train':train,'known_validation':validation})
 for j,(bw,slope) in enumerate(grid):(P/f'grid-{j:02d}.cpp').write_text(source(bw,slope))
 files=[Path(__file__),S/'runner_store.py',S/'runner.py',S/'baseline.cpp',S/'bridge.cpp',S/'FastApproxMath.h',S/'DATASETS.json',S/'perceptual.py',P.parent/'PERCEPTUAL-PROTOCOL.md',P/'PROTOCOL.json',P/'SPLIT.json']+list(P.glob('grid-*.cpp'))
 for r in records:files.extend(Path(r[k]) for k in ['input','reference','golden'] if r.get(k))
 dump('FROZEN-BEFORE-FIT.json',{'before_any_build_fit_or_output':True,'files':{str(p):rs.sha(p) for p in files}})
 results=[]
 for j,(bw,slope) in enumerate(grid):
  folder=P/'fit'/f'{j:02d}';rs.trial(folder,(P/f'grid-{j:02d}.cpp').read_text(),protocol,[records[i] for i in train]);scores=pm.trial_scores(folder)
  row={'index':j,'bw':bw,'slope':slope,'objective':scores['candidate_mean_loss_dB'],'baseline_objective':scores['baseline_mean_loss_dB'],'proxy_status':scores['status']};results.append(row);dump('FIT-RESULTS.json',results);print('FIT',row,flush=True)
 winner=min(results,key=lambda x:(x['objective'],(x['bw'],x['slope'])!=(1.893,8.),((x['bw']-1.893)/.3)**2+((x['slope']-8)/.8)**2,x['bw'],x['slope']))
 candidate=(P/f"grid-{winner['index']:02d}.cpp").read_text();(P/'candidate.cpp').write_text(candidate)
 dump('SELECTION-FROZEN.json',{'before_known_validation':True,'winner':winner,'source_sha256':rs.sha(P/'candidate.cpp'),'baseline_winner':(winner['bw'],winner['slope'])==(1.893,8.),'fit_results_sha256':rs.sha(P/'FIT-RESULTS.json'),'protocol_sha256':rs.sha(P/'PROTOCOL.json')})
 rs.trial(P/'trial',candidate,protocol,records);scores=pm.trial_scores(P/'trial')
 dump('FINAL-SUMMARY.json',{k:v for k,v in scores.items() if k!='rows'})
 for p,h in json.loads((P/'FROZEN-BEFORE-FIT.json').read_text())['files'].items():assert rs.sha(p)==h,p
 print('DONE',json.dumps({k:v for k,v in scores.items() if k!='rows'}),flush=True)
if __name__=='__main__':main()
