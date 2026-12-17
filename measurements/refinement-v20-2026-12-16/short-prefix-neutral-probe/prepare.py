"""Thin source/declared-metadata packet only; no prepared or numerical imports."""
from pathlib import Path
import copy
import hashlib
import json
import struct

OUT = Path(__file__).resolve().parent
Q = OUT.parent / "gain-wake-probe"
H2 = OUT.parent / "control-wake-recovery"
HOST_BUILD = OUT.parent / "control-wake-recovery-artifacts-attempt2/HOST-BUILD.json"
ACTUAL = OUT.parent / "control-wake-recovery-actual-check/CANDIDATE-BINDING.json"
ADMISSION = OUT.parent / "color-notification-control/DRAFT-HOST-ADMISSION.json"
PREFIXES = (0, 256, 8192, 32768, 44032, 44288, 65536, 353024)
ARMS = ("original", "fatness_color_held", "all_neutral")
CUTS = (1, 31, 63, 64, 65, 16317, 40131, 76293, 124803, 192717, 229761)


def sha(path):
    path = Path(path)
    assert path.suffix not in {".wav", ".npy", ".npz", ".dylib", ".so"}
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    assert Path(path).suffix == ".json"
    return json.loads(Path(path).read_text())


def dump(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    assert not (OUT / "plans").exists()
    refs = {}
    def metadata(path):
        refs[str(path)] = sha(path)
        return read(path)
    inputs = metadata(Q / "INPUT-BYTES-LOCK.json")
    assert [r["prefix_frames"] for r in inputs["rows"]] == list(PREFIXES)
    assert all(r["frames"] == r["prefix_frames"] + 286650 and r["positivezero_prefix_and_literal_suffix_verified"] for r in inputs["rows"])
    assert len({r["suffix_raw_sha256"] for r in inputs["rows"]}) == 1
    q_refs = metadata(Q / "REFERENCES.json")
    artifact = metadata(Path(q_refs["artifact_lock"]["path"]))
    q_native = metadata(Q / "RECEIPT-native.json")
    q_reference = metadata(Q / "RECEIPT-reference.json")
    assert q_native["outputs"] == q_reference["outputs"] == 32
    assert q_native["all_pass"] is True and q_reference["all_pass"] is True
    for name in ("SOURCE-PREPARATION.json", "SOURCE-FROZEN.json"):
        metadata(Q / name)
    metadata(H2 / "SOURCE-FROZEN.json")
    existing_h2 = metadata(H2 / "PREFIX-PREDICTIONS-FROZEN.json")
    assert existing_h2["outputs"] == len(existing_h2["records"]) == 32
    assert existing_h2["all32_predicted_before_any_new_prefix_reference"] is True
    h2_index = {(r["prefix"], r["repeat"], r["arm"]): r for r in existing_h2["records"]}
    compile_record = metadata(H2 / "COMPILE-control-wake-recovery.json")
    assert compile_record["source_sha256"] == "677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6"
    host = metadata(HOST_BUILD)
    actual = metadata(ACTUAL)
    assert host["returncode"] == 0 and host["source_file_sha256"] == "c81f3869ffac099310134d8da7080adcd07a2f02ee7c2871c91a54d92e438653"
    assert host["host_sha256"] == "d2f3f34698eeaa659d55b68d9bcea9b9e06bc4b5ae6fb5201c20993209fea291"
    assert actual["build_succeeded"] is True and actual["exact_H2_source_sha256"] == compile_record["source_sha256"]
    assert sha(ADMISSION) == "ca11b8a6c4da22296b55819760c2d5f67dcfbf9a8ed1ebd986d8efd1ea738517"
    admission = metadata(ADMISSION)
    for path in (Q / "metrics.py", H2 / "prefix_predictions.py", H2 / "canonical209/bridge.cpp"):
        refs[str(path)] = sha(path)
    libraries = {
        "native-h0": {"path": artifact["bindings"]["native_h0"], "sha256": "4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc"},
        "native-h2": {"path": compile_record["library_file"], "sha256": compile_record["library_sha256"]}}
    assert artifact["pins"][libraries["native-h0"]["path"]] == libraries["native-h0"]["sha256"]
    native_calls, host_commands, records = [], [], []
    adopted = {role: [] for role in libraries}
    cache_controls, data_pins = [], {r["path"]: r["sha256"] for r in inputs["rows"]}
    for inp in inputs["rows"]:
        prefix = inp["prefix_frames"]
        plans = {}
        for role in ("native", "actual", "reference"):
            old_path = Q / "plans" / (role + "-p" + str(prefix) + ".json")
            old = metadata(old_path)
            assert [c["name"] for c in old["cases"]] == list(ARMS[:2])
            neutral = copy.deepcopy(old["cases"][1])
            neutral["name"] = "all_neutral"
            if role == "native":
                assert neutral["event_frames"] == [prefix + cut for cut in CUTS]
                neutral["initial"][1:4] = [0., 0., .5]
                for values in neutral["event_values"]:
                    values[1:4] = [0., 0., .5]
            else:
                names = ("Fatness", "Color", "Gain") if role == "actual" else ("0", "1", "2")
                assert [e["frame"] for e in neutral["events"]] == [prefix + cut for cut in CUTS]
                for item in [neutral["parameters"], *(e["parameters"] for e in neutral["events"])]:
                    assert all(name in item for name in names)
                    item[names[0]], item[names[1]], item[names[2]] = 0., 0., .5
            plan = {"cases": copy.deepcopy(old["cases"]) + [neutral]}
            assert plan["cases"][:2] == old["cases"]
            assert [c["name"] for c in plan["cases"]] == list(ARMS)
            path = OUT / "plans" / (role + "-p" + str(prefix) + ".json")
            dump(path, plan)
            plans[role] = {"path": str(path), "sha256": sha(path)}
        n = read(plans["native"]["path"])["cases"][2]
        assert n["initial"][1:] == [0., 0., .5] and len(n["event_frames"]) == len(n["event_values"]) == 11
        assert all(values == n["initial"] for values in n["event_values"])
        assert struct.pack("<f", n["initial"][0]) == struct.pack("<f", .800000011920929)
        for repeat in ("A", "B"):
            for arm in ARMS:
                record = {"prefix": prefix, "repeat": repeat, "arm": arm,
                    "key": "p" + str(prefix) + "/" + repeat + "/" + arm + "/probe.wav", "rate": 44100, "block": 128,
                    "frames": inp["frames"], "warmup_cycles": 0, "input": {"path": inp["path"], "sha256": inp["sha256"]},
                    "plans": plans, "secondary_known_suffix_half_open": [prefix, inp["frames"]]}
                records.append(record)
                if arm in ARMS[:2]:
                    path = Q / "renders/native" / ("p" + str(prefix)) / repeat / arm / "probe.wav"
                    before = {"key": record["key"], "prefix": prefix, "repeat": repeat, "arm": arm,
                              "path": str(path), "sha256": q_native["files"][str(path)]}
                    after = h2_index[prefix, repeat, arm]
                    original_case = read(plans["native"]["path"])["cases"][ARMS.index(arm)]
                    assert after["initial"] == original_case["initial"]
                    assert after["events"] == [{"frame": frame, "values": values} for frame, values in zip(original_case["event_frames"], original_case["event_values"])]
                    adopted["native-h0"].append(before)
                    adopted["native-h2"].append({**before, "path": after["path"], "sha256": after["sha256"]})
                    ref = Q / "renders/reference" / ("p" + str(prefix)) / repeat / arm / "probe.wav"
                    cache_controls.append({"key": record["key"], "path": str(ref), "sha256": q_reference["files"][str(ref)], "required_complete_word_exact": True})
                    for item in (before, after, cache_controls[-1]):
                        data_pins[item["path"]] = item["sha256"]
            for role, binding in libraries.items():
                native_calls.append({"role": role, "prefix": prefix, "repeat": repeat, "arm": "all_neutral",
                    "library": binding, "function": "render_schedule", "fresh_process": True,
                    "input": {"path": inp["path"], "sha256": inp["sha256"]}, "count": inp["frames"],
                    "initial_normalized_Output_Fatness_Color_Gain": n["initial"], "event_count": 11,
                    "event_frames": n["event_frames"], "event_values": n["event_values"], "block": 128, "rate": 44100,
                    "output": str(OUT / "renders" / role / ("p" + str(prefix)) / repeat / "all_neutral/probe.wav"),
                    "persistent_return_buffer_before_CDLL_and_status_finite_guards_required": True})
            for role, bundle in (("actual-h2", actual["bundle"]), ("reference", artifact["bindings"]["reference_bundle"])):
                plan = plans["actual" if role == "actual-h2" else "reference"]
                command = ["/usr/bin/arch", "-arm64", host["host"], "--plugin", bundle, "--input", str(Path(inp["path"]).parent),
                    "--output", str(OUT / "renders" / role / ("p" + str(prefix)) / repeat), "--plan", plan["path"],
                    "--sample-rate", "44100", "--block-size", "128"]
                host_commands.append({"role": role, "prefix": prefix, "repeat": repeat, "command": command,
                    "fresh_process": True, "case_order": list(ARMS), "three_fresh_instances": True,
                    "new_current_host_build_receipt_sha256": sha(HOST_BUILD), "plan_sha256": plan["sha256"]})
    assert len(records) == 48 and len(native_calls) == 32 and len(host_commands) == 32
    assert len(cache_controls) == 32 and all(len(v) == 32 for v in adopted.values())
    dump(OUT / "RECORDS.json", {"records": records, "complete_outputs_per_role": 48, "A_B_pairs_per_role": 24,
        "case_order": list(ARMS), "prefix_order": list(PREFIXES), "Gain_neutral_normalized_word": 1056964608,
        "Gain_neutral_nominal_dB": 0, "unchanged_live_cuts": list(CUTS)})
    dump(OUT / "DECLARED-DATA-PINS.json", {"files": data_pins, "new_input_or_reference_created": False,
        "copied_declared_hashes_only_no_PCM_stat_read_rehash_decode": True})
    dump(OUT / "COMMANDS.json", {"native_neutral_API_calls_only_after_Root_GO": native_calls,
        "adopt_existing_native_predictions_unmodified": adopted,
        "native_inventory_lock_before_reference": "For EACH H0/H2, bind all32 adopted full outputs plus all16 new neutral full outputs =48, after all finite/shape/source/input/A_B controls.",
        "native_API_signature": "int render_schedule(int count,const float* input,float* output,const float* initial,int eventCount,const int* eventFrames,const float* eventValues,int block,double rate)",
        "public_host_commands_only_after_Root_GO": host_commands,
        "reference_first32_word_exact_cache_controls": cache_controls,
        "no_native_executor_or_large_auditor_framework_added": True})
    dump(OUT / "REFERENCES.json", {"source_metadata_files": refs,
        "current_host": {"path": host["host"], "sha256": host["host_sha256"], "source_sha256": host["source_file_sha256"], "build_receipt": str(HOST_BUILD)},
        "host_admission_draft": {"path": str(ADMISSION), "sha256": sha(ADMISSION), "Root_approval_and_live_expansion_verification_required": True},
        "host_admission_external_manifests": admission["external_manifests_to_expand_before_after_stages"],
        "actual_H2_binding": {"path": str(ACTUAL), "sha256": sha(ACTUAL)},
        "native_libraries_declared_not_opened": libraries,
        "new_host_provenance_does_not_resolve_old_Q_host_compile_provenance": True})
    dump(OUT / "SOURCE-CHECKS.json", {"status": "SOURCE_DECLARED_METADATA_CHECKS_PASS_NO_EXECUTION_AUTHORITY",
        "existing_eight_input_metadata_bindings_preserved": True,
        "all24_plans_first2_objects_and_setter_order_preserved": True,
        "same11_absolute_and_live_cut_metadata": True,
        "all_neutral_F0_C0_G0_Outputword_unchanged": True,
        "existing32_H2_initial_and_event_arrays_exactly_match_retained_plan_cases": True,
        "two32_prediction_adoptions_only16newneutral_calls_eachrole": True,
        "all48_actual_H2_outputs_have_fixed_native_inventory_coordinates": True,
        "first32_reference_word_exact_and24_A_B_pairs_locked_before_execution": True,
        "new_host_source_and_build_receipt_and_admission_draft_bound": True,
        "native_executor_and_scientific_analysis_not_run_or_added": True,
        "no_PCM_stat_read_rehash_decode_binary_read_load_or_reference_operation": True})
    files = {str(p): sha(p) for p in sorted(OUT.rglob("*")) if p.is_file()}
    dump(OUT / "SOURCE-PREPARATION.json", {"status": "THIN_SHORT_PREFIX_NEUTRAL_SOURCE_METADATA_PREPARED_NO_EXECUTION_AUTHORITY",
        "files": files, "first_two_plan_objects_and_Float32_words_unchanged": True,
        "third_case_only_Gain_held_neutral_from_Gain_only_arm_Output_unchanged": True,
        "48_outputs_each_role_16_new_neutral_predictions_each_native_role": True,
        "all48_native_H0_and_H2_inventories_before_any_new_reference": True,
        "actual_H2_all48_complete_word_parity_before_reference": True,
        "first32_reference_cache_controls_complete_word_exact_no_retry_or_1e_minus9_fallback": True,
        "all48_outputs_each_role_covered_by24_exact_A_B_pairs": True,
        "whole_original_records_primary_known_suffix_secondary_no_alignment_or_fit": True,
        "host_admission_Root_approval_runtime_and_dependency_checks_pending": True,
        "no_model_graph_threshold_ramp_fit_or_source_change": True,
        "no_prepared_import_DSP_PCM_reference_binary_load_build_Git_GO_or_device_execution": True})
    lock = dict(files)
    lock[str(OUT / "SOURCE-PREPARATION.json")] = sha(OUT / "SOURCE-PREPARATION.json")
    dump(OUT / "SOURCE-LOCK.json", {"status": "SOURCE_LOCK_FOR_ROOT_REVIEW_NOT_A_FREEZE_OR_GO", "files": lock})
    print(json.dumps({"preparation_sha256": sha(OUT / "SOURCE-PREPARATION.json"), "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
        "locked_files": len(lock), "plans": 24, "records_each_role": 48, "native_neutral_calls": 32, "host_commands": 32,
        "source_metadata_bindings": len(refs), "declared_audio_pins_not_read": len(data_pins)}, indent=2))


if __name__ == "__main__":
    main()
