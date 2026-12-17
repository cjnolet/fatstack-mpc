"""Root-gated six-record reference observation; adopted native buffers are never rerendered."""
from pathlib import Path
import struct
import subprocess
import common as c


def header():
    return {"stage": "reference", "source_lock_sha256": c.sha(c.OUT / "SOURCE-LOCK.json"),
            "source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json"),
            "adoption_sha256": c.sha(c.OUT / "ADOPTION.json")}


def manifest(case, repeat, artifact):
    word = lambda x: struct.pack("<f", x)
    m = c.read(c.output("reference", case, repeat).parent / "manifest.json")
    plan = c.read(c.OUT / "plans/reference" / (case["name"] + ".json"))["cases"][0]
    assert Path(m["plugin"]).resolve() == Path(artifact["bindings"]["reference_bundle"]).resolve()
    assert m["plugin_name"] == "SausageFattener" and m["plugin_version"] == "1.4.1.0" and m["host"] == "JUCE 8.0.12"
    assert m["sample_rate"] == 96000 and m["buffer_size"] == 128 and m["warmup_cycles"] == 0 and m["latency_compensation"] is False
    assert list(m["normalized_parameters"]) == list(plan["parameters"])
    assert all(word(m["normalized_parameters"][k]) == word(v) for k, v in plan["parameters"].items())
    assert len(m["automation_events"]) == len(plan["events"])
    for a, b in zip(m["automation_events"], plan["events"]):
        assert a["frame"] == b["frame"] and list(a["parameters"]) == list(b["parameters"])
        assert all(word(a["parameters"][k]) == word(v) for k, v in b["parameters"].items())
    assert [str(p["id"]) for p in m["actual_parameters"]] == artifact["public_parameter_ids"]["reference"]
    for k, v in plan["parameters"].items():
        hits = [p for p in m["actual_parameters"] if str(p["id"]) == k]
        assert len(hits) == 1 and word(hits[0]["normalized"]) == word(v)
    assert len(m["files"]) == 1
    f = m["files"][0]
    assert f["file"] == "probe.wav" and f["frames"] == case["frames"] and f["latency_samples"] == 0
    assert Path(f["input"]).resolve() == c.input_path(case).resolve()


def controls(artifact, refs):
    import numpy as np
    rows = []; ab = []
    for case in c.cases():
        data = {}
        for repeat in c.REPEATS:
            y = data[repeat] = c.load(c.output("reference", case, repeat), case)
            manifest(case, repeat, artifact)
            exact = None
            if case["name"] == "original_cache_control":
                pin = refs["original_reference_cache"]; cache = c.load(pin["path"], case, pin["sha256"])
                exact = bool(np.array_equal(y.view(np.uint32), cache.view(np.uint32)))
            rows.append({"case": case["name"], "repeat": repeat, "original_complete_reference_cache_words_exact": exact})
        ab.append({"case": case["name"], "all_complete_words_exact": bool(np.array_equal(
            data["A"].view(np.uint32), data["B"].view(np.uint32)))})
    return {"all_pass": all(r["original_complete_reference_cache_words_exact"] is not False for r in rows)
            and len(ab) == 3 and all(r["all_complete_words_exact"] for r in ab),
            "rows": rows, "AB_controls": ab}


def activity(role):
    """Assess the unchanged prospective public-output control; infer no private gate."""
    import numpy as np
    pin = c.read(c.OUT / "ADOPTION.json")["prior_activity_protocol"]
    assert c.sha(pin["path"]) == pin["sha256"]
    protocol = c.read(pin["path"]); rows = []
    assert protocol["block_frames"] == 128
    for case in c.cases():
        if case["name"] not in protocol["conditioned_cases"]: continue
        for repeat in c.REPEATS:
            y = c.load(c.output(role, case, repeat), case)
            for name, (lo, hi) in protocol["windows"].items():
                assert (hi - lo) % 128 == 0
                peaks = np.max(np.abs(y[lo:hi].reshape(-1, 128, 2)), axis=(1, 2))
                failed = np.flatnonzero(peaks <= protocol["minimum_pooled_stereo_absolute_peak_FS_strictly_greater_than"])
                rows.append({"role": role, "case": case["name"], "repeat": repeat,
                    "window": name, "begin": lo, "end": hi, "blocks": len(peaks),
                    "minimum_block_peak_FS": float(np.min(peaks)),
                    "failed_block_begin_frames": [lo + 128 * int(k) for k in failed],
                    "all_pass": len(failed) == 0})
    result = {"role": role, "protocol": pin, "rows": rows,
        "all_pass": len(rows) == 8 and all(row["all_pass"] for row in rows),
        "output_only_observation_no_native_rerender_or_private_gate_inference": True}
    c.dump(c.OUT / ("ACTIVITY-" + role + ".json"), result)
    assert result["all_pass"], "Prospective public-output activity control failed; retained, no fallback."
    return result


def render(refs):
    legacy = c.module(refs["legacy_control"]); artifact = legacy.reference_artifacts()
    assert not (c.OUT / "renders/reference").exists()
    native_activity = activity("native")
    planned = []
    for case in c.cases():
        for repeat in c.REPEATS:
            planned.append({"case": case["name"], "repeat": repeat, "key": case["name"] + "--" + repeat,
                "argv": ["/usr/bin/arch", "-arm64", refs["host_binary"]["path"], "--plugin", refs["reference_bundle_pointer"],
                         "--input", str(c.input_path(case).parent), "--output", str(c.OUT / "renders/reference" / repeat),
                         "--plan", str(c.OUT / "plans/reference" / (case["name"] + ".json")),
                         "--sample-rate", "96000", "--block-size", "128"]})
    assert len(planned) == 6
    c.dump(c.OUT / "COMMANDS-reference.json", {"commands": planned, "locked_before_first_process": True})
    folder = c.OUT / "attempts-reference"; folder.mkdir(exist_ok=False)
    for n, item in enumerate(planned):
        c.source_check(); c.adopted()
        assert c.sha(refs["host_binary"]["path"]) == refs["host_binary"]["sha256"]
        log = folder / (item["key"] + ".log"); code = None; error = None
        try:
            with log.open("x") as f: code = subprocess.run(item["argv"], stdout=f, stderr=subprocess.STDOUT, timeout=1200).returncode
        except BaseException as exc: error = repr(exc)
        c.dump(log.with_suffix(".json"), {**item, "returncode": code, "error": error,
            "log_sha256": c.sha(log), "fresh_process": True})
        assert code == 0 and error is None, "Failed reference capture retained; no retry."
        case = next(x for x in c.cases() if x["name"] == item["case"])
        manifest(case, item["repeat"], artifact)
        if item["case"] == "original_cache_control":
            import numpy as np
            pin = refs["original_reference_cache"]
            y = c.load(c.output("reference", case, item["repeat"]), case)
            cache = c.load(pin["path"], case, pin["sha256"])
            assert np.array_equal(y.view(np.uint32), cache.view(np.uint32)), "Original reference cache failed before conditioned captures."
        print("reference", n + 1, "/6; old exact-isolation native gate remains FAILED", flush=True)
    result = controls(artifact, refs); c.dump(c.OUT / "CONTROLS-reference.json", result)
    assert result["all_pass"], "Reference cache/AB/metadata control failed; observation held."
    reference_activity = activity("reference")
    legacy.reference_artifacts()
    files = {**c.inventory(c.OUT / "renders/reference"), **c.inventory(folder)}
    for name in ["COMMANDS-reference.json", "CONTROLS-reference.json", "ACTIVITY-native.json", "ACTIVITY-reference.json"]:
        files[str(c.OUT / name)] = c.sha(c.OUT / name)
    return {**header(), **result, "outputs": 6, "files": files,
        "public_activity_controls": {"native": native_activity, "reference": reference_activity},
        "prior_exact_isolation_gate_remains_FAILED": True,
        "known_native_residuals": c.read(c.OUT / "ADOPTION.json")["native_stereo_fixed_window_summaries"],
        "observational_capture_only_no_private_state_or_accuracy_promotion_claim": True}


def main():
    refs = c.authorize("reference"); before = c.environment_check(); error = None; result = None
    c.dump(c.OUT / "RUNTIME-BEFORE-reference.json", {**header(), "environment": before})
    try:
        result = render(refs); c.verify(result["files"])
    except BaseException as exc:
        error = repr(exc)
        c.dump(c.OUT / "FAILURE-reference.json", {**header(), "error": error,
            "retained_files": {**c.inventory(c.OUT / "renders/reference"), **c.inventory(c.OUT / "attempts-reference")},
            "retained_activity_files": {str(p): c.sha(p) for p in c.OUT.glob("ACTIVITY-*.json")},
            "prior_exact_isolation_gate_remains_FAILED": True, "no_retry_or_subset_rescue": True})
        raise
    finally: c.environment_finish("reference", before, error)
    c.dump(c.OUT / "RECEIPT-reference.json", result)


if __name__ == "__main__": main()
