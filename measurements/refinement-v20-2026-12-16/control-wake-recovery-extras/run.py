"""Separate Root-gated native, inherited stage-guard and complete-score stages."""
import argparse
import subprocess
import sys
import common as c

sys.dont_write_bytecode = True


def native(role):
    stage = "native-" + role
    assert not (c.OUT / "renders" / role).exists() and not (c.OUT / "workers" / role).exists()
    root = c.OUT / "attempts" / stage
    root.mkdir(parents=True, exist_ok=False)
    records, files = [], {}
    for group in dict.fromkeys(r["group"] for r in c.rows()):
        command = [c.PYTHON, "-B", str(c.OUT / "worker.py"), "--role", role, "--group", group]
        log = root / (group + ".log")
        code, error = None, None
        try:
            with log.open("x") as stream:
                code = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, cwd=c.OUT,
                                      timeout=c.TIMEOUT, check=False).returncode
        except BaseException as caught:
            error = repr(caught)
        finally:
            attempt = log.with_suffix(".json")
            c.dump(attempt, {"command": command, "returncode": code, "call_error": error,
                "timeout_seconds": c.TIMEOUT, "log_sha256": c.sha(log), "partial_files_retained_no_retry": True})
            files[str(attempt)] = c.sha(attempt)
            files[str(log)] = c.sha(log)
        receipt = c.OUT / "workers" / role / group / "WORKER-RECEIPT.json"
        assert code == 0 and error is None and receipt.exists(), (group, code, error)
        value = c.read(receipt)
        assert value["all_pass"] is True and value["call_error"] is None
        assert value["source_freeze_sha256"] == c.sha(c.OUT / "SOURCE-FROZEN.json")
        c.verify(value["files"])
        files.update(value["files"])
        files[str(receipt)] = c.sha(receipt)
        records += value["rows"]
        print(stage, group, "completed", len(records), "/152", flush=True)
    assert len(records) == 152 and {r["key"] for r in records} == {r["key"] for r in c.rows()}
    exact = all(r["full_words_exact_original_accepted_cache"] is True for r in records) if role == "h0" else None
    passed = all(r["all_pass"] for r in records) and (role != "h0" or exact)
    c.dump(c.receipt(stage), {"stage": stage, "source_freeze_sha256": c.sha(c.OUT / "SOURCE-FROZEN.json"),
        "records": 152, "rows": records, "files": files, "all_pass": bool(passed),
        "all152_full_words_exact_original_accepted_cache": exact,
        "no_reference_process_or_new_input": True, "reported_latency_unavailable_from_native_API": True})
    assert passed


def stage_guards(stage):
    action = "build" if stage == "build-stage-guards" else "run"
    adapter = c.read(c.OUT / "STAGE-ADAPTER.json")
    root = c.OUT / "attempts" / stage
    root.mkdir(parents=True, exist_ok=False)
    files, results = {}, []
    go = c.OUT / ("ROOT-GO-" + stage + ".json")
    allowed = c.read(go)["stage_adapter_allowed"]
    assert allowed == [action + ":" + role + ":" + kind for role in ("h0", "h2") for kind in ("baseline", "edge-and-own-wake")]
    for operation in allowed:
        command = [c.PYTHON, "-B", adapter["runner"]["path"], "--go", str(go), "--operation", operation]
        log = root / (operation.replace(":", "--") + ".log")
        code, error = None, None
        try:
            with log.open("x") as stream:
                code = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, cwd=c.OUT,
                                      timeout=c.TIMEOUT, check=False).returncode
        except BaseException as caught:
            error = repr(caught)
        finally:
            attempt = log.with_suffix(".json")
            c.dump(attempt, {"command": command, "returncode": code, "call_error": error,
                "timeout_seconds": c.TIMEOUT, "log_sha256": c.sha(log), "partial_files_retained_no_retry": True})
            files[str(attempt)] = c.sha(attempt)
            files[str(log)] = c.sha(log)
        assert code == 0 and error is None, (operation, code, error)
        evidence = adapter["operation_evidence"][operation]
        for path in evidence:
            assert c.Path(path).is_file(), path
            files[path] = c.sha(path)
        results.append({"operation": operation, "returncode": code, "evidence_files": evidence})
        c.source_check()
    assert len(results) == 4
    c.dump(c.receipt(stage), {"stage": stage, "source_freeze_sha256": c.sha(c.OUT / "SOURCE-FROZEN.json"),
        "operations": results, "files": files, "all_pass": True,
        "original_assertion_bodies_and_tolerances_unchanged": True})


def analyze():
    import numpy as np
    from scipy.io import wavfile
    import metrics as m
    expected = c.rows()
    folder = c.OUT / "analysis"
    folder.mkdir(exist_ok=False)
    results, arrays, cache_files = [], {}, {}
    for row in expected:
        reference = row["reference"]
        assert c.sha(reference["path"]) == reference["sha256"]
        rate, target = wavfile.read(reference["path"])
        assert rate == row["rate"] and target.dtype == np.float32 and target.shape == (row["frames"], 2) and np.isfinite(target).all()
        values = {role: np.load(c.output_path(role, row), mmap_mode="r", allow_pickle=False) for role in ("h0", "h2")}
        assert all(a.dtype == np.float32 and a.shape == target.shape and np.isfinite(a).all() for a in values.values())
        score = {}
        for role, value in values.items():
            score[role] = {"all": m.metric(value, target),
                "per_channel": [m.metric(value[:, ch], target[:, ch]) for ch in range(2)],
                "windows": {name: m.metric(value[begin:end], target[begin:end]) if end > begin else {"words": 0}
                    for name, (begin, end) in row["windows"].items()}}
        old, new = score["h0"]["all"], score["h2"]["all"]
        held = all(score[role]["windows"]["held"]["bitwise_exact"] for role in ("h0", "h2")) if row.get("held_must_remain_exact") else None
        live = all(score[role]["windows"]["live"]["bitwise_exact"] for role in ("h0", "h2")) if row.get("original_live_must_remain_exact") else None
        quiet = all(score[role]["all"]["bitwise_exact"] for role in ("h0", "h2")) if row.get("complete_must_remain_exact") else None
        results.append({"key": row["key"], "suite": row["suite"], "before": score["h0"], "after": score["h2"],
            "strict_complete_peak_regression": new["peak_FS"] > old["peak_FS"],
            "strict_complete_RMS_regression": new["rms_FS"] > old["rms_FS"],
            "H0_and_H2_held_exact_reference": held, "H0_and_H2_original_live_exact_reference": live,
            "H0_and_H2_quiet_complete_exact_reference": quiet,
            "all_original_stereo_positions_prefix_wake_tails_retained": True})
        cache_files[reference["path"]] = reference["sha256"]
        if row["suite"] == "latency54":
            arrays[row["key"]] = {**values, "reference": target}
    onset = []
    for key in sorted({r["pair_key"] for r in expected if r["suite"] == "latency54"}):
        pair = [r for r in expected if r["suite"] == "latency54" and r["pair_key"] == key]
        assert len(pair) == 2 and {r["probe"] for r in pair} == {"probe.wav", "control.wav"}
        probe = next(r for r in pair if r["probe"] == "probe.wav")
        control = next(r for r in pair if r["probe"] == "control.wav")
        diagnostic = {role: m.pair_diagnostic(arrays[probe["key"]][role], arrays[control["key"]][role], probe)
                      for role in ("h0", "h2", "reference")}
        onset.append({"pair": key, "roles": diagnostic,
            "H0_and_H2_significant_onset_at_known_input_frame": all(diagnostic[role]["significant_causal_onset_offset"] == 0 for role in ("h0", "h2")),
            "reference_onset_diagnostic_retained_not_remeasured": True,
            "no_peak_phase_or_group_delay_substitution_for_transport": True})
    assert len(results) == 152 and len(onset) == 54
    gains = [r for r in results if r["suite"] == "gain42"]
    quiet = [r for r in results if r["suite"] == "quiet2"]
    latency = [r for r in results if r["suite"] == "latency54"]
    assert len(gains) == 42 and len(quiet) == 2 and len(latency) == 108
    assert sum(r["H0_and_H2_original_live_exact_reference"] is not None for r in gains) == 39
    gates = {"all152_no_strict_complete_peak_or_RMS_regression": all(not r["strict_complete_peak_regression"] and not r["strict_complete_RMS_regression"] for r in results),
        "all42_original_held_windows_word_exact": all(r["H0_and_H2_held_exact_reference"] is True for r in gains),
        "original39_live_intervals_word_exact": all(r["H0_and_H2_original_live_exact_reference"] is True for r in gains if r["H0_and_H2_original_live_exact_reference"] is not None),
        "both_quiet_active_complete_recordings_word_exact": all(r["H0_and_H2_quiet_complete_exact_reference"] is True for r in quiet),
        "all54_H0_and_H2_significant_onsets_at_known_input_frame": all(r["H0_and_H2_significant_onset_at_known_input_frame"] for r in onset),
        "all_inherited_stage_and_empty_call_guards_pass": c.verify_receipt("run-stage-guards")["all_pass"] is True}
    c.verify(cache_files)
    path = folder / "RAW-RESULTS.json"
    c.dump(path, {"source_freeze_sha256": c.sha(c.OUT / "SOURCE-FROZEN.json"), "rows": results,
        "latency_pair_diagnostics": onset, "gates": gates, "all_extra_guards_pass": all(gates.values()),
        "all_complete_scores_failures_and_original_exactness_obligations_retained": True,
        "known_data_not_new_reference_or_blind_validation": True, "no_fit_alignment_trim_normalization_or_latency_compensation": True,
        "native_reported_latency_not_available_actual_candidate_VST_and_device_IO_not_tested": True,
        "no_production_promotion_or_sonic_identity_claim": True})
    c.dump(c.receipt("analyze"), {"stage": "analyze", "source_freeze_sha256": c.sha(c.OUT / "SOURCE-FROZEN.json"),
        "files": {str(path): c.sha(path)}, "gates": gates, "all_pass": all(gates.values())})


def main(stage):
    before = c.go(stage, snapshot=True)
    error = None
    try:
        assert not c.receipt(stage).exists()
        if stage.startswith("native-"):
            native(stage[7:])
        elif stage in ("build-stage-guards", "run-stage-guards"):
            stage_guards(stage)
        else:
            analyze()
    except BaseException as caught:
        error = repr(caught)
        partial = {str(p): c.sha(p) for base in (c.OUT / "renders", c.OUT / "workers", c.OUT / "attempts", c.OUT / "analysis")
                   for p in base.rglob("*") if p.is_file()}
        c.dump(c.OUT / ("FAILURE-" + stage + ".json"), {"stage": stage, "error": error, "partial_files": partial,
            "all_partial_outputs_preserved_no_retry_or_fallback": True})
        raise
    finally:
        c.finish_runtime(stage, before, c.OUT / ("RUNTIME-" + stage + ".json"), error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=c.STAGES)
    args = parser.parse_args()
    main(args.stage)
