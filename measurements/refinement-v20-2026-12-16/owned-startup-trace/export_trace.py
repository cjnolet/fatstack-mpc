#!/usr/bin/env python3
"""Root-gated owned values export only after all16 ON/OFF fullrecord parity passes."""
import csv,sys
sys.dont_write_bytecode=True
import common as c

def main():
 f,a=c.go('export');receipt=c.read(c.OUT/'RECEIPT-render.json');assert receipt['all_pass']is True
 assert receipt['all8_trace_repeat_A_B_words_exact']is True and receipt['all16_ON_OFF_audio_words_exact']is True
 import numpy as np
 dest=c.OUT/'exports';dest.mkdir(exist_ok=False)
 columns=c.read(c.OUT/'TRACE-COLUMNS.json')['columns_fixed_order'];names=[r['name']for r in columns]
 index={name:i for i,name in enumerate(names)};overview=[];files={}
 for repeat in c.REPEATS:
  for case in c.plan()['cases']:
   name=case['name'];source=c.OUT/'renders/on'/repeat/name/'trace-with-guards.npy'
   trace=np.load(source,allow_pickle=False,mmap_mode='r');assert trace.shape==(c.ROWS+2,c.COLUMNS)and trace.dtype==np.float64
   rows=trace[1:-1];assert np.isfinite(rows).all()
   path=dest/(repeat+'-'+name+'.csv')
   # Every stored Double is exported exactly with hexadecimal Float64 notation.
   with path.open('x',newline='')as stream:
    writer=csv.writer(stream,lineterminator='\n');writer.writerow(names)
    for row in rows:writer.writerow([float(value).hex()for value in row])
   files[str(path)]=c.sha(path)
   for window,count in(('first20ms',882),('first100ms',4410)):
    for tap in('raw','after_hp1','after_hp2','after_color','after_gain','after_comp_makeup','after_limiter','final_output'):
     values=rows[:count,index[tap+'_l']:index[tap+'_r']+1]
     point=np.unravel_index(np.argmax(np.abs(values)),values.shape)
     overview.append(dict(repeat=repeat,arm=name,window=window,tap=tap,frames=count,
      peak_absolute_FS=float(np.max(np.abs(values))),RMS_FS=float(np.sqrt(np.mean(values*values))),
      first_peak_absolute_frame=c.BEGIN+int(point[0]),first_peak_channel=int(point[1]),
      signed_value_at_first_peak_FS=float(values[point]),owned_original_values_only=True))
 c.dump(dest/'OVERVIEW.json',dict(rows=overview,scientific_scope='Owned canonical209 stage levels, not reference private states or isolated error attribution.',
  fixed_windows={'first20ms':[c.BEGIN,c.BEGIN+882],'first100ms':[c.BEGIN,c.END]},
  no_reference_audio_binary_or_new_model_access=True,no_fit_correction_alignment=True))
 files[str(dest/'OVERVIEW.json')]=c.sha(dest/'OVERVIEW.json');c.source_check()
 c.dump(c.OUT/'RECEIPT-export.json',dict(source_freeze_sha256=c.sha(c.OUT/'SOURCE-FROZEN.json'),
  render_receipt_sha256=c.sha(c.OUT/'RECEIPT-render.json'),ROOT_GO_sha256=c.sha(c.OUT/'ROOT-GO-export.json'),
  files=files,csv_files=16,rows_per_csv=c.ROWS,columns=c.COLUMNS,every_stored_value_exported=True,
  fullrecord_parity_gate_passed_before_interpretation=True,no_private_reference_proof_or_DSP_change=True))
 print('Exported16 complete owned trace tables and fixed-window owned stage overview.',flush=True)
if __name__=='__main__':main()
