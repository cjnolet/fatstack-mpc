"""One fresh batch process; every native bridge call constructs a fresh DSP."""
import argparse
import os
import sys
import common as c

sys.dont_write_bytecode = True


def main(role, group):
    stage = "native-" + role
    before = c.go(stage)
    selected = [r for r in c.rows() if r["group"] == group]
    assert selected
    root = c.OUT / "workers" / role / group
    root.mkdir(parents=True, exist_ok=False)
    results, files, buffers = [], {}, []
    error = None
    try:
        import ctypes
        import numpy as np
        from scipy.io import wavfile
        inputs = {}
        for row in selected:
            binding = row["input"]
            assert c.sha(binding["path"]) == binding["sha256"]
            if binding["path"] not in inputs:
                rate, x = wavfile.read(binding["path"])
                assert rate == row["rate"] and x.dtype == np.float32
                assert x.shape == (row["frames"], 2) and np.isfinite(x).all()
                inputs[binding["path"]] = np.ascontiguousarray(x)
            x = inputs[binding["path"]]
            path = c.output_path(role, row)
            path.parent.mkdir(parents=True, exist_ok=True)
            assert not path.exists()
            out = np.lib.format.open_memmap(path, mode="w+", dtype=np.float32, shape=x.shape)
            out[:] = np.nan
            out.flush()
            assert not np.shares_memory(x, out)
            buffers.append((row, x, out, path))
        # All file-backed return buffers exist before loading the native library.
        binding = c.refs()["accepted_library" if role == "h0" else "candidate_library"]
        assert c.sha(binding["path"]) == binding["sha256"]
        library = ctypes.CDLL(binding["path"])
        function = library.render_schedule
        floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
        integers = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
        function.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, integers, floats, ctypes.c_int, ctypes.c_double]
        function.restype = ctypes.c_int
        for row, x, out, path in buffers:
            initial = np.ascontiguousarray(row["initial"], np.float32)
            frames = np.ascontiguousarray([e["frame"] for e in row["events"]], np.int32)
            values = np.ascontiguousarray([e["values"] for e in row["events"]], np.float32).reshape(-1, 4)
            input_sha = c.hashlib.sha256(x.tobytes()).hexdigest()
            parameter_words = (initial.tobytes(), frames.tobytes(), values.tobytes())
            status, call_error = None, None
            try:
                status = function(len(x), x, out, initial, len(frames), frames, values, row["block"], float(row["rate"]))
            except BaseException as caught:
                call_error = repr(caught)
            finally:
                out.flush()
            # Exact return buffer is persistent before every status/finite guard.
            finite = bool(np.isfinite(out).all())
            unchanged = input_sha == c.hashlib.sha256(x.tobytes()).hexdigest()
            parameter_unchanged = parameter_words == (initial.tobytes(), frames.tobytes(), values.tobytes())
            cache_exact = None
            if role == "h0" and finite:
                cache = row["golden"]
                assert c.sha(cache["path"]) == cache["sha256"]
                rate, expected = wavfile.read(cache["path"])
                assert rate == row["rate"] and expected.shape == out.shape and expected.dtype == np.float32 and np.isfinite(expected).all()
                cache_exact = bool(np.array_equal(out.view(np.uint32), expected.view(np.uint32)))
            passed = call_error is None and status == 0 and finite and unchanged and parameter_unchanged and (role != "h0" or cache_exact)
            result = {"key": row["key"], "role": role, "pid": os.getpid(), "native_status": status,
                "native_exception": call_error, "all_finite": finite, "input_words_unchanged": unchanged,
                "parameter_and_event_words_unchanged": parameter_unchanged,
                "full_words_exact_original_accepted_cache": cache_exact, "words": int(out.size),
                "nonfinite_words": int(np.count_nonzero(~np.isfinite(out))), "dtype": out.dtype.str,
                "shape": list(out.shape), "output_file": str(path), "output_sha256": c.sha(path),
                "raw_audio_sha256": c.hashlib.sha256(out.tobytes()).hexdigest(),
                "fresh_DSP_instance_inside_unchanged_native_bridge": True,
                "complete_file_backed_buffer_retained_before_guards": True, "all_pass": bool(passed)}
            results.append(result)
            files[str(path)] = c.sha(path)
            c.dump(root / (str(len(results)).zfill(2) + "-RETURN.json"), result)
            assert passed, (row["key"], status, call_error, finite, unchanged, parameter_unchanged, cache_exact)
    except BaseException as caught:
        error = repr(caught)
        raise
    finally:
        for _, _, out, _ in buffers:
            out.flush()
        try:
            try:
                for row in selected:
                    assert c.sha(row["input"]["path"]) == row["input"]["sha256"]
                    if role == "h0":
                        assert c.sha(row["golden"]["path"]) == row["golden"]["sha256"]
            except BaseException as caught:
                error = error or repr(caught)
            c.finish_runtime(stage + "-worker", before, root / "RUNTIME.json", error)
        finally:
            for _, _, _, path in buffers:
                files[str(path)] = c.sha(path)
            files.update({str(p): c.sha(p) for p in root.iterdir() if p.is_file()})
            runtime_ok = (root / "RUNTIME.json").exists() and c.read(root / "RUNTIME.json")["all_pass"] is True
            c.dump(root / "WORKER-RECEIPT.json", {"stage": stage, "role": role, "group": group,
                "source_freeze_sha256": c.sha(c.OUT / "SOURCE-FROZEN.json"), "rows": results, "files": files,
                "call_error": error, "all_pass": bool(error is None and runtime_ok and len(results) == len(selected) and all(r["all_pass"] for r in results)),
                "partial_buffers_and_failed_calls_retained_no_retry": True})
    assert error is None, error
    print(role, group, len(results), "records complete", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", choices=("h0", "h2"), required=True)
    parser.add_argument("--group", required=True)
    args = parser.parse_args()
    main(args.role, args.group)
