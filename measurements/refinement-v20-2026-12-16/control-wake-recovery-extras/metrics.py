"""Unchanged accepted raw metric and declared V15 onset diagnostic core."""
import math
import numpy as np
SIGNIFICANT_THRESHOLD=6.25e-9

def first(mask):
    indices=np.flatnonzero(mask)
    return int(indices[0]) if len(indices) else None

def metric(actual, reference):
    difference = actual.astype(np.float64) - reference.astype(np.float64)
    absolute = np.abs(difference)
    rms = float(np.sqrt(np.mean(difference * difference)))
    reference_rms = float(np.sqrt(np.mean(reference.astype(np.float64) ** 2)))
    au, ru = actual.view(np.uint32), reference.view(np.uint32)
    ar = np.where(au & 0x80000000, ~au, au ^ 0x80000000).astype(np.int64)
    rr = np.where(ru & 0x80000000, ~ru, ru ^ 0x80000000).astype(np.int64)
    peak = float(np.max(absolute))
    return dict(peak_FS=peak, rms_FS=rms, reference_rms_FS=reference_rms,
        relative_rms_db=20 * math.log10(rms / reference_rms) if rms and reference_rms else None,
        equal_words=int(np.count_nonzero(au == ru)), words=int(actual.size),
        bitwise_exact=actual.tobytes() == reference.tobytes(), peak_pass=peak <= 1e-6,
        count_above_1e_minus6=int(np.count_nonzero(absolute > 1e-6)),
        maximum_ordered_Float_distance=int(np.max(np.abs(ar - rr))),
        peak_at_frame_channel=list(map(int, np.unravel_index(np.argmax(absolute), absolute.shape))))

def pair_diagnostic(probe,control,row):
    onset=row['onset'];d=probe.astype(np.float64)-control.astype(np.float64)
    words=probe.view(np.uint32)!=control.view(np.uint32);v=np.abs(d)
    exact=first(np.any(words,axis=1));significant=first(np.any(v>=SIGNIFICANT_THRESHOLD,axis=1))
    peak_index=np.unravel_index(np.argmax(v),v.shape)
    before=v[:onset]
    result=dict(known_input_onset_frame=onset,first_exact_word_difference_frame=exact,
        first_exact_word_difference_offset=None if exact is None else exact-onset,
        first_significant_difference_frame=significant,
        significant_causal_onset_offset=None if significant is None else significant-onset,
        fixed_significant_threshold_FS=SIGNIFICANT_THRESHOLD,
        prefix_words_equal=not bool(np.any(words[:onset])),prefix_word_differences=int(np.count_nonzero(words[:onset])),
        prefix_max_difference_FS=float(np.max(before)) if before.size else 0.,
        prefix_difference_RMS_FS=float(np.sqrt(np.mean(d[:onset]**2))) if before.size else 0.,
        exact_preresponse_is_not_equated_with_audio_transport=True,
        peak_frame=int(peak_index[0]),peak_channel=int(peak_index[1]),peak_offset_samples=int(peak_index[0])-onset,
        peak_difference_FS=float(v[peak_index]),peak_location_is_not_transport_delay=True,
        unexpected_significant_lag_or_advance=significant is None or significant!=onset,
        per_channel=[dict(first_exact=first(words[:,ch]),first_significant=first(v[:,ch]>=SIGNIFICANT_THRESHOLD)) for ch in range(2)])
    return result
