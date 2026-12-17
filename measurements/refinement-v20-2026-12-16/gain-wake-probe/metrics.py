"""Raw public-sample metrics. Only import after an explicit numerical-stage GO."""
from pathlib import Path
import math
import numpy as np
from scipy.io import wavfile
import common as c


def load(path, frames):
    rate, values = wavfile.read(Path(path))
    assert rate == c.RATE and values.dtype == np.float32
    assert values.shape == (frames, c.CHANNELS) and np.isfinite(values).all(), str(path)
    return np.ascontiguousarray(values)


def rms(values):
    values = np.asarray(values, dtype=np.float64)
    return float(np.sqrt(np.mean(values * values)))


def db(value):
    assert math.isfinite(value) and value >= 0
    return {"value": 20.0 * math.log10(value) if value else None,
            "undefined_reason": None if value else "zero_linear_value"}


def metric(h0, reference, input_values=None):
    assert h0.shape == reference.shape and h0.size
    assert h0.dtype == reference.dtype == np.float32
    assert np.isfinite(h0).all() and np.isfinite(reference).all()
    a = h0.astype(np.float64)
    b = reference.astype(np.float64)
    error = a - b
    au, bu = h0.view(np.uint32), reference.view(np.uint32)
    mismatch = au != bu
    signed_zero = mismatch & (h0 == 0) & (reference == 0)
    er, rr = rms(error), rms(reference)
    result = {"sample_word_count": int(h0.size),
              "max_absolute_error_fs": float(np.max(np.abs(error))),
              "error_rms_fs": er, "mean_signed_error_fs": float(np.mean(error)),
              "numeric_nonzero_error_count": int(np.count_nonzero(error)),
              "different_float32_word_count": int(np.count_nonzero(mismatch)),
              "signed_zero_only_difference_count": int(np.count_nonzero(signed_zero)),
              "word_exact": not bool(np.any(mismatch)),
              "reference_rms_fs": rr, "h0_rms_fs": rms(h0),
              "reference_peak_abs_fs": float(np.max(np.abs(b))),
              "h0_peak_abs_fs": float(np.max(np.abs(a))),
              "error_to_reference_rms_db_when_defined":
                  db(er / rr) if rr else {"value": None, "undefined_reason": "zero_reference_rms"}}
    for name in ("reference", "h0"):
        result[f"{name}_rms_dbfs"] = db(result[f"{name}_rms_fs"])
        result[f"{name}_peak_dbfs"] = db(result[f"{name}_peak_abs_fs"])
    if input_values is not None:
        assert input_values.shape == h0.shape and input_values.dtype == np.float32
        assert np.isfinite(input_values).all()
        result.update(input_rms_fs=rms(input_values),
                      input_peak_abs_fs=float(np.max(np.abs(input_values.astype(np.float64)))))
        result["input_rms_dbfs"] = db(result["input_rms_fs"])
        result["input_peak_dbfs"] = db(result["input_peak_abs_fs"])
    return result


def public_context(arm, frame):
    current = arm["native_initial_values"]
    most_recent = None
    for index, event in enumerate(arm["events"]):
        if event["frame"] > frame:
            break
        most_recent = {"index_one_based": index + 1, "frame": event["frame"],
                       "offset_frames": frame - event["frame"]}
        current = event["native_values"]
    return {"most_recent_declared_event": most_recent,
            "public_normalized_vector_Output_Fatness_Color_Gain": current,
            "public_normalized_float32_words": [c.word(x) for x in current]}


def witnesses(h0, reference, input_values, begin, arm, channel_ids):
    # C-order is frame then channel; ties retain earliest frame, then channel.
    assert h0.ndim == reference.ndim == 2 and h0.shape == reference.shape
    assert h0.shape[1] == len(channel_ids)
    error = h0.astype(np.float64) - reference.astype(np.float64)
    def at(flat_index):
        frame, channel = map(int, np.unravel_index(flat_index, error.shape))
        absolute = begin + frame
        return {"absolute_frame": absolute, "channel": channel_ids[channel],
                "input_value_fs": float(input_values[frame, channel]),
                "h0_value_fs": float(h0[frame, channel]),
                "reference_value_fs": float(reference[frame, channel]),
                "signed_error_fs": float(error[frame, channel]),
                "absolute_error_fs": abs(float(error[frame, channel])),
                **public_context(arm, absolute)}
    def first(mask):
        indices = np.flatnonzero(mask)
        return at(int(indices[0])) if indices.size else None
    return {"first_maximum_absolute_error": at(int(np.argmax(np.abs(error)))),
            "first_numeric_mismatch": first(error != 0),
            "first_word_mismatch": first(h0.view(np.uint32) != reference.view(np.uint32))}


def partition(h0, reference, input_values, begin, end, arm):
    a, b, x = h0[begin:end], reference[begin:end], input_values[begin:end]
    assert a.shape[0] == end - begin and begin < end
    result = {"begin_inclusive": begin, "end_exclusive": end,
              "pooled_stereo": metric(a, b, x),
              "pooled_stereo_witnesses": witnesses(a, b, x, begin, arm, [0, 1]),
              "per_channel": []}
    for channel in range(2):
        result["per_channel"].append({"channel": channel,
            "metrics": metric(a[:, channel], b[:, channel], x[:, channel]),
            "witnesses": witnesses(a[:, channel:channel+1], b[:, channel:channel+1],
                                   x[:, channel:channel+1], begin, arm, [channel])})
    return result


def primary(h0, reference, input_values, arm, prefix):
    total = c.frames(prefix)
    windows = [("prefix", 0, prefix), ("first20ms", prefix, prefix + 882),
               ("first100ms", prefix, prefix + 4410), ("post100ms", prefix + 4410, total)]
    cuts = [0] + [e["frame"] for e in arm["events"]] + [total]
    return {"full": partition(h0, reference, input_values, 0, total, arm),
            "fixed_windows": {name: partition(h0, reference, input_values, begin, end, arm)
                              if begin < end else {"undefined_reason": "empty_prefix", "begin": begin, "end": end}
                              for name, begin, end in windows},
            "fixed_event_intervals": [partition(h0, reference, input_values, begin, end, arm)
                                      for begin, end in zip(cuts, cuts[1:])]}


def pair(h0, reference):
    return {"pooled_stereo": metric(h0, reference),
            "per_channel": [metric(h0[:, channel], reference[:, channel]) for channel in range(2)]}


def reference_cache_pass(raw):
    return raw["pooled_stereo"]["max_absolute_error_fs"] <= 1e-9
