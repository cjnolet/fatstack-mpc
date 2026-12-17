"""Existing H2/current-host artifact parity only after all native guard gates pass."""
from pathlib import Path
import hashlib
import struct
import subprocess
import guard as g


def words(mapping):
    return [(key, struct.pack("<f", value).hex()) for key, value in mapping.items()]


def main():
    p = g.check(data=True, actual=True)
    native = g.read(g.OUT / "NATIVE-RESULTS.json")
    assert native["all_pass"] is True and all(native["gates"].values())
    assert native["source_freeze_sha256"] == g.sha(g.OUT / "SOURCE-FROZEN.json")
    attempts = []
    cases = g.read(g.OUT / "actual-plan.json")["cases"]
    for repeat in ("A", "B"):
        destination = g.OUT / "renders/actual" / repeat
        assert not destination.exists()
        command = ["/usr/bin/arch", "-arm64", p["current_host"]["path"], "--plugin", p["actual_H2"]["bundle"],
            "--input", str(Path(p["input"]["path"]).parent), "--output", str(destination),
            "--plan", str(g.OUT / "actual-plan.json"), "--sample-rate", "44100", "--block-size", "128"]
        log = g.OUT / ("actual-" + repeat + ".log")
        code = error = None
        try:
            with log.open("x") as stream:
                code = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=1200).returncode
        except BaseException as caught:
            error = repr(caught)
        finally:
            row = {"command": command, "returncode": code, "error": error,
                "log_sha256": g.sha(log), "partial_outputs_preserved_no_retry": True}
            g.dump(g.OUT / ("actual-" + repeat + "-ATTEMPT.json"), row)
            attempts.append(row)
        assert code == 0 and error is None, row
        g.check(data=True, actual=True)
    import numpy as np
    from scipy.io import wavfile
    import metrics as m
    results, output_files = [], {}
    for record in g.read(g.OUT / "EXPECTED-16.json")["records"]:
        folder = g.OUT / "renders/actual" / record["repeat"] / record["arm"]
        manifest = g.read(folder / "manifest.json")
        case = next(c for c in cases if c["name"] == record["arm"])
        assert Path(manifest["plugin"]).resolve() == Path(p["actual_H2"]["bundle"]).resolve()
        assert manifest["plugin_name"] == "Fatstack" and manifest["plugin_version"] == "0.2.9"
        assert manifest["sample_rate"] == g.RATE and manifest["buffer_size"] == g.BLOCK and manifest["warmup_cycles"] == 0
        assert manifest["host"] == "JUCE 8.0.12" and manifest["latency_compensation"] is False
        assert words(manifest["normalized_parameters"]) == words(case["parameters"])
        assert len(manifest["automation_events"]) == len(case["events"]) == 11
        for actual, expected in zip(manifest["automation_events"], case["events"]):
            assert actual["frame"] == expected["frame"] and words(actual["parameters"]) == words(expected["parameters"])
        for name, value in case["parameters"].items():
            hits = [x for x in manifest["actual_parameters"] if x["name"] == name or str(x["id"]) == name]
            assert len(hits) == 1 and struct.pack("<f", hits[0]["normalized"]) == struct.pack("<f", value)
        assert len(manifest["files"]) == 1
        entry = manifest["files"][0]
        assert entry["file"] == "probe.wav" and entry["frames"] == g.FRAMES and entry["latency_samples"] == 0
        assert Path(entry["input"]).resolve() == Path(p["input"]["path"]).resolve()
        path = folder / "probe.wav"
        rate, audio = wavfile.read(path)
        native_audio = np.load(g.OUT / "renders/native" / record["repeat"] / (record["arm"] + ".npy"), mmap_mode="r", allow_pickle=False)
        assert rate == g.RATE and audio.dtype == np.float32 and audio.shape == native_audio.shape == (g.FRAMES, 2) and np.isfinite(audio).all()
        exact = bool(np.array_equal(audio.view(np.uint32), native_audio.view(np.uint32)))
        results.append({"key": record["key"], "complete_words_exact_native": exact,
            "complete_metric_vs_native": m.metric(audio, native_audio), "all_metadata_checks_pass": True,
            "event_metadata_is_requested_words_not_exact_readback_claim": True})
        output_files[str(path)] = g.sha(path)
        output_files[str(folder / "manifest.json")] = g.sha(folder / "manifest.json")
    pairs = []
    for name in p["case_order"]:
        a, b = [wavfile.read(g.OUT / "renders/actual" / repeat / name / "probe.wav")[1] for repeat in ("A", "B")]
        pairs.append({"arm": name, "complete_words_exact": bool(np.array_equal(a.view(np.uint32), b.view(np.uint32)))})
    passed = len(results) == 16 and all(r["complete_words_exact_native"] for r in results) and all(r["complete_words_exact"] for r in pairs)
    g.check(data=True, actual=True)
    g.dump(g.OUT / "ACTUAL-RESULTS.json", {"source_freeze_sha256": g.sha(g.OUT / "SOURCE-FROZEN.json"),
        "native_results_sha256": g.sha(g.OUT / "NATIVE-RESULTS.json"), "rows": results, "A_B_pairs": pairs,
        "files": output_files, "attempts": attempts, "all_pass": passed,
        "no_reference_process_source_change_subset_rescue_or_retry": True})
    print("Actual H2 complete-word parity", passed, g.sha(g.OUT / "ACTUAL-RESULTS.json"), flush=True)
    assert passed


if __name__ == "__main__":
    main()
