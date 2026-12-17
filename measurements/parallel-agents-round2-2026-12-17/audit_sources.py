from pathlib import Path
import hashlib,json,subprocess
O=Path(__file__).resolve().parent
baseline=json.loads((O/'SESSION-BASELINE.json').read_text());rows={}
for label,record in baseline['repositories'].items():
 root=Path(record['path']);changed=[p for p,h in record['files'].items() if not (root/p).is_file() or hashlib.sha256((root/p).read_bytes()).hexdigest()!=h]
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();status=subprocess.check_output(['git','status','--porcelain'],cwd=root,text=True)
 rows[label]={'source_files':len(record['files']),'changed_source_files':changed,'head_unchanged':head==record['head'],'status_unchanged':status==record['status']}
 assert not changed,(label,changed)
target=Path('/Users/cnolet/.codex/worktrees/fatstack-idle-wake-round2/fatstack-mpc')
expected={'plugins/Fatstack/src/Fatstack.cpp':'bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd','mpc-skin/plugins/Fatstack/src/FatstackCore.h':'f3655dfe32dfcbfc1e411bf343805e6d0ef25ddc1b0c9b51ca91bab70e4e6c01'}
for file,h in expected.items():assert hashlib.sha256((target/file).read_bytes()).hexdigest()==h,file
result={'all_original_source_files_preserved':True,'repositories':rows,'review_checkout':str(target),'review_candidate_sha256':expected}
(O/'SOURCE-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
