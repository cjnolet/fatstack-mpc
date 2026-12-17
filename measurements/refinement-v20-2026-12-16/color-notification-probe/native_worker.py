"""One Root-authorized accepted-native control. No work at module import."""
from pathlib import Path
import argparse
import hashlib
import importlib.metadata
import json
import platform
import struct
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def main(plan_path, repeat, go_path):
    assert repeat in ("A", "B") and not sys.flags.optimize
    lock = read(OUT / "SOURCE-LOCK.json")
    for path, digest in lock["files"].items():
        assert sha(path) == digest, path
    assert plan_path.resolve().is_relative_to(OUT / "plans/native")
    assert str(plan_path.resolve()) in lock["files"]
    go = read(go_path)
    assert go["stage"] == "native" and go["authorized"] is True
    assert go["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    refs = read(OUT / "REFERENCES.json")
    runtime = read(refs["python_runtime"]["path"])
    assert sha(refs["python_runtime"]["path"]) == refs["python_runtime"]["sha256"]
    identity = {"executable": str(Path(sys.executable).resolve()), "version": sys.version,
        "machine": platform.machine(), "pointer_bits": struct.calcsize("P")*8,
        "numpy_version": importlib.metadata.version("numpy"), "scipy_version": importlib.metadata.version("scipy")}
    assert identity == runtime["identity"] and go["full_pinned_Python_runtime_verified"] is True
    host_pin = go["new_host_admission"]
    assert sha(host_pin["path"]) == host_pin["sha256"]
    host = read(host_pin["path"])
    for name in ("new_current_host_build", "fresh_build_directory", "old_host_not_used_for_execution",
                 "source_hashes_before_after_match", "complete_source_dependency_inventory_pinned",
                 "compiler_SDK_CMake_JUCE_identity_pinned", "compile_commands_and_link_commands_pinned",
                 "canonical_bytes_or_verified_copy", "source_copy_provenance_verified"):
        assert host[name] is True
    assert host["reviewed_delivery_sources"] == refs["reviewed_delivery_sources"]
    assert Path(host["binary"]["path"]).resolve() != Path(refs["historical_public_host_pointer_only"]).resolve()
    build = host["actual_HOST_BUILD_receipt"]
    assert sha(build["path"]) == build["sha256"] == host["files"][build["path"]]
    assert set(host["compiled_source_bindings"]) == set(refs["reviewed_delivery_sources"])
    for origin, digest in refs["reviewed_delivery_sources"].items():
        compiled = host["compiled_source_bindings"][origin]
        assert compiled["sha256"] == digest and sha(compiled["path"]) == digest
    if any(Path(value["path"]).resolve() != Path(origin).resolve() for origin, value in host["compiled_source_bindings"].items()):
        copied = host["actual_copy_provenance_manifest"]
        assert sha(copied["path"]) == copied["sha256"] == host["files"][copied["path"]]
    assert sha(host["binary"]["path"]) == host["binary"]["sha256"]
    for path, digest in host["files"].items():
        assert sha(path) == digest, path
    plan = read(plan_path)
    history, stem = plan["name"].split("--", 1)
    folder = OUT / "renders/native" / history / stem / repeat / plan["variant"]
    folder.mkdir(parents=True, exist_ok=False)
    result = {"case": plan["name"], "variant": plan["variant"], "repeat": repeat, "all_pass": False}
    audio = None
    try:
        import ctypes
        import numpy as np
        from scipy.io import wavfile
        inp, cache = plan["input"], plan["accepted_cache"]
        assert sha(inp["path"]) == inp["sha256"] and sha(cache["path"]) == cache["sha256"]
        rate, x = wavfile.read(inp["path"]); cr, expected = wavfile.read(cache["path"])
        assert rate == cr == plan["rate"] == 96000
        assert x.dtype == expected.dtype == np.float32 and x.shape == expected.shape == (plan["frames"], 2)
        assert np.isfinite(x).all() and np.isfinite(expected).all()
        x = np.ascontiguousarray(x); before = hashlib.sha256(x.tobytes()).hexdigest()
        initial = np.ascontiguousarray(plan["initial"], np.float32)
        frames = np.ascontiguousarray(plan["event_frames"], np.int32)
        values = np.ascontiguousarray(plan["event_values"], np.float32)
        audio = np.lib.format.open_memmap(folder / "returned-buffer.npy", mode="w+", dtype=np.float32, shape=x.shape)
        audio[:] = np.nan; audio.flush()
        native = refs["native_binding"]
        assert sha(native["path"]) == native["declared_sha256"]
        library = ctypes.CDLL(native["path"]); fn = library.render_schedule
        floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS")
        ints = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
        fn.argtypes = [ctypes.c_int, floats, floats, floats, ctypes.c_int, ints, floats, ctypes.c_int, ctypes.c_double]
        fn.restype = ctypes.c_int
        try:
            status = int(fn(len(x), x, audio, initial, len(frames), frames, values, plan["block"], float(rate)))
        finally:
            audio.flush()
        finite = bool(np.isfinite(audio).all())
        unchanged = hashlib.sha256(x.tobytes()).hexdigest() == before
        exact = bool(np.array_equal(audio.view(np.uint32), expected.view(np.uint32)))
        result.update(status=status, finite=finite, input_unchanged=unchanged, full_cache_words_exact=exact,
            raw_audio_sha256=hashlib.sha256(audio.tobytes()).hexdigest(), all_pass=bool(status == 0 and finite and unchanged and exact))
        if finite:
            destination = folder / Path(inp["path"]).name
            wavfile.write(destination, rate, np.asarray(audio))
            rr, written = wavfile.read(destination)
            assert rr == rate and np.array_equal(written.view(np.uint32), audio.view(np.uint32))
    except BaseException as error:
        result["error"] = repr(error); result["all_pass"] = False
        raise
    finally:
        if audio is not None:
            audio.flush()
        result.update(source_lock_sha256=sha(OUT / "SOURCE-LOCK.json"), Root_GO_sha256=sha(go_path),
            new_host_admission_sha256=host_pin["sha256"],
            native_full_vector_coalescing_is_not_VST3_queue_delivery_evidence=True)
        with (folder / "RECEIPT.json").open("x") as f:
            json.dump(result, f, indent=2, allow_nan=False); f.write("\n")
    assert result["all_pass"], "Native control failure retained; no retry or interpretation."


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--plan", type=Path, required=True)
    p.add_argument("--repeat", choices=("A", "B"), required=True); p.add_argument("--go", type=Path, required=True)
    a = p.parse_args(); main(a.plan, a.repeat, a.go)
