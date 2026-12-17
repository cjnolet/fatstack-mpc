"""One fresh-process owned static trace/off control; no carrier interpretation."""
import argparse
import os
import sys
import common as c

sys.dont_write_bytecode = True


def main(mode, name):
    before = c.go("render")
    case = next(row for row in c.plan()["cases"] if row["name"] == name)
    lock = c.model_lock(case["history"])
    root = c.OUT / "renders" / mode / name; root.mkdir(parents=True, exist_ok=False)
    audio = trace = None; status = None; error = None; result = None
    try:
        import ctypes
        import numpy as np
        from scipy.io import wavfile
        inp, cache = case["input"], case["cache_by_repeat"]["A"]
        assert c.sha(inp["path"]) == inp["sha256"] and c.sha(cache["path"]) == cache["sha256"]
        rate, x = wavfile.read(inp["path"]); cache_rate, expected = wavfile.read(cache["path"])
        assert rate == cache_rate == case["rate"] == 96000
        assert x.dtype == expected.dtype == np.float32 and x.shape == expected.shape == (case["frames"], 2)
        assert np.isfinite(x).all() and np.isfinite(expected).all()
        x = np.ascontiguousarray(x); input_hash = c.hashlib.sha256(x.tobytes()).hexdigest()
        preprobe_positive_zero = bool(np.all(x[:case["onset"], 0].view(np.uint32) == 0))
        initial = np.ascontiguousarray(case["initial"], np.float32)
        frames = np.ascontiguousarray(case["event_frames"], np.int32)
        values = np.ascontiguousarray(case["event_values"], np.float32).reshape(-1, 4)
        audio = np.lib.format.open_memmap(root / "audio.npy", mode="w+", dtype=np.float32, shape=x.shape)
        audio[:] = np.nan; audio.flush()
        trace = np.lib.format.open_memmap(root / "trace-with-guards.npy", mode="w+", dtype=np.float64,
                                        shape=(case["rows"]+2, c.COLUMNS))
        trace.view(np.uint64)[:] = np.uint64(c.SENTINEL); trace.flush(); interior = trace[1:-1]
        assert interior.flags.c_contiguous
        assert not np.shares_memory(x, audio) and not np.shares_memory(x, trace) and not np.shares_memory(audio, trace)
        library = ctypes.CDLL(lock["library_file"])
        fegetround = ctypes.CDLL(None).fegetround
        fegetround.argtypes = []; fegetround.restype = ctypes.c_int
        rounding_before = int(fegetround())
        floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
        integers = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
        args = [ctypes.c_int, floats, floats, floats, ctypes.c_int, integers, floats, ctypes.c_int, ctypes.c_double]
        function = library.render_schedule_trace if mode == "on" else library.render_schedule
        if mode == "on":
            args += [np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS"), ctypes.c_int, ctypes.c_int]
        function.argtypes = args; function.restype = ctypes.c_int
        call = [len(x), x, audio, initial, len(frames), frames, values, case["block"], float(rate)]
        if mode == "on":
            call += [interior, case["rows"], c.COLUMNS]
        try:
            status = function(*call)
        except BaseException as exception:
            error = repr(exception)
        finally:
            audio.flush(); trace.flush()
        rounding_after = int(fegetround())
        # Exact file-backed returned buffers precede all native/finite/fidelity guards.
        finite_audio = bool(np.isfinite(audio).all())
        finite_trace = bool(np.isfinite(interior).all())
        guards = bool(np.all(trace[[0, -1]].view(np.uint64) == np.uint64(c.SENTINEL)))
        off_untouched = bool(np.all(trace.view(np.uint64) == np.uint64(c.SENTINEL)))
        native_good = bool(error is None and status == 0 and finite_audio)
        parity = bool(native_good and np.array_equal(audio.view(np.uint32), expected.view(np.uint32)))
        input_unchanged = bool(c.hashlib.sha256(x.tobytes()).hexdigest() == input_hash)
        index = {column["name"]: column["index"] for column in c.columns()}
        timing = flags = phases = raw = final = True
        if mode == "on" and finite_trace:
            expected_times = np.asarray(c.expected_timing(case), dtype=np.float64)
            timing = bool(np.array_equal(interior[:, :6].view(np.uint64), expected_times.view(np.uint64)))
            activity = interior[:, [r["index"] for r in c.columns() if r["group"] == "activity"]]
            flags = bool(np.all((activity == 0) | (activity == 1)))
            phase = interior[:, [r["index"] for r in c.columns() if r["group"] == "phase"]]
            phases = bool(np.all((phase >= 0) & (phase <= 32) & (phase == np.floor(phase))))
            sl = slice(case["trace_begin"], case["trace_end"])
            raw = bool(np.array_equal(interior[:, index["raw_l"]:index["raw_r"]+1].view(np.uint64), x[sl].astype(np.float64).view(np.uint64)))
            final = bool(np.array_equal(interior[:, index["final_output_l"]:index["final_output_r"]+1].view(np.uint64), audio[sl].astype(np.float64).view(np.uint64)))
        trace_good = bool(guards and (finite_trace and timing and flags and phases and raw and final if mode == "on" else off_untouched))
        if finite_audio:
            wavfile.write(root / "audio.wav", rate, np.asarray(audio))
            wr, y = wavfile.read(root / "audio.wav")
            assert wr == rate and np.array_equal(y.view(np.uint32), audio.view(np.uint32))
        result = {"mode": mode, "case": name, "key": case["key"], "history": case["history"], "pid": os.getpid(),
                  "source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json"),
                  "compile_receipt_sha256": c.sha(c.compile_receipt(case["history"])),
                  "native_status": status, "native_exception": error,
                  "audio_dtype": audio.dtype.str, "audio_shape": list(audio.shape),
                  "audio_raw_sha256": c.hashlib.sha256(audio.tobytes()).hexdigest(),
                  "audio_nonfinite_words": int(np.count_nonzero(~np.isfinite(audio))),
                  "trace_dtype": trace.dtype.str, "trace_guarded_shape": list(trace.shape),
                  "trace_raw_sha256": c.hashlib.sha256(trace.tobytes()).hexdigest(),
                  "trace_interior_nonfinite_values": int(np.count_nonzero(~np.isfinite(interior))),
                  "cache_file": cache["path"], "cache_sha256": cache["sha256"],
                  "cache_full_words": int(expected.size), "fullrecord_words_exact_accepted_cache": parity,
                  "input_words_unchanged": input_unchanged,
                  "left_input_preprobe_all_positive_zero_words": preprobe_positive_zero,
                  "rounding_mode_before": rounding_before, "rounding_mode_after": rounding_after,
                  "RNE_zero_proof_precondition": rounding_before == rounding_after == 0,
                  "trace_guard_rows_word_exact": guards,
                  "trace_ON_all_required_cells_finite": finite_trace if mode == "on" else None,
                  "trace_OFF_all_sentinels_unchanged": off_untouched if mode == "off" else None,
                  "timestamp_schedule_exact": timing, "activity_fields_binary": flags,
                  "HP_phase_integer_bounds": phases, "raw_tap_copies_input_exact": raw,
                  "final_tap_copies_written_output_exact": final, "trace_control_checks_pass": trace_good,
                  "all_pass": bool(native_good and parity and input_unchanged and trace_good),
                  "buffers_retained_before_guard": True, "no_carrier_interpretation": True,
                  "audio_memories_not_traced": True, "no_reference_DSO_or_host_access": True}
    except BaseException as exception:
        error = repr(exception)
        raise
    finally:
        if audio is not None: audio.flush()
        if trace is not None: trace.flush()
        try:
            c.finish_runtime("worker", before, root / "RUNTIME.json", error)
        finally:
            if result is None:
                result = {"mode": mode, "case": name, "key": case["key"], "native_status": status,
                          "native_exception": error, "all_pass": False, "partial_file_backed_buffers_retained": True}
            runtime_ok = c.read(root / "RUNTIME.json")["all_pass"] is True
            result["post_source_runtime_controls_pass"] = runtime_ok
            result["all_pass"] = bool(result["all_pass"] and runtime_ok)
            result["files"] = {str(p): c.sha(p) for p in sorted(root.iterdir()) if p.is_file()}
            c.dump(root / "WORKER-RECEIPT.json", result)
    assert result["native_exception"] is None and result["native_status"] == 0 and result["audio_nonfinite_words"] == 0
    print(name, mode, "fidelity-control receipt saved", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--mode", choices=c.MODES, required=True)
    parser.add_argument("--case", required=True); args = parser.parse_args(); main(args.mode, args.case)
