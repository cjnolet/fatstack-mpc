"""Root-gated fixed Color acquisition and controls; no variant interpretation."""
from pathlib import Path
import argparse
import hashlib
import importlib.metadata
import io
import json
import platform
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
STUDY = OUT.parent / "color-notification-probe"
NP = WAV = None


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for part in iter(lambda: stream.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False)+"\n")


def verify(files):
    for path, digest in files.items():
        assert sha(path) == digest, path


def inventory(folder):
    return {str(p.resolve()): sha(p) for p in sorted(Path(folder).rglob("*")) if p.is_file()}


def word(value):
    return struct.pack("<f", value)


def source_check():
    verify(read(OUT / "SOURCE-LOCK.json")["files"])
    verify(read(STUDY / "SOURCE-LOCK.json")["files"])
    frozen = read(OUT / "CONTROL-FROZEN.json")
    assert frozen["control_source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert frozen["study_source_lock_sha256"] == sha(STUDY / "SOURCE-LOCK.json")
    assert frozen["draft_host_admission_sha256"] == sha(OUT / "DRAFT-HOST-ADMISSION.json")
    review = frozen["independent_source_review"]
    assert sha(review["path"]) == review["sha256"]
    result = read(review["path"])
    assert result["all_required_source_controls_pass"] is True
    assert result["control_source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    return frozen


def runtime_check():
    pin = read(STUDY / "REFERENCES.json")["python_runtime"]
    assert sha(pin["path"]) == pin["sha256"] and not sys.flags.optimize
    r = read(pin["path"]); verify(r["files"])
    identity = {"executable": str(Path(sys.executable).resolve()), "version": sys.version,
        "machine": platform.machine(), "pointer_bits": struct.calcsize("P")*8,
        "numpy_version": importlib.metadata.version("numpy"), "scipy_version": importlib.metadata.version("scipy")}
    assert identity == r["identity"]
    for folder, expected in r["package_file_sets"].items():
        observed = sorted(str(p.resolve()) for p in Path(folder).rglob("*") if p.is_file()
                          and "__pycache__" not in p.parts and p.suffix != ".pyc")
        assert observed == expected, folder
    return {"manifest_sha256": pin["sha256"], "files_verified": len(r["files"]), "identity": identity}


def host_check(frozen):
    pin = frozen["approved_host_admission"]
    assert sha(pin["path"]) == pin["sha256"]
    approved = read(pin["path"]); draft = read(OUT / "DRAFT-HOST-ADMISSION.json")
    assert approved["Root_approved"] is True
    assert approved["draft_admission_sha256"] == sha(OUT / "DRAFT-HOST-ADMISSION.json")
    expected = {**draft, "status": "ROOT_APPROVED_FOR_THIS_STUDY", "Root_approved": True,
                "draft_admission_sha256": sha(OUT / "DRAFT-HOST-ADMISSION.json")}
    assert approved == expected
    verify(draft["files"])
    manifests = draft["external_manifests_to_expand_before_after_stages"]
    for item in manifests.values():
        assert sha(item["path"]) == item["sha256"]
    prep = read(manifests["prebuild_dependencies"]["path"])
    verify(prep["JUCE_files_hashed_not_copied"]); verify(prep["toolchain_files_hashed_no_execution"])
    declared = read(manifests["declared_dependencies"]["path"]); verify(declared["dependencies"])
    for row in declared["units"]:
        assert sha(row["object"]) == row["object_sha256"]
        assert sha(row["dependency_file"]) == row["dependency_file_sha256"]
    return draft, pin


def authorize(stage):
    assert stage in ("native", "reference")
    frozen = source_check(); go = read(OUT / ("ROOT-GO-"+stage+".json"))
    assert go["stage"] == stage and go["authorized"] is True
    assert go["control_freeze_sha256"] == sha(OUT / "CONTROL-FROZEN.json")
    assert go["control_source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert go["study_source_lock_sha256"] == sha(STUDY / "SOURCE-LOCK.json")
    assert go["approved_host_admission"] == frozen["approved_host_admission"]
    if stage == "reference":
        assert go["native_receipt_sha256"] == sha(OUT / "RECEIPT-native.json")
        old = read(OUT / "RECEIPT-native.json"); verify(old["files"])
        assert old["all_pass"] is True and old["outputs"] == 24
        assert old["control_source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert old["study_source_lock_sha256"] == sha(STUDY / "SOURCE-LOCK.json")
        assert old["control_freeze_sha256"] == sha(OUT / "CONTROL-FROZEN.json")
        assert old["approved_host_admission"] == frozen["approved_host_admission"]
        assert go["native_runtime_sha256"] == sha(OUT / "RUNTIME-native.json")
        rt = read(OUT / "RUNTIME-native.json")
        assert rt["all_pass"] is True and rt["call_error"] is None
        assert rt["control_source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert rt["control_freeze_sha256"] == sha(OUT / "CONTROL-FROZEN.json")
        assert rt["study_source_lock_sha256"] == sha(STUDY / "SOURCE-LOCK.json")
    assert not (OUT / ("RECEIPT-"+stage+".json")).exists()
    return frozen, go


def header(stage):
    return {"stage": stage, "control_source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
        "study_source_lock_sha256": sha(STUDY / "SOURCE-LOCK.json"), "control_freeze_sha256": sha(OUT / "CONTROL-FROZEN.json")}


def load(path, case, digest=None):
    data = Path(path).read_bytes()
    if digest is not None:
        assert hashlib.sha256(data).hexdigest() == digest, path
    rate, values = WAV.read(io.BytesIO(data))
    assert rate == 96000 and values.dtype == NP.float32 and values.shape == (case["frames"], 2)
    assert NP.isfinite(values).all(), path
    return NP.ascontiguousarray(values)


def output(role, case, repeat, variant):
    return STUDY / "renders" / role / case["history"] / Path(case["probe"]).stem / repeat / variant / case["probe"]


def input_check():
    cases = read(STUDY / "CASES.json")["cases"]
    for case in cases:
        assert sha(case["input"]["path"]) == case["input"]["declared_sha256"]
    return cases


def reference_artifacts():
    pin = read(STUDY / "REFERENCES.json")["artifact_metadata"]
    assert sha(pin["path"]) == pin["sha256"]
    a = read(pin["path"]); bundle = a["bindings"]["reference_bundle"]
    expected = a["bundle_inventories"][bundle]
    assert inventory(bundle) == expected
    return a


def views():
    assert not (STUDY / "input-views").exists()
    for row in read(STUDY / "INPUT-VIEWS.json")["views"]:
        directory = Path(row["directory"]); directory.mkdir(parents=True, exist_ok=False)
        target = Path(row["symlink_target"])
        assert sha(target) == row["declared_target_sha256"]
        link = directory / row["only_entry"]; link.symlink_to(target)
        assert link.resolve() == target.resolve() and {p.name for p in directory.iterdir()} == {row["only_entry"]}


def manifest_control(case, repeat, variant, values, artifact):
    path = output("reference", case, repeat, variant).parent / "manifest.json"
    m = read(path)
    plan = read(STUDY / "plans/reference" / case["history"] / Path(case["probe"]).stem / (variant+".json"))["cases"][0]
    assert Path(m["plugin"]).resolve() == Path(artifact["bindings"]["reference_bundle"]).resolve()
    assert m["plugin_name"] == "SausageFattener" and m["plugin_version"] == "1.4.1.0" and m["host"] == "JUCE 8.0.12"
    assert m["sample_rate"] == 96000 and m["buffer_size"] == 128 and m["warmup_cycles"] == 0
    assert m["latency_compensation"] is False
    assert list(m["normalized_parameters"]) == list(plan["parameters"])
    for key, expected in plan["parameters"].items():
        assert word(m["normalized_parameters"][key]) == word(expected)
    assert len(m["automation_events"]) == len(plan["events"])
    for actual, expected in zip(m["automation_events"], plan["events"]):
        assert actual["frame"] == expected["frame"] and list(actual["parameters"]) == list(expected["parameters"])
        for key, value in expected["parameters"].items():
            assert word(actual["parameters"][key]) == word(value)
    assert [str(p["id"]) for p in m["actual_parameters"]] == artifact["public_parameter_ids"]["reference"]
    for key, expected in plan["parameters"].items():
        hits = [p for p in m["actual_parameters"] if str(p["id"]) == key]
        assert len(hits) == 1 and word(hits[0]["normalized"]) == word(expected)
    assert len(m["files"]) == 1; f = m["files"][0]
    assert f["file"] == case["probe"] and f["frames"] == case["frames"] and f["latency_samples"] == 0
    assert Path(f["input"]).resolve() == Path(case["input"]["path"]).resolve()
    assert word(f["peak"]) == word(float(NP.abs(values).max()))
    return {"manifest": str(path), "sha256": sha(path), "requested_event_words_not_dynamic_processor_readback": True}


def controls(stage, cases, artifact):
    rows = []; by = {}
    for case in cases:
        for variant in ("original", "color_noop"):
            cache_pin = case["accepted_native_cache"] if stage == "native" else case["accepted_reference_cache"]
            cache = load(cache_pin["path"], case, cache_pin["declared_sha256"])
            for repeat in ("A", "B"):
                path = output(stage, case, repeat, variant); values = load(path, case)
                by[case["name"], variant, repeat] = hashlib.sha256(values.tobytes()).hexdigest()
                value = {"case": case["name"], "variant": variant, "repeat": repeat, "path": str(path), "sha256": sha(path)}
                if stage == "native":
                    worker = read(path.parent / "RECEIPT.json")
                    assert worker["case"] == case["name"] and worker["variant"] == variant and worker["repeat"] == repeat
                    assert worker["source_lock_sha256"] == sha(STUDY / "SOURCE-LOCK.json")
                    assert worker["Root_GO_sha256"] == sha(OUT / "NATIVE-WORKER-AUTHORIZATION.json")
                    value["worker_all_pass"] = worker["all_pass"] is True
                    value["full_cache_words_exact"] = bool(NP.array_equal(values.view(NP.uint32), cache.view(NP.uint32)))
                    value["all_pass"] = value["worker_all_pass"] and value["full_cache_words_exact"]
                else:
                    value["metadata"] = manifest_control(case, repeat, variant, values, artifact)
                    if variant == "original":
                        error = float(NP.max(NP.abs(values.astype(NP.float64)-cache.astype(NP.float64))))
                        value.update(original_cache_peak_FS=error, original_cache_pass=error <= 1e-9)
                    value["all_pass"] = value.get("original_cache_pass", True)
                rows.append(value)
    pairs = []
    for case in cases:
        for variant in ("original", "color_noop"):
            pairs.append({"case": case["name"], "kind": "A_B", "variant": variant,
                "words_exact": by[case["name"], variant, "A"] == by[case["name"], variant, "B"]})
        if stage == "native":
            for repeat in ("A", "B"):
                pairs.append({"case": case["name"], "kind": "native_variant", "repeat": repeat,
                    "words_exact": by[case["name"], "original", repeat] == by[case["name"], "color_noop", repeat]})
    assert len(rows) == 24
    return {"rows": rows, "pair_controls": pairs, "all_pass": all(r["all_pass"] for r in rows) and all(p["words_exact"] for p in pairs)}


def tiny_guard(cases):
    """Original baselines only. No Color-variant comparison or event inference."""
    indexed = {(c["history"], c["probe"]): c for c in cases}
    originals = {}; old = {}; words = []; contrasts = []
    folder = OUT / "tiny-history-guard"; folder.mkdir(exist_ok=False)
    for case in cases:
        pin = case["accepted_reference_cache"]
        old[case["history"], case["probe"]] = load(pin["path"], case, pin["declared_sha256"])
        for repeat in ("A", "B"):
            values = load(output("reference", case, repeat, "original"), case)
            originals[repeat, case["history"], case["probe"]] = values
            a = int(values[case["onset"], 0:1].view(NP.uint32)[0])
            b = int(old[case["history"], case["probe"]][case["onset"], 0:1].view(NP.uint32)[0])
            words.append({"case": case["name"], "repeat": repeat, "onset_absolute_frame": case["onset"],
                "new_LEFT_first_pulse_word": f"0x{a:08x}", "old_LEFT_first_pulse_word": f"0x{b:08x}", "exact": a == b})
    for repeat in ("A", "B"):
        for probe in ("positive_full.wav", "negative_full.wav"):
            differences = {}; pulse_words = {}
            for role in ("old", "new"):
                history = {}
                for name in ("cold", "silent-first"):
                    case = indexed[name, probe]; start = case["onset"]-128
                    y = old[name, probe] if role == "old" else originals[repeat, name, probe]
                    z = old[name, "zero.wav"] if role == "old" else originals[repeat, name, "zero.wav"]
                    history[name] = y[start:, 0].astype(NP.float64)-z[start:, 0].astype(NP.float64)
                assert history["cold"].shape == history["silent-first"].shape == (16549,)
                differences[role] = history["silent-first"]-history["cold"]
                pulse_words[role] = {}
                for name in ("cold", "silent-first"):
                    case = indexed[name, probe]
                    source = old[name, probe] if role == "old" else originals[repeat, name, probe]
                    pulse_words[role][name] = int(source[case["onset"], 0:1].view(NP.uint32)[0])
            exact = bool(NP.array_equal(differences["old"].view(NP.uint64), differences["new"].view(NP.uint64)))
            files = {}
            for role, values in differences.items():
                path = folder / (repeat+"--"+Path(probe).stem+"--"+role+"-DeltaD-LEFT.npy")
                with path.open("xb") as stream:
                    NP.save(stream, values, allow_pickle=False)
                files[str(path)] = sha(path)
            contrasts.append({"repeat": repeat, "probe": probe, "relative_window": [-128, 16421],
                "all16549_LEFT_DeltaD_Double_words_exact_old": exact,
                "old_peak_FS": float(NP.max(NP.abs(differences["old"]))), "new_peak_FS": float(NP.max(NP.abs(differences["new"]))),
                "first_pulse_history_words": {role: {history: f"0x{value:08x}" for history, value in values.items()}
                    for role, values in pulse_words.items()},
                "signed_ordered_Float_word_history_distance": {role:
                    ((0xffffffff-values["silent-first"] if values["silent-first"] & 0x80000000 else values["silent-first"]+0x80000000)
                    -(0xffffffff-values["cold"] if values["cold"] & 0x80000000 else values["cold"]+0x80000000))
                    for role, values in pulse_words.items()},
                "files": files})
    passed = all(w["exact"] for w in words) and all(c["all16549_LEFT_DeltaD_Double_words_exact_old"] for c in contrasts)
    result = {"first_pulse_words": words, "DeltaD_contrasts": contrasts,
        "old_tiny_history_phenomenon_exactly_reproduced": passed,
        "cache_1e_minus9_control_alone_does_not_establish_tiny_16word_contrast": True,
        "context_note": "One-file fresh processes differ from old multi-probe order; failed guard prevents explaining old tiny history from this new context.",
        "construction_defined_history_window_only_no_fitted_alignment": True,
        "no_Color_variant_compared_or_interpreted": True}
    dump(folder / "TINY-HISTORY-GUARD.json", result)
    return result


def main(stage):
    frozen, go = authorize(stage); before = runtime_check(); host, admission = host_check(frozen)
    dump(OUT / ("RUNTIME-BEFORE-"+stage+".json"), {**header(stage), "runtime": before, "actual_full_verification_pass": True})
    dump(OUT / ("AUTHORIZATION-"+stage+".json"), go)
    attempts = OUT / ("attempts-"+stage); attempts.mkdir(exist_ok=False)
    error = None; completed = []; result = None
    try:
        global NP, WAV
        import numpy as NP
        from scipy.io import wavfile as WAV
        cases = input_check(); artifact = reference_artifacts() if stage == "reference" else None
        assert not (STUDY / "renders" / stage).exists()
        if stage == "reference":
            views()
        child_go = OUT / "NATIVE-WORKER-AUTHORIZATION.json"
        if stage == "native":
            # Derived only after the actual full runtime and host evidence checks above.
            dump(child_go, {"stage": "native", "authorized": True,
                "source_lock_sha256": sha(STUDY / "SOURCE-LOCK.json"), "full_pinned_Python_runtime_verified": True,
                "new_host_admission": admission, "parent_Root_GO_sha256": sha(OUT / "ROOT-GO-native.json"),
                "runtime_before_sha256": sha(OUT / "RUNTIME-BEFORE-native.json")})
        commands = []
        for item in read(STUDY / "COMMANDS.json")["commands"][stage]:
            argv = list(item["argv"])
            if stage == "native":
                argv[argv.index("--go")+1] = str(child_go)  # authorization path only; DSP arguments unchanged.
            else:
                assert argv[2] == "@NEW_HOST_BINARY_FROM_ADMISSION@"; argv[2] = host["binary"]["path"]
            commands.append({"key": item["key"], "argv": argv})
        dump(OUT / ("COMMANDS-RESOLVED-"+stage+".json"), {**header(stage), "commands": commands,
            "fixed_template_sha256": sha(STUDY / "COMMANDS.json"), "approved_host_admission": admission,
            "Root_GO_sha256": sha(OUT / ("ROOT-GO-"+stage+".json")), "frozen_before_first_process": True})
        for item in commands:
            source_check()
            assert sha(admission["path"]) == admission["sha256"]
            verify(host["files"])
            argv = item["argv"]
            log = attempts / (item["key"]+".log"); code = None; call_error = None
            try:
                with log.open("x") as stream:
                    call = subprocess.run(argv, stdout=stream, stderr=subprocess.STDOUT, timeout=1200)
                code = call.returncode
            except BaseException as exception:
                call_error = repr(exception)
            attempt = {"key": item["key"], "argv": argv, "returncode": code, "error": call_error,
                "fresh_process": True, "log_sha256": sha(log)}
            dump(log.with_suffix(".json"), attempt); completed.append(attempt)
            assert code == 0 and call_error is None, "Failed acquisition retained; no retry."
            print(stage, len(completed), "/24 complete", flush=True)
        expected_files = set()
        for case in cases:
            for repeat in ("A", "B"):
                for variant in ("original", "color_noop"):
                    wave = output(stage, case, repeat, variant)
                    expected_files.add(str(wave.resolve()))
                    names = ("returned-buffer.npy", "RECEIPT.json") if stage == "native" else ("manifest.json",)
                    expected_files.update(str((wave.parent / name).resolve()) for name in names)
        assert set(inventory(STUDY / "renders" / stage)) == expected_files
        result = controls(stage, cases, artifact)
        assert result["all_pass"], "Acquisition controls failed; interpretation held."
        guard = tiny_guard(cases) if stage == "reference" else None
        input_check()
        if stage == "reference":
            reference_artifacts()
        files = inventory(STUDY / "renders" / stage); files.update(inventory(attempts))
        for path in (OUT / ("COMMANDS-RESOLVED-"+stage+".json"), OUT / ("AUTHORIZATION-"+stage+".json"),
                     OUT / ("RUNTIME-BEFORE-"+stage+".json")):
            files[str(path)] = sha(path)
        if stage == "native":
            files[str(child_go)] = sha(child_go)
        if stage == "reference":
            files.update(inventory(OUT / "tiny-history-guard"))
        dump(OUT / ("RECEIPT-"+stage+".json"), {**header(stage), "outputs": 24, **result, "files": files,
            "attempts": completed, "approved_host_admission": admission,
            "tiny_history_interpretation_guard_pass": None if guard is None else guard["old_tiny_history_phenomenon_exactly_reproduced"],
            "no_variant_interpretation_performed": True, "variant_interpretation_authorized": False})
    except BaseException as exception:
        error = repr(exception)
        dump(OUT / ("FAILURE-"+stage+".json"), {**header(stage), "error": error, "attempts": completed,
            "completed_control_results": result, "partial_files": {**inventory(STUDY / "renders" / stage), **inventory(attempts),
                **inventory(OUT / "tiny-history-guard")}, "no_retry_no_interpretation": True})
        raise
    finally:
        after = None; post_error = None
        try:
            source_check(); host_check(frozen); after = runtime_check()
            assert before == after
        except BaseException as exception:
            post_error = repr(exception)
        dump(OUT / ("RUNTIME-"+stage+".json"), {**header(stage), "before": before, "after": after,
            "call_error": error, "post_error": post_error, "all_pass": post_error is None})
        assert post_error is None, "Post-attempt source/host/runtime controls failed."


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("stage", choices=("native", "reference"))
    main(p.parse_args().stage)
