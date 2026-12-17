"""One-pass descriptive coordinates of existing LS representatives; no refit."""
from pathlib import Path
import hashlib,json,math,subprocess,sys
P=Path(__file__).resolve().parent
R=P.parent/'color-lti-family-diagnostic'
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def read(q):return json.loads(q.read_text())
def put(q,x):
 with q.open('x')as f:json.dump(x,f,indent=2,allow_nan=False);f.write('\n')
def checks():
 f=read(P/'SOURCE-BEFORE.json')
 for q,h in f['files'].items():assert sha(Path(q))==h,q
 b=read(R/'HEAD-BINDING.json')
 assert subprocess.check_output(['/usr/bin/git','-C',b['canonical'],'rev-parse','HEAD'],text=True).strip()==b['canonical_head']
 for q,h in b['canonical_files'].items():assert sha(Path(q))==h,q
 for q,m in b['canonical_modes'].items():assert Path(q).stat().st_mode==m,q
 return f
if sys.flags.optimize:raise RuntimeError('Assertions required')
checks();assert not(P/'RESULTS.json').exists()
source=read(R/'analysis/RESULTS.json');assert len(source['groups'])==36
rows=[]
for g in source['groups']:
 row={k:g[k] for k in ('rate','history','color','status','identifiability','representative_stability')}
 if 'representative' not in g:
  row['coordinate_status']='NO_REPRESENTATIVE';rows.append(row);continue
 b0,b1,b2,a1,a2=g['representative']['binary64_values']
 row['representative']=g['representative']
 row['coupling_residuals']=dict(b1_minus_a1=b1-a1,b0_plus_b2_minus_1_minus_a2=(b0+b2)-(1+a2))
 # These are algebraic extrapolations of the effective LS representative.
 # The input table has no DC or Nyquist observation.
 for name,n,d in [('DC',b0+b1+b2,1+a1+a2),('Nyquist',b0-b1+b2,1-a1+a2)]:
  value=n/d if d else None
  row[name+'_representative_extrapolation']=dict(numerator=n,denominator=d,defined=value is not None and math.isfinite(value),value=value if value is not None and math.isfinite(value) else None,not_a_measured_response=True)
 if g['color']==0 or g['identifiability']['rank']<5:
  row['coordinate_status']='NOT_INVERTED_NONUNIQUE_UNITY_REPRESENTATIVE';rows.append(row);continue
 denominator=1+a2
 cosine=-a1/denominator if denominator else None
 gain_den=1-a2
 gain_ratio=(b0-b2)/gain_den if gain_den else None
 row['ideal_peaking_inversion_prerequisites']=dict(cosine=cosine,gain_ratio=gain_ratio,one_plus_a2=denominator,one_minus_a2=gain_den)
 if cosine is None or gain_ratio is None or not -1<cosine<1 or gain_ratio<=0:
  row['coordinate_status']='IDEAL_INVERSION_UNDEFINED';rows.append(row);continue
 w=math.acos(cosine);sine=math.sin(w);amplitude=math.sqrt(gain_ratio)
 alpha=(1-a2)/(1+a2)*amplitude
 row['ideal_peaking_coordinates']=dict(frequency_Hz=w*g['rate']/(2*math.pi),gain_dB=20*math.log10(gain_ratio),bandwidth_octaves=2/math.log(2)*sine/w*math.asinh(alpha/sine),alpha=alpha)
 row['coordinate_status']='DESCRIPTIVE_IDEAL_INVERSION_WITH_UNENFORCED_COUPLING_RESIDUALS'
 rows.append(row)
assert len(rows)==36
checks()
put(P/'RESULTS.json',dict(groups=rows,source_before_sha256=sha(P/'SOURCE-BEFORE.json'),source_LS_results_sha256=sha(R/'analysis/RESULTS.json'),python=sys.version,not_private_coefficients_or_product_endpoints=True,no_refit_rounding_search_projection_audio_read_or_score_change=True,limits='Ideal peaking coordinates derived from the selected effective representative; unconstrained coupling residuals mean these need not describe an exact peaking EQ. Rank/condition/nonuniqueness and representative stability retained. DC/Nyquist are extrapolations, not measurements. No uncertainty bound or mechanism selection is established.'))
print('All36 descriptive representatives retained; no product coefficients written.')
