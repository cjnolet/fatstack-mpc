from pathlib import Path
O=Path(__file__).resolve().parent
p=O.parents[1]/'fatstack-twenty-agents-20261217/01-gain-mapping/run.py'
s=p.read_text().replace("fatstack-idle-wake-round2/fatstack-mpc","fatstack-twenty-short-wake/fatstack-mpc").replace("bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd","c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6")
a=s.index(" rows=json.loads((P/'minimal-wake/RECORDS.json')");b=s.index(" for job in json.loads",a)
s=s[:a]+''' shared=O.parent/'shared'
 rows=json.loads((shared/'DATASETS.json').read_text())
 if isinstance(rows,dict): rows=rows['records']
 for i,r in enumerate(rows):
  r['H0_case']=r.get('H0_case',r.get('case'));r['H1_case']=api.convert(r['H0_case'],48,72)
  r['golden']=r.get('golden')
'''+s[b:]
s=s.replace("'before_output':True", "'before_output':True,'prospective_successor_gates':{'baseline_cache':'Every shared141 H0 output word exact against current c655 goldens','neutral':'All unchanged Gain0 controls H0/H1 word exact','overlap_encoding':'decoded physical Gain deviation <=2e-5dB','overlap_reference':'Each full raw peak and RMS H1-H0 <=1e-6FS','expanded':'Expanded +/-36 cohort improves; all hot failures retained'},'prior_gate':'Previous strict any-RMS nonregression gate remains FAILED; this is a distinct prospective practical numeric successor, not reclassification of that study.'")
s=s.replace("'all114_cached_main_exact':True", "'all_current_cached_main_exact':True")
(O/'run.py').write_text(s)
