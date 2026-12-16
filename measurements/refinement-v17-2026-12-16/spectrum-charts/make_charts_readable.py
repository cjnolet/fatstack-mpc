"""Post-hoc visualizations of all frozen V14 spectral settings; no new DSP run."""
from pathlib import Path
import csv,hashlib,json,math,sys,platform
sys.dont_write_bytecode=True
import numpy as np
sys.path.append('/private/tmp/fatstack-v17-plot-deps')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
HERE=Path(__file__).resolve().parent
OUTPUT=HERE/'readable'
OUTPUT.mkdir(exist_ok=False)
SOURCE=HERE.parents[1]/'refinement-v14-2026-12-16/color-eq-lowlevel'
# HERE parents[1] is measurements/; the source is an already completed experiment.
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
analysis=read(SOURCE/'analysis/ANALYSIS.json')
assert analysis['source_freeze_sha256']=='5817b7d5b408e4df7ebddaa793987237156c74df29d62edbecd491a3df44d186'
pins={str(SOURCE/'analysis/ANALYSIS.json'):sha(SOURCE/'analysis/ANALYSIS.json'),str(SOURCE/'RAW-RESULTS.json'):sha(SOURCE/'RAW-RESULTS.json')}
assert pins[str(SOURCE/'RAW-RESULTS.json')]==analysis['raw_results_sha256']
def table(name):
 p=SOURCE/'analysis'/name
 assert sha(p)==analysis['files'][name]
 pins[str(p)]=sha(p)
 with p.open() as f:return list(csv.DictReader(f))
absolute=table('absolute-response.csv');relative=table('transfer.csv');stationary=table('stationarity.csv')
assert len(absolute)==len(relative)==55296 and len(stationary)==27648
assert all(r['defined']=='True' for r in absolute+relative+stationary)
COLORS=(0.,.125,.25,.5,.75,1.)
RATES=(44100,48000,96000);HISTORIES=('immediate','silent-first');LEVELS=('full','half');ROLES=('reference','h2-arm64')
def key(r):return (r['role'],int(r['rate']),r['history'],r['level'],float(r['color']),int(r['period']),int(r['channel']))
def group(rows):
 result={}
 for r in rows:result.setdefault(key(r),[]).append(r)
 for k,v in result.items():
  v.sort(key=lambda r:float(r['frequency_hz']))
  assert len(v)==96 and len({r['frequency_hz'] for r in v})==96
 return result
ab=group(absolute);rel=group(relative)
assert len(ab)==len(rel)==576
station={key(r)+(float(r['frequency_hz']),):r for r in stationary}
assert len(station)==27648
raw=read(SOURCE/'RAW-RESULTS.json')
raw_by={(int(r['rate']),r['history'],r['level'],float(r['color'])):r for r in raw['rows'] if r['kind']=='low'}
assert len(raw_by)==72

def phase_delta(a,b):
 d=float(a)-float(b)
 if d>180:d-=360
 if d<=-180:d+=360
 return d
paired=[];errors={}
for rate in RATES:
 for history in HISTORIES:
  for level in LEVELS:
   for color in COLORS:
    for period in (0,1):
     for channel in (0,1):
      k=(rate,history,level,color,period,channel)
      left,right=ab[('h2-arm64',)+k],ab[('reference',)+k]
      out=[]
      for a,b in zip(left,right):
       assert a['frequency_hz']==b['frequency_hz']
       f=float(a['frequency_hz'])
       sf=station[('h2-arm64',rate,history,level,color,1,channel,f)]
       sr=station[('reference',rate,history,level,color,1,channel,f)]
       row=dict(rate=rate,history=history,level=level,color=color,period=period,channel=channel,
        frequency_hz=f,reference_magnitude_db=float(b['magnitude_db']),fatstack_magnitude_db=float(a['magnitude_db']),
        magnitude_error_db=float(a['magnitude_db'])-float(b['magnitude_db']),
        reference_phase_degrees=float(b['phase_degrees']),fatstack_phase_degrees=float(a['phase_degrees']),
        phase_error_degrees=phase_delta(a['phase_degrees'],b['phase_degrees']),
        reference_period_stationarity_pass=sr['within_declared_limit']=='True',
        fatstack_period_stationarity_pass=sf['within_declared_limit']=='True')
       paired.append(row);out.append(row)
      errors[k]=out
assert len(paired)==27648
with (OUTPUT/'spectral-errors-all-settings.csv').open('x',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(paired[0]));w.writeheader();w.writerows(paired)
summary=[]
for rate in RATES:
 for history in HISTORIES:
  for level in LEVELS:
   for color in COLORS:
    rows=[r for r in paired if (r['rate'],r['history'],r['level'],r['color'])==(rate,history,level,color)]
    m=max(rows,key=lambda r:abs(r['magnitude_error_db']));p=max(rows,key=lambda r:abs(r['phase_error_degrees']))
    orig=raw_by[(rate,history,level,color)]
    summary.append(dict(rate=rate,history=history,level=level,color=color,
     max_absolute_spectral_error_db=abs(m['magnitude_error_db']),magnitude_error_frequency_hz=m['frequency_hz'],
     max_absolute_phase_error_degrees=abs(p['phase_error_degrees']),phase_error_frequency_hz=p['frequency_hz'],
     complete_stereo_peak_error_FS=orig['metrics']['all']['max_FS'],complete_stereo_RMS_error_FS=orig['metrics']['all']['RMS_FS'],
     whole_record_byte_exact=orig['metrics']['all']['byte_exact']))
with (OUTPUT/'settings-summary.csv').open('x',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
mag_max=max(abs(r['magnitude_error_db']) for r in paired)
phase_max=max(abs(r['phase_error_degrees']) for r in paired)
err_limit=max(.01,math.ceil(mag_max*110)/100)
ylo=math.floor(min(float(r['magnitude_db']) for r in absolute)/5)*5
yhi=math.ceil(max(float(r['magnitude_db']) for r in absolute)/5)*5
plt.rcParams.update({'font.size':9,'axes.titlesize':11,'axes.labelsize':9,'figure.facecolor':'white','axes.spines.top':False,'axes.spines.right':False,'savefig.facecolor':'white','svg.fonttype':'none'})
SF='#087f8c';FAT='#8d3ec0';ERR='#b44418';FLAG='#e39400'
figdir=OUTPUT/'figures';figdir.mkdir(exist_ok=False)
figures=[]
def axis(ax):
 ax.set_xscale('log');ax.set_xlim(20,20000)
 ax.set_xticks([20,100,1000,10000,20000],['20','100','1k','10k','20k'])
 ax.grid(True,alpha=.17,which='both');ax.tick_params(labelsize=8)
def save(fig,name,pdf):
 for ext in ('png','svg'):
  p=figdir/(name+'.'+ext);fig.savefig(p,dpi=150)
  figures.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 pdf.savefig(fig);plt.close(fig)
with PdfPages(OUTPUT/'FATSTACK-versus-Sausage-Fattener-spectra.pdf',metadata={'Title':'Measured FATSTACK and Sausage Fattener spectra','Subject':'Frozen V14 measured data; post-hoc visualization, no fits or audio alignment'}) as pdf:
 for rate in RATES:
  for history in HISTORIES:
   for level in LEVELS:
    fig=plt.figure(figsize=(15,11))
    grid=fig.add_gridspec(2,3,left=.065,right=.98,bottom=.17,top=.86,hspace=.30,wspace=.25)
    for index,color in enumerate(COLORS):
     sub=grid[index//3,index%3].subgridspec(2,1,height_ratios=(3,1.25),hspace=.05)
     top=fig.add_subplot(sub[0]);bottom=fig.add_subplot(sub[1],sharex=top)
     for period in (0,1):
      alpha=.25 if period==0 else .95
      for role,paint,style in (('reference',SF,'-'),('h2-arm64',FAT,'--')):
       data=ab[(role,rate,history,level,color,period,0)]
       top.plot([float(r['frequency_hz']) for r in data],[float(r['magnitude_db']) for r in data],color=paint,linestyle=style,alpha=alpha,lw=1.7 if period else 1.)
      data=errors[(rate,history,level,color,period,0)]
      bottom.plot([r['frequency_hz'] for r in data],[r['magnitude_error_db'] for r in data],color=ERR,lw=1.2,alpha=alpha)
     data=errors[(rate,history,level,color,1,0)]
     bad=[r for r in data if not r['reference_period_stationarity_pass'] or not r['fatstack_period_stationarity_pass']]
     if bad:bottom.scatter([r['frequency_hz'] for r in bad],[r['magnitude_error_db'] for r in bad],marker='x',s=26,color=FLAG,zorder=5)
     peak=max(abs(r['magnitude_error_db']) for period in (0,1) for r in errors[(rate,history,level,color,period,0)])
     top.set_title(f'Color {100*color:g}%   |   max |difference| {peak:.5g} dB',loc='left',pad=8)
     top.set_ylim(ylo,yhi);bottom.set_ylim(-err_limit,err_limit)
     top.set_ylabel('Output / input (dB)');bottom.set_ylabel('Δ dB')
     bottom.axhline(0,color='#666666',lw=.7);bottom.set_xlabel('Frequency (Hz)')
     for ax in (top,bottom):axis(ax)
     top.tick_params(labelbottom=False)
    hist='audio starts immediately' if history=='immediate' else 'silent startup before audio'
    fig.suptitle(f'Measured whole-plugin frequency response · {rate/1000:g} kHz\n{hist} · {level} multisine probe',x=.065,y=.97,ha='left',fontsize=18)
    fig.text(.065,.895,'Fatness 0%  ·  Gain measured 0.25× (about −12.04 dB)  ·  FATSTACK Output 0 dB  ·  left channel',fontsize=10)
    fig.legend([Line2D([0],[0],color=SF,lw=2),Line2D([0],[0],color=FAT,lw=2,ls='--'),Line2D([0],[0],color=ERR,lw=1.4),Line2D([0],[0],color=FLAG,marker='x',ls='')],['Sausage Fattener 1.4.1','FATSTACK 0.2.9','FATSTACK − reference','Period-stability check failed'],loc='upper right',bbox_to_anchor=(.98,.925),ncol=2,frameon=False,fontsize=9)
    fig.text(.065,.044,'96 measured tones, 20 Hz–20 kHz. Lines join samples; no response fit. Bold: second 2 s period; faint: first.\nOrange × retains a failed 0.01 dB / 0.1° between-period stability check. Common difference scale across every page.\nSpectra are windowed diagnostics. Complete stereo recordings remain unaligned and are scored separately; no sonic-identity claim.',fontsize=9,color='#444444',linespacing=1.5)
    save(fig,f'spectrum-{rate}-{history}-{level}',pdf)
 # Explicitly secondary Color/C0 EQ shape, full level, with all settings/rates/histories.
 fig,axs=plt.subplots(3,2,figsize=(15,12),sharex=True,sharey=True)
 palette=('#555555','#0072b2','#e69f00','#009e73','#cc79a7','#d55e00')
 for i,rate in enumerate(RATES):
  for j,history in enumerate(HISTORIES):
   ax=axs[i,j]
   for color,paint in zip(COLORS,palette):
    for period in (0,1):
     for role,style in (('reference','-'),('h2-arm64','--')):
      data=rel[(role,rate,history,'full',color,period,0)]
      ax.plot([float(r['frequency_hz']) for r in data],[float(r['magnitude_db']) for r in data],color=paint,linestyle=style,lw=1.5 if period else .7,alpha=.9 if period else .2)
   axis(ax);ax.set_ylim(-.4,8.7);ax.set_title(f'{rate/1000:g} kHz · '+('immediate audio' if history=='immediate' else 'silent startup'))
   ax.set_ylabel('Color / same-plugin Color 0 (dB)')
   if i==2:ax.set_xlabel('Frequency (Hz)')
 fig.suptitle('How Color changes the EQ shape\nSolid: Sausage Fattener · dashed: FATSTACK',fontsize=18,y=.98)
 fig.legend([Line2D([0],[0],color=c,lw=2) for c in palette],[f'Color {100*c:g}%' for c in COLORS],loc='upper center',bbox_to_anchor=(.5,.915),ncol=6,frameon=False)
 fig.subplots_adjust(left=.08,right=.98,bottom=.12,top=.87,hspace=.3,wspace=.2)
 fig.text(.08,.035,'Secondary Color/C0 ratios from measured data; each product uses its own matched Color-zero recording.\nColor 0 is flat by definition here and does not establish whole-plugin equality or unity. Fatness 0%, quarter Gain, full probe.\nBoth measured periods shown; all channels, levels, frequencies and stationarity failures remain in the exported data.',fontsize=10,color='#444444',linespacing=1.5)
 save(fig,'color-eq-shapes-all-rates',pdf)
 # Phase mismatch is separate from gain mismatch and is not corrected with a delay.
 fig,axs=plt.subplots(2,3,figsize=(15,9),sharex=True,sharey=True)
 for ax,color in zip(axs.flat,COLORS):
  for rate,paint in zip(RATES,('#0072b2','#009e73','#cc3311')):
   for history,style in zip(HISTORIES,('-','--')):
    for period in (0,1):
     data=errors[(rate,history,'full',color,period,0)]
     ax.plot([r['frequency_hz'] for r in data],[r['phase_error_degrees'] for r in data],color=paint,ls=style,lw=1.3 if period else .7,alpha=.9 if period else .2)
  axis(ax);ax.axhline(0,lw=.6,color='#666666');ax.set_ylim(-phase_max*1.12,phase_max*1.12)
  ax.set_title(f'Color {100*color:g}%');ax.set_ylabel('FATSTACK − reference (degrees)');ax.set_xlabel('Frequency (Hz)')
 fig.suptitle('Phase mismatch across the audio spectrum\nFull probe · Fatness 0% · Gain about −12.04 dB',fontsize=18,y=.98)
 handles=[Line2D([0],[0],color=c,lw=2) for c in ('#0072b2','#009e73','#cc3311')]+[Line2D([0],[0],color='#444444',ls=s) for s in ('-','--')]
 fig.legend(handles,['44.1 kHz','48 kHz','96 kHz','Immediate audio','Silent startup'],loc='upper center',bbox_to_anchor=(.5,.88),ncol=5,frameon=False)
 fig.subplots_adjust(left=.08,right=.98,bottom=.15,top=.82,hspace=.35,wspace=.2)
 fig.text(.08,.04,'Circular phase difference from the measured complex responses; no fitted lag, alignment or delay compensation.\nBoth periods shown: bold second, faint first. Equal onset latency does not imply equal frequency-dependent phase.\nAbsolute-response period-stability failures remain marked in the spectrum pages and in the CSV export.',fontsize=10,color='#444444',linespacing=1.5)
 save(fig,'phase-mismatch-all-rates',pdf)
for name,digest in pins.items():assert sha(name)==digest
receipt=dict(status='POST_HOC_MEASURED_SPECTRUM_CHARTS_NOT_NEW_VALIDATION',source_files=pins,
 helper_sha256=sha(__file__),python=platform.python_version(),numpy=np.__version__,matplotlib=matplotlib.__version__,
 absolute_response_rows=len(absolute),relative_Color_C0_rows=len(relative),paired_error_rows=len(paired),settings=len(summary),
 all_96_bins_per_curve_defined=True,all_defined_bins_retained=True,channels_exported=[0,1],periods_exported=[0,1],
 plotted_channel=0,both_periods_plotted=True,failed_original_stationarity_tests=400,
 common_magnitude_error_axis_limits=[-err_limit,err_limit],whole_plugin_magnitude_axis_limits=[ylo,yhi],
 max_absolute_whole_plugin_magnitude_error_db=mag_max,max_absolute_phase_error_degrees=phase_max,
 no_new_audio_model_fit_gain_normalization_alignment_or_delay_compensation=True,
 primary_raw_scores_unchanged=True,original_whole_record_exact_count=raw['whole_record_byte_exact'],
 figures=figures,pdf=dict(path=str(OUTPUT/'FATSTACK-versus-Sausage-Fattener-spectra.pdf'),sha256=sha(OUTPUT/'FATSTACK-versus-Sausage-Fattener-spectra.pdf')),
 exports={name:sha(OUTPUT/name) for name in ('spectral-errors-all-settings.csv','settings-summary.csv')})
with (OUTPUT/'CHARTS-COMPLETE.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(dict(pages=14,figures=len(figures),settings=len(summary),magnitude_error_max_db=mag_max,phase_error_max_degrees=phase_max,receipt_sha256=sha(OUTPUT/'CHARTS-COMPLETE.json'))))
