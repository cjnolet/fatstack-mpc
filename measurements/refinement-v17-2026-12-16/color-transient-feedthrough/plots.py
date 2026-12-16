"""Scientific public-proxy charts only; called after Root-authorized complete analysis."""
from pathlib import Path
import prepare as p

def render(curves,folder):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    files=[]
    for role in sorted({r['role'] for r in curves}):
        selected=[r for r in curves if r['role']==role]
        eligible=all(r['all_causal_timecurve_interpretation_eligible'] for r in selected)
        fig,axes=plt.subplots(2,2,figsize=(13,8),constrained_layout=True)
        for row,scalar in enumerate(('quarter','eighth')):
          for column in range(2):
            ax=axes[row,column]
            for c in selected:
              if c['scalar']!=scalar:continue
              data=c['raw_rows_retained_even_when_ineligible']
              if column==0:data=[v for v in data if v['age']<=127]
              color={64:'#0072b2',127:'#d55e00',128:'#009e73'}[c['block']]
              style='-' if c['repeat']=='repeat-a' else '--'
              ax.plot([v['age'] for v in data],[v['proxy_value'] for v in data],
                  color=color,linestyle=style,marker='.',markersize=3,linewidth=1,
                  label=f'block{c["block"]}/{c["repeat"][-1]}')
            ax.axvline(0,color='#777777',linewidth=.7)
            if column==1:ax.set_xscale('symlog',linthresh=1.)
            ax.set_title(f'{scalar}: '+('ages−1…127' if column==0 else 'all declared ages'))
            ax.set_xlabel('Pulse age from Color request (samples, known input timing)')
            ax.set_ylabel('Raw public first-output proxy (exact power-of-two scale)')
            ax.grid(alpha=.25);ax.legend(fontsize=8)
        status='technical controls pass' if eligible else 'INELIGIBLE: descriptive raw values only'
        fig.suptitle(f'{role}: Color .25→1, 96 kHz — {status}\nPublic sample proxy; not a literal private b0 or fitted coefficient')
        for extension in ('png','svg'):
            path=Path(folder)/f'{role}-public-first-output.{extension}'
            assert not path.exists();fig.savefig(path,dpi=160)
            files.append(dict(path=str(path),sha256=p.sha(path),role=role,technical_controls_pass=eligible,
                all_declared_ages_and_all_hostblocks_represented=True,no_fit_or_output_alignment=True))
        plt.close(fig)
    return files
