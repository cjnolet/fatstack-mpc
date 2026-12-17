"""Source/declared-metadata preparation only; never opens audio or libraries."""
from pathlib import Path
import ast
import hashlib
import json
import struct

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
V9 = BASE / "measurements/refinement-v9-2026-12-15"
V15 = BASE / "measurements/refinement-v15-2026-12-16"
H2 = OUT.parent / "control-wake-recovery"
EXTRA = BASE / "measurements/refinement-v19-2026-12-16/sleep-target-snap/EXTRA-GUARDS-PLAN.json"
EXTRA_SHA = "9a6d8a077d14ae50ee542e86dd9534610d656420779a10e1c6b4446bc2161990"


def read(path):
    path = Path(path)
    assert path.suffix == ".json"
    return json.loads(path.read_text())


def sha(path):
    path = Path(path)
    assert path.suffix.lower() not in {".wav", ".npy", ".npz", ".dylib", ".so"}
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    assert sha(EXTRA) == EXTRA_SHA
    source_metadata = {str(EXTRA): EXTRA_SHA}
    for path, digest in read(EXTRA)["source_metadata_files"].items():
        assert sha(path) == digest
        source_metadata[path] = digest
    records, data_pins = [], {}

    def metadata(path):
        source_metadata[str(path)] = sha(path)
        return read(path)

    def audio_binding(path, digest):
        path = str(path)
        assert Path(path).suffix == ".wav" and len(digest) == 64
        if path in data_pins:
            assert data_pins[path] == digest
        data_pins[path] = digest
        return {"path": path, "sha256": digest}

    gain = V9 / "gain-inverse-confirmation"
    jobs = metadata(gain / "JOBS.json")["jobs"]
    inputs = metadata(gain / "INPUTS.json")
    old = metadata(gain / "RESULTS.json")["records"]
    assert len(old) == 42
    live_exact = {r["key"] for r in old if r["window_reference_accuracy"]["live"]["h2-arm64"]["audio_bytes_equal"]}
    assert len(live_exact) == 39
    assert all(r["window_reference_accuracy"]["held"]["h2-arm64"]["audio_bytes_equal"] for r in old)
    reference_files = metadata(gain / "RENDER-reference.json")["files"]
    golden_files = metadata(gain / "RENDER-h2-arm64.json")["files"]
    for job in jobs:
        plans = metadata(Path(job["own_plan"]))["cases"]
        ref_plans = metadata(Path(job["reference_plan"]))["cases"]
        assert len(plans) == len(ref_plans) == len(inputs["positions"]) == 7
        for case, ref_case, position in zip(plans, ref_plans, inputs["positions"]):
            assert case["name"] == ref_case["name"] == position["case"]
            assert struct.pack("<f", case["parameters"]["Gain"]) == struct.pack("<f", ref_case["parameters"]["2"])
            assert struct.unpack("<I", struct.pack("<f", position["normalized"]))[0] == position["bits"]
            for probe in ("full.wav", "half.wav"):
                key = job["name"] + "/" + case["name"] + "/" + probe
                inp = next(r for r in inputs["files"] if r["rate"] == job["rate"] and r["name"] == probe)
                reference = gain / "renders/reference" / key
                golden = gain / "renders/h2-arm64" / key
                p, rate = job["prefix_frames"], job["rate"]
                windows = {"prefix": [0, p], "first128": [p, p + 128], "first4096": [p, p + 4096],
                           "live": [p, p + job["live_frames"]], "held": [p + round(1.25 * rate), p + round(2.25 * rate)],
                           "tail": [p + job["live_frames"], job["frames"]]}
                records.append({"key": "gain42/" + key, "original_key": key, "suite": "gain42", "group": "gain42-" + job["name"],
                    "rate": rate, "block": job["block"], "frames": job["frames"], "warmup_cycles": 0,
                    "initial": [case["parameters"][k] for k in ("Output", "Fatness", "Color", "Gain")], "events": [],
                    "input": audio_binding(inp["path"], inp["sha256"]),
                    "reference": audio_binding(reference, reference_files[str(reference)]),
                    "golden": audio_binding(golden, golden_files[str(golden)]),
                    "windows": windows, "held_must_remain_exact": True, "original_live_must_remain_exact": key in live_exact})

    quiet = V9 / "gain-audit"
    quiet_jobs = metadata(quiet / "JOBS.json")["jobs"]
    quiet_inputs = metadata(quiet / "INPUTS.json")["files"]
    ref_files = metadata(quiet / "RENDER-reference.json")["files"]
    actual = V9 / "gain-automation-actual"
    actual_files = metadata(actual / "RENDER-h2-arm64.json")["files"]
    for job in quiet_jobs:
        if job["family"] != "quiet-events":
            continue
        cases = metadata(Path(job["fatstack_plan"]))["cases"]
        ref_cases = metadata(Path(job["reference_plan"]))["cases"]
        assert len(cases) == len(ref_cases) == 1
        case, ref_case = cases[0], ref_cases[0]
        assert case["name"] == ref_case["name"] == "offgrid"
        for own_name, ref_name in (("Fatness", "0"), ("Color", "1"), ("Gain", "2")):
            assert struct.pack("<f", case["parameters"][own_name]) == struct.pack("<f", ref_case["parameters"][ref_name])
        current = [case["parameters"][k] for k in ("Output", "Fatness", "Color", "Gain")]
        events = []
        assert len(case["events"]) == len(ref_case["events"]) == 13
        for event, ref_event in zip(case["events"], ref_case["events"]):
            assert event["frame"] == ref_event["frame"]
            assert struct.pack("<f", event["parameters"]["Gain"]) == struct.pack("<f", ref_event["parameters"]["2"])
            current = list(current)
            current[3] = event["parameters"]["Gain"]
            events.append({"frame": event["frame"], "values": current})
        key = job["name"] + "/offgrid/probe.wav"
        inp = next(r for r in quiet_inputs if r["family"] == "quiet-events" and r["rate"] == job["rate"])
        reference = quiet / "renders/reference" / key
        golden = actual / "renders/h2-arm64" / key
        records.append({"key": "quiet2/" + key, "original_key": key, "suite": "quiet2", "group": "quiet2-" + job["name"],
            "rate": job["rate"], "block": job["block"], "frames": job["frames"], "warmup_cycles": 0,
            "initial": [case["parameters"][k] for k in ("Output", "Fatness", "Color", "Gain")], "events": events,
            "input": audio_binding(inp["path"], inp["sha256"]),
            "reference": audio_binding(reference, ref_files[str(reference)]),
            "golden": audio_binding(golden, actual_files[str(golden)]), "windows": {}, "complete_must_remain_exact": True})

    latency = V15 / "latency-check"
    latency_records = metadata(latency / "RECORDS.json")["records"]
    latency_inputs = metadata(latency / "INPUT-MANIFEST.json")["inputs"]
    latency_freeze = metadata(latency / "FROZEN-BEFORE.json")
    ref_files = metadata(latency / "RENDER-reference.json")["files"]
    golden_files = metadata(latency / "NATIVE-h2.json")["files"]
    for name in ("PROTOCOL.json", "run.py", "prepare.py", "own-plan.json", "reference-plan.json", "JOBS.json"):
        metadata(latency / name) if name.endswith(".json") else source_metadata.update({str(latency / name): sha(latency / name)})
    for row in latency_records:
        inp = next(r for r in latency_inputs if r["path"] == row["input"])
        reference, golden = row["outputs"]["reference"], row["outputs"]["native-h2"]
        assert row["events"] == [] and row["frames"] > row["onset"]
        records.append({"key": "latency54/" + row["key"], "original_key": row["key"], "suite": "latency54", "group": "latency54-" + row["job"],
            **{k: row[k] for k in ("rate", "block", "frames", "onset", "mode", "case", "color", "initial", "events")},
            "probe": Path(row["input"]).name, "pair_key": row["job"] + "/" + row["case"], "warmup_cycles": 0,
            "input": audio_binding(row["input"], inp["sha256"]),
            "reference": audio_binding(reference, ref_files[reference]),
            "golden": audio_binding(golden, golden_files[golden]), "windows": {"prefix": [0, row["onset"]], "post_onset": [row["onset"], row["frames"]]}})
    assert latency_freeze["conditions"] == 54 and latency_freeze["records_per_role"] == len(latency_records) == 108
    assert {(r["rate"], r["block"], r["mode"], r["color"]) for r in latency_records} == {
        (rate, block, mode, color) for rate in (44100, 48000, 96000) for block in (64, 127, 128)
        for mode in ("warm", "cold") for color in (0., .25, 1.)}
    assert len(records) == 152 and len({r["key"] for r in records}) == 152
    assert len({r["group"] for r in records}) == 23
    assert {suite: sum(r["suite"] == suite for r in records) for suite in ("gain42", "quiet2", "latency54")} == {"gain42": 42, "quiet2": 2, "latency54": 108}
    h2_compile = metadata(H2 / "COMPILE-control-wake-recovery.json")
    for name in ("SOURCE-FROZEN.json", "SOURCE-PREPARATION.json", "PROTOCOL.json", "BUILD-COMMANDS.json"):
        metadata(H2 / name)
    source_metadata[str(H2 / "control-wake-recovery/model.cpp")] = sha(H2 / "control-wake-recovery/model.cpp")
    source_metadata[str(H2 / "control-wake-recovery/bridge.cpp")] = sha(H2 / "control-wake-recovery/bridge.cpp")
    support = {"python_runtime": {"path": str(BASE / "measurements/refinement-v19-2026-12-16/automation-localization/PYTHON-RUNTIME.json"), "sha256": "a923361c83dc26e38d56236b3997c0bdeabcd8221bbc366dd39d8a4983f6f73e"}}
    runtime_path = BASE / "measurements/refinement-v19-2026-12-16/sleep-target-snap/provenance/ACCEPTED-RUNTIME-BASELINE.json"
    support["accepted_runtime_baseline"] = {"path": str(runtime_path), "sha256": "ff43226a7b2ca4fce7b8fc14853b55354dcb42b3c699ebe3994c42fbd0293be6"}
    for value in support.values():
        assert sha(value["path"]) == value["sha256"]
        source_metadata[value["path"]] = value["sha256"]
    refs = {**support, "source_metadata_files": source_metadata,
        "extra_guard_plan": {"path": str(EXTRA), "sha256": EXTRA_SHA},
        "accepted_library": {"path": str(V9 / "gain-parameter-candidate/native209-build/render.dylib"), "sha256": "4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc"},
        "candidate_compile": {"path": str(H2 / "COMPILE-control-wake-recovery.json"), "sha256": sha(H2 / "COMPILE-control-wake-recovery.json")},
        "candidate_library": {"path": h2_compile["library_file"], "sha256": h2_compile["library_sha256"]},
        "eligibility_paths_future_Root_bound": {"known930": str(H2 / "RAW-RESULTS.json"), "fresh32": str(H2 / "PREFIX-COMPARISONS.json")},
        "no_audio_or_library_opened_by_preparation": True}
    dump(OUT / "RECORDS.json", {"records": records, "count": 152, "groups": 23, "roles": ["h0", "h2"], "captures_per_role": 152,
        "original39_live_exact_keys": sorted("gain42/" + k for k in live_exact), "latency_conditions": 54, "no_new_inputs_or_reference": True})
    dump(OUT / "AUDIO-PINS.json", {"files": data_pins, "declared_only_copied_from_original_metadata_no_audio_read_or_rehash": True})
    dump(OUT / "REFERENCES.json", refs)
    print(json.dumps({"source_metadata_files": len(source_metadata), "records": len(records), "audio_declared_pins": len(data_pins), "no_audio_read": True}, indent=2))


if __name__ == "__main__":
    main()
