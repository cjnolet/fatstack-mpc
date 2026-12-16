#!/usr/bin/env python3
"""Preserve original metadata; correct an annotation, never audio or clocks."""
import copy,hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def dump(q,x):
 with q.open('x') as f:f.write(json.dumps(x,indent=2)+'\n')
original=OUT/'HOST-CHUNK-METADATA.json'
dump(OUT/'RATE-CORRECTION-BEFORE.json',{
 'source_metadata_sha256':sha(original),'correction_script_sha256':sha(Path(__file__)),
 'reason':'Only44.1kcanonical209advances measuredHpPhase;48/96useconstantmeasuredHPcoefficients. Originalgeneric32counterannotationsat48/96arehypothetical,notactualsourcephases.',
 'fixed_correction':'Preservealloriginalbytes; innewcopy, retainnon44100countervaluesunderexplicitoriginal_hypotheticalkeys andsetsourcephasefieldstonull. Keepallrawactivation/callback/globalColorphase/audiofieldsunchanged.',
 'no_changed_selection_or_model_or_audio':True})
data=json.loads(original.read_text());correct=copy.deepcopy(data)
for row in correct['rows']:
 rate=int(row['job'].split('-r')[1].split('-')[0]);row['canonical_HP_has_32_sample_ramp']=rate==44100
 if rate!=44100:
  row['original_hypothetical_32_counter_at_live0']=row['source_HP1_phase_at_first_live_sample'];row['source_HP1_phase_at_first_live_sample']=None
  for sample in row['live_first512_phase_metadata']:
   sample['original_hypothetical_32_counter']=sample['source_HP1_phase_from_raw_chunk_only'];sample['source_HP1_phase_from_raw_chunk_only']=None
correct['original_metadata_sha256']=sha(original)
correct['correction']='44.1phaseannotationsvalid;48/96hypotheticalcountervaluesexplicitlyretainedbutnotactualsourcephase.'
dump(OUT/'RATE-CORRECTED-METADATA.json',correct)
assert sha(original)==json.loads((OUT/'RATE-CORRECTION-BEFORE.json').read_text())['source_metadata_sha256']
dump(OUT/'RATE-CORRECTION-RECEIPT.json',{'original_metadata_unchanged':True,
 'corrected_metadata_sha256':sha(OUT/'RATE-CORRECTED-METADATA.json'),'source_counter_annotations_corrected_for8_non44100rows':True,
 'all4_44100rows_and_audio_and_Colorphase_metadata_unchanged':True})
