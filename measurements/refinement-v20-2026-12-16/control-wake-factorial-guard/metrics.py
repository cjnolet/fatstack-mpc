"""Unchanged accepted complete raw metric."""
import math
import numpy as np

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
