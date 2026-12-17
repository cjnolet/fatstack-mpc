"""Existing-data descriptive diagnostic; no fit, model, or new audio capture."""
from pathlib import Path
import csv, hashlib, json, math, sys
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def dump(p,d):
    with Path(p).open('x') as f:f.write(json.dumps(d,indent=2,allow_nan=False)+'\n')
def verify(files):
    for name,digest in files.items():assert sha(name)==digest,name

def main():
    if sys.flags.optimize:raise RuntimeError('Assertions required')
    lock=read(OUT/'SOURCE-LOCK.json');verify(lock['files'])
    manifest=read(OUT/'INPUT-PINS.json');verify(manifest['metadata']);verify(manifest['audio'])
    assert not (OUT/'analysis').exists() and not (OUT/'FAILURE.json').exists()
    import numpy as np
    import scipy
    from scipy.io import wavfile
    folder=OUT/'analysis';folder.mkdir();results=[];arrays={};error=None
    def load(p):
        rate,a=wavfile.read(p)
        assert rate==96000 and a.dtype==np.float32 and a.shape==(480037,2) and np.isfinite(a).all(),str(p)
        return np.ascontiguousarray(a)
    def words(a,start,end):
        return [dict(frame=n,word=f'{int(a[n].view(np.uint32)):08x}',value=float(a[n]),binary64_exact=float(a[n]).hex()) for n in range(start,end)]
    def stats(a):
        a=np.asarray(a);d=a.astype(np.float64);u=a.view(np.uint32) if a.dtype==np.float32 else None
        nonzero=np.flatnonzero(d!=0)
        return dict(samples=int(a.size),minimum=float(np.min(d)),maximum=float(np.max(d)),mean=float(np.mean(d)),RMS=float(np.sqrt(np.mean(d*d))),peak=float(np.max(np.abs(d))),
            numeric_nonzero=int(np.count_nonzero(d)),first_nonzero=int(nonzero[0]) if len(nonzero) else None,last_nonzero=int(nonzero[-1]) if len(nonzero) else None,
            positive=int(np.count_nonzero(d>0)),negative=int(np.count_nonzero(d<0)),
            positive_zero=None if u is None else int(np.count_nonzero(u==0)),negative_zero=None if u is None else int(np.count_nonzero(u==0x80000000)),
            Float32_subnormal=None if u is None else int(np.count_nonzero(((u&0x7f800000)==0)&((u&0x007fffff)!=0))))
    def write_rows(path,rows):
        with path.open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    fixed={'complete':(0,480037),'conditioning':(0,192000),'matched_stimulus_interval':(192000,384000),'tail':(384000,480037)}
    fixed.update({f'second_{k}':(k*96000,(k+1)*96000) for k in range(5)});fixed['last37']=(480000,480037)
    try:
        input_audio=load(manifest['zero_input'])
        assert np.all(input_audio[:,0].view(np.uint32)==0)
        for row in manifest['records']:
            a=load(row['path']);left=a[:,0];key=row['role']+'-'+row['repeat']+'-'+row['color']
            arrays[key]=a
            first16=words(left,0,16);last16=words(left,480021,480037)
            if row['role']=='reference' and row['repeat']=='repeat-a':
                print(json.dumps(dict(key=key,first16=first16,last16=last16)),flush=True)
            phase_rows=[];boundary_rows=[];chunks=[];diff=np.diff(left.astype(np.float64));frames=np.arange(1,len(left))
            for label,(lo,hi) in fixed.items():
                for period in (64,128,192,384):
                    for phase in range(period):
                        first=lo+((phase-lo)%period);selected=left[first:hi:period]
                        if not len(selected):continue
                        phase_rows.append(dict(window=label,period=period,phase=phase,**stats(selected)))
                if hi-lo>1:
                    selected=(frames>=max(1,lo))&(frames<hi)
                    for period in (64,128,96,192):
                        for boundary in (True,False):
                            chosen=diff[selected&((frames%period==0) if boundary else (frames%period!=0))]
                            if len(chosen):boundary_rows.append(dict(window=label,period=period,at_boundary=boundary,**stats(chosen)))
            for begin in range(0,len(left),64):
                end=min(begin+64,len(left));v=left[begin:end]
                chunks.append(dict(begin=begin,end=end,phase128=begin%128,phase192=begin%192,
                    first_word=f'{int(v[0].view(np.uint32)):08x}',last_word=f'{int(v[-1].view(np.uint32)):08x}',**stats(v)))
            write_rows(folder/(key+'-phase.csv'),phase_rows);write_rows(folder/(key+'-boundary-differences.csv'),boundary_rows);write_rows(folder/(key+'-chunks64.csv'),chunks)
            results.append(dict(**row,first16_LEFT=first16,last16_LEFT=last16,windows={name:dict(LEFT=stats(left[lo:hi]),RIGHT=stats(a[lo:hi,1])) for name,(lo,hi) in fixed.items()},
                phase_table=str(folder/(key+'-phase.csv')),boundary_difference_table=str(folder/(key+'-boundary-differences.csv')),chunks64_table=str(folder/(key+'-chunks64.csv'))))
        comparisons=[]
        for role in ('native','actual','reference'):
            for color in ('c000','c025','c100'):
                a=arrays[role+'-repeat-a-'+color];b=arrays[role+'-repeat-b-'+color]
                comparisons.append(dict(role=role,color=color,AB_word_exact=a.tobytes()==b.tobytes(),LEFT_difference=stats(a[:,0].astype(np.float64)-b[:,0].astype(np.float64))))
            for color in ('c025','c100'):
                a=arrays[role+'-repeat-a-'+color][:,0];b=arrays[role+'-repeat-a-c000'][:,0]
                comparisons.append(dict(role=role,color=color,comparison='Color minus C0, same zeroLEFT input',LEFT_difference=stats(a.astype(np.float64)-b.astype(np.float64)),no_gain_normalization_or_fit=True))
        dump(folder/'RESULTS.json',dict(rows=results,comparisons=comparisons,source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),input_pins_sha256=sha(OUT/'INPUT-PINS.json'),
            windows=fixed,runtime=dict(executable=str(Path(sys.executable).resolve()),python=sys.version,numpy=np.__version__,scipy=scipy.__version__),
            all_samples_retained_in_original_pinned_WAVs=True,no_fit_FFT_new_model_parameter_selection_or_score_correction=True,
            known_input_RIGHT_halfperiod96_period192_aliases_public64_128_phase=True,zeroLEFT_is_not_zeroSTEREO=True,
            phase_averages_are_descriptive_not_stationarity_or_private_clock_evidence=True))
    except BaseException as exc:
        error=repr(exc);dump(OUT/'FAILURE.json',dict(error=error,completed_rows=results));raise
    finally:
        verify(lock['files']);verify(manifest['metadata']);verify(manifest['audio'])
    dump(OUT/'COMPLETE.json',dict(all_source_and_input_checks_pass=True,source_lock_sha256=sha(OUT/'SOURCE-LOCK.json'),input_pins_sha256=sha(OUT/'INPUT-PINS.json'),
        results_sha256=sha(folder/'RESULTS.json'),files={str(p):sha(p) for p in sorted(folder.iterdir()) if p.is_file()},call_error=error,no_private_forcing_or_sound_identity_claim=True))

if __name__=='__main__':main()
