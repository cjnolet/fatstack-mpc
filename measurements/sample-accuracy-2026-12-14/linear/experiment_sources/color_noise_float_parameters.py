import numpy as np,ctypes,json,sys
from pathlib import Path
from scipy.optimize import least_squares
sys.path.insert(0,'tools');import research_sample_linear as m
rows=json.loads((m.ROOT/'color-rational-noise-coefficients.json').read_text());out=[]
for row in rows:
 sr=row['sr'];b0,b1,b2,a1,a2=np.array(row['measured'],np.float32).astype(float);c=-a1/(1+a2);w=np.arccos(c);fc=w*sr/(2*np.pi);r=(1-a2)/(1+a2);A=np.sqrt(1+2*(b0-1)/(1-a2));alpha=r*A;bw=2*np.arcsinh(alpha/np.sin(w))/np.log(2)*np.sin(w)/w
 out.append({'sr':sr,'color':row['color'],'fc':fc,'bw':bw,'db':40*np.log10(A),'coefficients_f32':[b0,b1,b2,a1,a2], 'float_max_round_error':float(np.max(abs(np.array(row['measured'])-[b0,b1,b2,a1,a2])))})
print(json.dumps(out,indent=2));(m.ROOT/'color-noise-float-parameters.json').write_text(json.dumps(out,indent=2)+'\n')
