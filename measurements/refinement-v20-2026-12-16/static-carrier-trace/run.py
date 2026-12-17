"""Root-gated range-only builds,40 fidelity runs, then owned static comparisons."""
import argparse
import subprocess
import sys
import common as c

sys.dont_write_bytecode = True


def build():
    commands = c.read(c.OUT / "BUILD-COMMANDS.json")["commands"]; ref = c.refs()
    original = c.read(ref["original_build_commands"]["path"])["commands"]["instrumented"]
    for history in c.HISTORIES:
        command = commands[history]; folder = c.OUT / "build" / history
        assert not folder.exists() and not c.compile_receipt(history).exists()
        overlay = str(c.OUT / "ranges" / history)
        expected = list(original); at = expected.index("-I"); expected[at:at] = ["-I", overlay]
        expected[-1] = str(folder / "render.dylib"); assert command == expected
        assert not (c.Path(ref["instrumented_model"]["path"]).parent / "OwnedStartupTrace.h").exists()
        folder.mkdir(parents=True); log = folder / "compile.log"
        status = None; error = None
        try:
            with log.open("x") as stream:
                result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=c.TIMEOUT)
            status = result.returncode
        except BaseException as exception:
            error = repr(exception)
        finally:
            library = folder / "render.dylib"
            c.dump(c.compile_receipt(history), {"history": history, "source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json"),
                   "command": command, "returncode": status, "error": error, "compile_only": True,
                   "model_sha256": ref["instrumented_model"]["sha256"], "bridge_sha256": ref["instrumented_bridge"]["sha256"],
                   "range_header_sha256": c.sha(c.OUT / "ranges" / history / "OwnedStartupTrace.h"),
                   "library_file": str(library), "library_sha256": c.sha(library) if library.exists() else None,
                   "log_file": str(log), "log_sha256": c.sha(log) if log.exists() else None})
        assert status == 0 and error is None, "Compile failure retained; no automatic retry."
        c.source_check(); c.model_lock(history)


def render():
    assert not (c.OUT / "renders").exists() and not (c.OUT / "attempts").exists()
    (c.OUT / "attempts").mkdir(); rows = []; files = {}
    try:
        for mode in c.MODES:
            for case in c.plan()["cases"]:
                stem = mode+"--"+case["name"]; log = c.OUT / "attempts" / (stem+".log")
                command = [sys.executable, "-B", str(c.OUT / "worker.py"), "--mode", mode, "--case", case["name"]]
                code = None; error = None
                try:
                    with log.open("x") as stream:
                        value = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=c.TIMEOUT, cwd=c.OUT)
                    code = value.returncode
                except BaseException as exception:
                    error = repr(exception)
                finally:
                    attempt = log.with_suffix(".json")
                    c.dump(attempt, {"command": command, "returncode": code, "error": error,
                           "timeout_seconds": c.TIMEOUT, "fresh_process": True, "log_sha256": c.sha(log)})
                    files[str(attempt)] = c.sha(attempt); files[str(log)] = c.sha(log)
                    path = c.OUT / "renders" / mode / case["name"] / "WORKER-RECEIPT.json"
                    if path.exists():
                        result = c.read(path); c.verify(result["files"]); files.update(result["files"])
                        files[str(path)] = c.sha(path); rows.append(result)
                assert code == 0 and error is None and path.exists(), (stem, code, error)
                print("Static owned fidelity", len(rows), "/40", flush=True)
        on = [r for r in rows if r["mode"] == "on"]; off = [r for r in rows if r["mode"] == "off"]
        assert len(on) == len(off) == 20
        by = {(r["mode"], r["case"]): r for r in rows}
        on_cache = all(r["fullrecord_words_exact_accepted_cache"] for r in on)
        off_cache = all(r["fullrecord_words_exact_accepted_cache"] for r in off)
        on_off = all(by["on", x["name"]]["audio_raw_sha256"] == by["off", x["name"]]["audio_raw_sha256"] for x in c.plan()["cases"])
        controls = all(r["all_pass"] and r["post_source_runtime_controls_pass"] and
                       r["trace_control_checks_pass"] and r["input_words_unchanged"] for r in rows)
        for h in c.HISTORIES: c.model_lock(h)
        c.dump(c.OUT / "RECEIPT-render.json", {"source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json"),
               "ON_records": 20, "OFF_records": 20, "fresh_processes": 40, "rows": rows, "files": files,
               "all20_ON_fullrecord_cache_words_exact": on_cache, "all20_OFF_fullrecord_cache_words_exact": off_cache,
               "all20_ON_OFF_fullaudio_word_exact": on_off, "all_instrumentation_controls_pass": controls,
               "all_pass": bool(on_cache and off_cache and on_off and controls), "no_trace_interpretation_performed": True})
    except BaseException as error:
        partial = {str(p): c.sha(p) for p in c.OUT.rglob("*") if p.is_file() and
                   ("renders" in p.relative_to(c.OUT).parts or "attempts" in p.relative_to(c.OUT).parts)}
        c.dump(c.OUT / "RENDER-FAILURE.json", {"error": repr(error), "completed_receipts": rows,
               "partial_files": partial, "no_retry_or_interpretation": True})
        raise


def compare():
    # go(compare) has already required ALL20ON/OFF cache parities before loading trace values.
    import numpy as np
    plan = c.plan(); receipt = c.read(c.OUT / "RECEIPT-render.json")
    source_zero = all(r["left_input_preprobe_all_positive_zero_words"] and r["RNE_zero_proof_precondition"] for r in receipt["rows"])
    names = {r["name"]: r["index"] for r in c.columns()}; pairs = []
    carrier_names = ["after_hp2_l", "color_awake", "state_color_frequency", "state_color_gain",
                     "target_color_frequency", "target_color_gain"] + ["color_coeff_"+x for x in ("b0", "b1", "b2", "a1", "a2")]
    for scalar in ("quarter", "eighth"):
        for probe in ("zero.wav", "positive_full.wav", "negative_full.wav", "positive_half.wav", "negative_half.wav"):
            cases = {h: next(x for x in plan["cases"] if x["history"] == h and x["scalar"] == scalar and x["probe"] == probe) for h in c.HISTORIES}
            arrays = {h: np.load(c.OUT / "renders/on" / cases[h]["name"] / "trace-with-guards.npy", mmap_mode="r", allow_pickle=False)[1:-1] for h in c.HISTORIES}
            a, b = arrays["cold"], arrays["silent-first"]
            assert a.shape == b.shape == (16549, 76) and a.dtype == b.dtype == np.float64
            columns = []
            for description in c.columns():
                index = description["index"]; av, bv = a[:, index], b[:, index]
                neq = av.view(np.uint64) != bv.view(np.uint64); where = np.flatnonzero(neq)
                first = int(where[0]) if len(where) else None
                value = {"name": description["name"], "index": index, "group": description["group"],
                         "equal_all_words": not bool(len(where)), "different_words": int(len(where)),
                         "at_probe": {"equal_words": bool(av[128:129].view(np.uint64)[0] == bv[128:129].view(np.uint64)[0]),
                                      "cold_hex": float(av[128]).hex(), "silent_hex": float(bv[128]).hex()},
                         "first_difference": None if first is None else {"trace_row": first, "relative_to_probe": first-128,
                              "cold_absolute_frame": cases["cold"]["trace_begin"]+first,
                              "silent_absolute_frame": cases["silent-first"]["trace_begin"]+first,
                              "cold_hex": float(av[first]).hex(), "silent_hex": float(bv[first]).hex()}}
                if index in (0, 1, 3):
                    relative_a = av-cases["cold"]["prefix"]; relative_b = bv-cases["silent-first"]["prefix"]
                    value["prefix_normalized_metadata_words_equal"] = bool(np.array_equal(relative_a.view(np.uint64), relative_b.view(np.uint64)))
                columns.append(value)
            lookup = {r["name"]: r for r in columns}
            carrier_equal = all(lookup[name]["equal_all_words"] for name in carrier_names)
            local_zero = all(bool(np.all(arrays[h][:128, names["after_hp2_l"]].view(np.uint64) == 0)) for h in c.HISTORIES)
            positive_b0 = all(bool(np.all(arrays[h][:, names["color_coeff_b0"]] > 0)) for h in c.HISTORIES)
            source_premise = bool(source_zero and local_zero and positive_b0)
            pairs.append({"scalar": scalar, "probe": probe, "columns": columns,
                          "source_zero_state_proof_preconditions_checked": source_premise,
                          "entire_common_window_Left_input_Color_controls_5coefs_awake_words_equal": carrier_equal,
                          "audio_memories_not_measured": True,
                          "zero_Left_memories_deduced_from_source_ONLY_when_proof_preconditions_hold": source_premise,
                          "RIGHT_memories_and_whole_pipeline_state_equality_not_established": True,
                          "no_reference_internal_claim": True})
    folder = c.OUT / "comparison"; folder.mkdir(exist_ok=False)
    all_same = all(p["entire_common_window_Left_input_Color_controls_5coefs_awake_words_equal"] for p in pairs)
    all_zero = all(p["source_zero_state_proof_preconditions_checked"] for p in pairs)
    c.dump(folder / "COMPARISONS.json", {"source_freeze_sha256": c.sha(c.OUT / "FROZEN-BEFORE.json"),
           "render_receipt_sha256": c.sha(c.OUT / "RECEIPT-render.json"), "pairs": pairs,
           "all10_matched_history_pairs_window_carriers_equal": all_same, "source_zero_premises_all_pairs": all_zero,
           "trace_arrays_retained_lossless_in_worker_files": True,
           "necessary_premise": "At the owned ColorLEFT output, a deterministic homogeneous zero-preserving alternative receiving the same coefficient/input sequence and same zero initial state cannot create history separation solely by a state-basis change. RIGHT memories and downstream linked dynamics can still carry history, so this is not a whole-plugin exclusion. No private reference state is observed.",
           "no_private_reference_coefficients_or_audio_memories_observed": True, "no_candidate_selected": True})
    (folder / "REVIEW.md").write_text("Owned static carrier comparison only.\n\nAll20ON+20OFF full cache word controls passed before trace reads.\n\n"
        + f"All10 matched-history LEFT/Color carrier windows word-equal: {all_same}. Source zero-state proof preconditions hold: {all_zero}.\n\n"
        + "LEFT filter memories are source-deduced under the separate proof, not traced. RIGHT states are not claimed zero; RIGHT/downstream carriers prevent a whole-plugin exclusion from LEFT equality alone. No private reference coefficient/state or replacement model follows.\n")


def main(stage):
    before = c.go(stage, snapshot=True); error = None
    try:
        {"build": build, "render": render, "compare": compare}[stage]()
    except BaseException as exception:
        error = repr(exception); raise
    finally:
        c.finish_runtime(stage, before, c.OUT / ("RUNTIME-"+stage+".json"), error)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("stage", choices=("build", "render", "compare"))
    args = parser.parse_args(); main(args.stage)
