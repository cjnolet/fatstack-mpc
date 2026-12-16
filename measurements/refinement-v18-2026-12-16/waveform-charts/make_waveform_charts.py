"""Post-hoc complete accepted-H0/reference waveform views; no DSP render."""
from pathlib import Path
import csv,hashlib,json,math,sys
sys.dont_write_bytecode=True
import numpy as np
from scipy.io import wavfile
sys.path.append('/private/tmp/fatstack-v17-plot-deps')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
HERE=Path(__file__).resolve().parent
SELECT=HERE.parent/'waveform-chart-selection/SELECTION.json'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(SELECT)=='4472d86815258594c28f86090c427bbecd4fcddfbac9575fb82616061486883f'
selection=json.loads(SELECT.read_text())
CASES=[('static-lowcolor-96k','main-r96000-immediate/grid_F2_C1_G2/probe.wav','Static: Fatness 50%, Color 25%, Gain 0 dB','Known weak setting; no automation or endpoint Gain.'),('rapid-automation-44k','main-r44100-delayed/automation_jumps/probe.wav','Rapid multi-control automation stress test','Post-hoc worst complete-record peak and RMS of all 930 cases; not typical use.'),('highgain-stress-96k','main-r96000-immediate/grid_F4_C1_G4/probe.wav','High-drive stress: Fatness 100%, Color 25%, Gain +36 dB','Post-hoc largest static-grid RMS; deliberately extreme Gain.'),('centered-controls-48k','main-r48000-immediate/grid_F2_C2_G2/probe.wav','Centered controls: Fatness 50%, Color 50%, Gain 0 dB','Chosen by ordinary control coordinates, not by error rank.')]
SF='#087f8c';FAT='#8d3ec0';ERR='#b44418';SHADE='#e6a23c'
plt.rcParams.update({'font.size':9,'axes.titlesize':10,'axes.labelsize':9,'path.simplify':False,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','figure.facecolor':'white','savefig.facecolor':'white'})
figdir=HERE/'figures';figdir.mkdir(exist_ok=False)
exports=HERE/'overview-envelopes';exports.mkdir(exist_ok=False)
allresults=[];artifacts=[]
def db(x):return 20*math.log10(x) if x else None
def load(path,expected,row):
 assert sha(path)==expected,path
 rate,a=wavfile.read(path)
 assert rate==row['rate'] and a.shape==(row['frames'],2) and a.dtype==np.float32 and np.isfinite(a).all(),path
 return np.ascontiguousarray(a)
def bins(a,edges):
 lo=np.minimum.reduceat(a,edges[:-1],axis=0);hi=np.maximum.reduceat(a,edges[:-1],axis=0)
 assert np.array_equal(lo.min(axis=0),a.min(axis=0)) and np.array_equal(hi.max(axis=0),a.max(axis=0))
 return lo,hi
with PdfPages(HERE/'FATSTACK-waveform-comparisons.pdf',metadata={'Title':'Complete unaligned FATSTACK and Sausage Fattener waveforms','Subject':'Accepted raw209 versus reference; explicitly selected examples, no model processing or alignment'}) as pdf:
 for slug,key,title,context in CASES:
  item=selection['details'][key];row=item['record'];old=item['full_raw_metrics']['all'];rate=row['rate'];N=row['frames']
  # Golden is the cached accepted-H0 waveform only because its exact raw identity
  # to accepted native209 is proven and checked again below, not by folder name.
  a=load(row['golden'],item['H0_expected_sha256'],row);b=load(row['reference'],item['reference_expected_sha256'],row)
  assert hashlib.sha256(a.astype('<f4',copy=False).tobytes()).hexdigest()==item['proof_record']['golden_raw_sha256']
  assert sha(row['input'])==item['input_expected_sha256']
  delta=a.astype(np.float64)-b.astype(np.float64);absolute=np.abs(delta)
  peak=float(absolute.max());rms=float(np.sqrt(np.mean(delta*delta)));ref_rms=float(np.sqrt(np.mean(b.astype(np.float64)**2)))
  peak_frame,peak_ch=map(int,np.unravel_index(np.argmax(absolute),absolute.shape))
  equal=int(np.count_nonzero(a.view(np.uint32)==b.view(np.uint32)))
  assert peak==old['peak_FS'] and abs(rms-old['rms_FS'])<=1e-15 and abs(ref_rms-old['reference_rms_FS'])<=1e-15
  assert equal==old['equal_words'] and [peak_frame,peak_ch]==old['peak_at_frame_channel']
  W=min(N,max(1,round(.05*rate)));energy=np.mean(delta*delta,axis=1);cumulative=np.r_[0.,np.cumsum(energy,dtype=np.float64)]
  sums=cumulative[W:]-cumulative[:-W];start=int(np.argmax(sums));stop=start+W
  win_rms=float(np.sqrt(np.mean(delta[start:stop]**2)));win_ch=int(np.argmax(np.mean(delta[start:stop]**2,axis=0)))
  zoom_n=min(256,N);zstart=max(0,min(N-zoom_n,peak_frame-zoom_n//2));zstop=zstart+zoom_n
  edges=np.linspace(0,N,min(1024,N)+1,dtype=np.int64);assert edges[0]==0 and edges[-1]==N and np.all(np.diff(edges)>0)
  al,ah=bins(a,edges);bl,bh=bins(b,edges);dl,dh=bins(delta,edges)
  times=(edges[:-1]+edges[1:]-1)/(2*rate)
  export=exports/(slug+'.csv')
  with export.open('x',newline='') as f:
   fields=['begin_frame','end_frame_exclusive','center_time_seconds']+[f'{product}_{ch}_{bound}' for product in ('reference','fatstack','difference') for ch in ('left','right') for bound in ('min','max')]
   writer=csv.writer(f);writer.writerow(fields)
   for i in range(len(times)):
    values=[int(edges[i]),int(edges[i+1]),float(times[i])]
    for low,high in ((bl,bh),(al,ah),(dl,dh)):
     for ch in (0,1):values.extend([float(low[i,ch]),float(high[i,ch])])
    writer.writerow(values)
  audio_limit=max(.001,1.05*max(float(np.max(np.abs(a))),float(np.max(np.abs(b)))))
  error_limit=max(1e-12,1.05*peak);magnification=audio_limit/error_limit
  fig,axs=plt.subplots(3,2,figsize=(16,13));fig.subplots_adjust(left=.065,right=.98,bottom=.14,top=.79,hspace=.52,wspace=.2)
  for ch in (0,1):
   full=axs[0,ch];res=axs[1,ch]
   for low,high,paint in ((bl,bh,SF),(al,ah,FAT)):
    full.vlines(times,low[:,ch],high[:,ch],color=paint,lw=.7,alpha=.65)
   res.vlines(times,dl[:,ch],dh[:,ch],color=ERR,lw=.7,alpha=.8)
   full.set_ylim(-audio_limit,audio_limit);res.set_ylim(-error_limit,error_limit)
   full.set_title(f'Complete {("LEFT","RIGHT")[ch]} output · common scale for both products',loc='left')
   res.set_title(f'Complete {("LEFT","RIGHT")[ch]} difference · own axis, {magnification:.3g}× visual magnification',loc='left')
   for ax in (full,res):
    ax.set_xlim(0,N/rate);ax.set_xlabel('Original recording time (s)');ax.set_ylabel('Amplitude (FS)');ax.grid(alpha=.18)
    if row['prefix']:ax.axvspan(0,row['prefix']/rate,color='#aaaaaa',alpha=.08)
    ax.axvspan(start/rate,stop/rate,color=SHADE,alpha=.14)
    ax.axvline(peak_frame/rate,color='#ba2545',lw=.8,alpha=.8)
    for event in row['events']:ax.axvline(event['frame']/rate,color='#666666',ls=':',lw=.5,alpha=.45)
  def zoom(ax,begin,end,ch,label):
   t=np.arange(begin,end)/rate
   ax.plot(t,b[begin:end,ch],color=SF,lw=1.6,label='Reference')
   ax.plot(t,a[begin:end,ch],color=FAT,ls='--',lw=1.2,label='FATSTACK',marker='.' if end-begin<=256 else None,markersize=2)
   combined=np.r_[a[begin:end,ch],b[begin:end,ch]];low=float(combined.min());high=float(combined.max());pad=max((high-low)*.12,.0001)
   ax.set_ylim(low-pad,high+pad);ax.set_xlim(begin/rate,(end-1)/rate)
   ax.set_title(label,loc='left');ax.set_ylabel(f'{("LEFT","RIGHT")[ch]} amplitude (FS)');ax.set_xlabel('Original recording time (s)');ax.grid(alpha=.18)
   for event in row['events']:
    if begin<=event['frame']<end:ax.axvline(event['frame']/rate,color='#666666',ls=':',lw=.8)
  zoom(axs[2,0],start,stop,win_ch,f'Worst 50 ms stereo-RMS window · error RMS {win_rms:.6g} FS')
  zoom(axs[2,1],zstart,zstop,peak_ch,f'256-sample peak zoom · frame {peak_frame}, {("LEFT","RIGHT")[peak_ch]}')
  axs[2,1].axvline(peak_frame/rate,color='#ba2545',lw=.8)
  fig.suptitle(title+f'\n{rate/1000:g} kHz · {N/rate:.6g} s · synthetic benchmark · accepted FATSTACK 0.2.9',x=.065,y=.985,ha='left',fontsize=18)
  fig.legend([Line2D([0],[0],color=SF,lw=2),Line2D([0],[0],color=FAT,ls='--',lw=2),Line2D([0],[0],color=ERR,lw=2),Line2D([0],[0],color='#ba2545',lw=1)],['Sausage Fattener 1.4.1','FATSTACK','FATSTACK − reference','Global peak error time'],loc='upper left',bbox_to_anchor=(.06,.923),ncol=4,frameon=False)
  fig.text(.065,.858,f'Complete stereo peak error: {peak:.9g} FS ({db(peak):.2f} dBFS)   |   RMS error: {rms:.9g} FS ({db(rms):.2f} dBFS)   |   RMS error / reference: {db(rms/ref_rms):.2f} dB',fontsize=11)
  fig.text(.065,.831,context,fontsize=10,color='#444444')
  fig.text(.065,.038,'Every original stereo sample contributes to full-record metrics and min/max overview bins; no sample alignment, time shift, gain fit, normalization or tail trimming.\nTop row: the same amplitude axis for both products. Middle row: unscaled residual values on an explicitly magnified axis. Bottom row: exact source samples in labelled zooms.\nOrange shading marks the fixed-duration worst-RMS window; red lines mark the global peak residual. Gray dotted lines are public parameter requests.\nThe peak error time is not a measured latency. These synthetic examples do not establish real-music audibility or a similarity percentage.',fontsize=9,color='#444444',linespacing=1.5)
  for ext in ('png','svg'):
   p=figdir/(slug+'.'+ext);fig.savefig(p,dpi=150);artifacts.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
  pdf.savefig(fig);plt.close(fig)
  allresults.append(dict(slug=slug,key=key,context=context,rate=rate,frames=N,channels=2,
   H0_file=row['golden'],H0_sha256=sha(row['golden']),reference_file=row['reference'],reference_sha256=sha(row['reference']),input_file=row['input'],input_sha256=sha(row['input']),
   accepted209_raw_payload_matches_prior_exact_proof=True,initial=row['initial'],events=row['events'],
   complete_stereo_peak_error_FS=peak,complete_stereo_RMS_error_FS=rms,peak_error_dBFS=db(peak),RMS_error_dBFS=db(rms),error_to_reference_RMS_dB=db(rms/ref_rms),
   exact_words=equal,total_words=int(a.size),global_peak_frame=peak_frame,global_peak_channel=peak_ch,
   global_peak_reference_sample=float(b[peak_frame,peak_ch]),global_peak_fatstack_sample=float(a[peak_frame,peak_ch]),global_peak_signed_error=float(delta[peak_frame,peak_ch]),
   worst_50ms_begin_frame=start,worst_50ms_end_frame_exclusive=stop,worst_50ms_stereo_RMS_error_FS=win_rms,window_selected_by_first_argmax_Float64_cumulative_stereo_squared_error=True,
   peak_zoom_begin_frame=zstart,peak_zoom_end_frame_exclusive=zstop,
   overview_bins=len(times),bin_frames_total=int(np.diff(edges).sum()),all_source_extrema_preserved=True,overview_export=str(export),overview_export_sha256=sha(export),
   full_output_axis_limits=[-audio_limit,audio_limit],full_residual_axis_limits=[-error_limit,error_limit],residual_axis_visual_magnification=magnification,
   source_metadata_full_metrics_match=True,no_alignment_or_signal_rescaling=True,no_candidate_model_output_used=True))
assert sha(SELECT)=='4472d86815258594c28f86090c427bbecd4fcddfbac9575fb82616061486883f'
receipt=dict(status='POSTHOC_FULL_UNALIGNED_ACCEPTED_CORE_WAVEFORM_CHARTS',selection_file=str(SELECT),selection_sha256=sha(SELECT),helper_sha256=sha(__file__),
 scipy_reader_float32_stereo_verified=True,numpy=np.__version__,matplotlib=matplotlib.__version__,cases=allresults,artifacts=artifacts,
 PDF_file=str(HERE/'FATSTACK-waveform-comparisons.pdf'),PDF_sha256=sha(HERE/'FATSTACK-waveform-comparisons.pdf'),
 all_full_record_frames_retained_in_metrics_and_envelopes=True,no_latency_compensation_alignment_fit_normalization_correction_or_new_audio_render=True,
 accepted_core_only_not_new_candidate=True,no_audibility_claim=True)
with (HERE/'CHARTS-COMPLETE.json').open('x') as f:json.dump(receipt,f,indent=2);f.write('\n')
print(json.dumps(dict(cases=len(allresults),receipt_sha256=sha(HERE/'CHARTS-COMPLETE.json'),peaks=[r['complete_stereo_peak_error_FS'] for r in allresults])))
