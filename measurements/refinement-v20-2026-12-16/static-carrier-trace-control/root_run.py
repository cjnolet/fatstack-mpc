#!/usr/bin/env python3
"""Prepared for Root review; executing authorizes only the fixed static trace.

Root must review and explicitly authorize this exact file before invocation.
Use pinned Python -B. The outer tool timeout must exceed the intended complete
run; yielding the tool does not require terminating the process. Each child
stage is bounded to 7200 seconds and every failure stops without retry.
"""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

OUT = Path(__file__).resolve().parent
PROBE = OUT.parent / "static-carrier-trace"
REVIEW = OUT.parent / "static-carrier-trace-review/SOURCE-REVIEW.json"
CANONICAL = Path("/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK")
PYTHON = "/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python"
HEAD = "3eb5d09601d5eebfab872996935c2fed640585ee"
PREPARATION_SHA = "3fd25e564accaea02eeba799e2e6e3fb258a24e09659d33d4f67b2da81cd8770"
LOCK_SHA = "b1dcece4f8364421a7560828976e8a9b8d7e930ac44f5a414a741914679c4321"
REVIEW_SHA = "91c69c2fb06f23dbccfff97c1277a05141b48d10de81ddc07a3ab8350669e5a2"
STAGES = ("build", "render", "compare")
HISTORIES = ("cold", "silent-first")
STAGE_TIMEOUT_SECONDS = 7200


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for data in iter(lambda: stream.read(1 << 20), b""):
            h.update(data)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def dump(path, value):
    encoded = json.dumps(value, indent=2, allow_nan=False) + "\n"
    with Path(path).open("x") as stream:
        stream.write(encoded)


def static_guard(driver_sha):
    assert str(Path(sys.executable).resolve()) == str(Path(PYTHON).resolve())
    assert not sys.flags.optimize and sys.dont_write_bytecode
    assert sha(Path(__file__)) == driver_sha
    assert sha(PROBE / "SOURCE-PREPARATION.json") == PREPARATION_SHA
    assert sha(PROBE / "SOURCE-LOCK.json") == LOCK_SHA
    assert sha(REVIEW) == REVIEW_SHA
    lock = read(PROBE / "SOURCE-LOCK.json")
    assert lock["Root_supplied_current_HEAD"] == HEAD
    for path, expected in lock["files"].items():
        assert sha(path) == expected, path
    review = read(REVIEW)
    assert review["all_required_source_controls_pass"] is True
    assert review["source_lock_sha256"] == LOCK_SHA
    assert review["zero_state_source_argument_accepted"] is True
    observed = subprocess.check_output(["/usr/bin/git", "-C", str(CANONICAL), "rev-parse", "HEAD"], timeout=60)
    assert observed.decode().strip() == HEAD


def assert_clean_outputs():
    paths = [PROBE / name for name in (
        "FROZEN-BEFORE.json", "ROOT-SOURCE-GO.json", "COMPILE-cold.json", "COMPILE-silent-first.json",
        "build", "renders", "attempts", "comparison", "RECEIPT-render.json", "RENDER-FAILURE.json")]
    for stage in STAGES:
        paths += [PROBE / (prefix + stage + ".json") for prefix in ("ROOT-GO-", "AUTHORIZATION-", "RUNTIME-")]
        paths += [OUT / ("EXECUTION-" + stage + suffix) for suffix in (".log", ".json")]
    paths += [OUT / name for name in ("RUN-RECEIPT.json", "RUN-FAILURE.json")]
    for path in paths:
        assert not path.exists() and not path.is_symlink(), ("Preexisting output; no overwrite or retry", str(path))


def runtime_receipt(stage, frozen_sha):
    path = PROBE / ("RUNTIME-" + stage + ".json")
    value = read(path)
    assert value["stage"] == stage and value["source_freeze_sha256"] == frozen_sha
    assert value["all_pass"] is True and value["call_error"] is None and value["runtime_error"] is None
    assert value["before"] == value["after"]
    return sha(path)


def admitted_render_receipt(common, frozen_sha):
    path = PROBE / "RECEIPT-render.json"
    result = read(path)
    common.verify(result["files"])
    assert result["source_freeze_sha256"] == frozen_sha
    assert len(result["rows"]) == 40 and result["ON_records"] == result["OFF_records"] == 20
    for field in ("all20_ON_fullrecord_cache_words_exact", "all20_OFF_fullrecord_cache_words_exact",
                  "all20_ON_OFF_fullaudio_word_exact", "all_instrumentation_controls_pass", "all_pass"):
        assert result[field] is True, field
    return sha(path)


def main():
    driver_sha = sha(Path(__file__))
    static_guard(driver_sha)
    assert_clean_outputs()
    review_binding = {"path": str(REVIEW), "sha256": REVIEW_SHA}
    dump(PROBE / "FROZEN-BEFORE.json", {
        "source_lock_sha256": LOCK_SHA,
        "canonical_head": HEAD,
        "independent_source_review": review_binding,
        "source_preparation_sha256": PREPARATION_SHA,
        "Root_reviewed_execution_driver": {"path": str(Path(__file__).resolve()), "sha256": driver_sha},
        "scope": "Fixed admitted static C25 owned trace only; no reference acquisition, candidate, production or device change."})
    frozen_sha = sha(PROBE / "FROZEN-BEFORE.json")
    # Metadata/runtime functions only. Numerical imports remain inside the
    # unchanged, separately gated stage scripts and fresh worker processes.
    sys.path.insert(0, str(PROBE))
    import common as c

    def guard():
        static_guard(driver_sha)
        assert sha(PROBE / "FROZEN-BEFORE.json") == frozen_sha
        c.source_check()
        return c.runtime_check()

    completed = []
    stage = "after-freeze"
    try:
        guard()
        for stage in STAGES:
            before = guard()
            authorization = {
                "stage": stage, "authorized": True,
                "source_freeze_sha256": frozen_sha,
                "source_lock_sha256": LOCK_SHA,
                "independent_source_review": review_binding,
                "scope": "Unchanged admitted static trace " + stage + " only; no new reference or DSP candidate."}
            if stage in ("render", "compare"):
                for history in HISTORIES:
                    value = c.model_lock(history)
                    assert value["error"] is None
                authorization["compile_receipt_sha256"] = {
                    h: sha(c.compile_receipt(h)) for h in HISTORIES}
                authorization["build_runtime_receipt_sha256"] = runtime_receipt("build", frozen_sha)
            if stage == "compare":
                authorization["render_receipt_sha256"] = admitted_render_receipt(c, frozen_sha)
                authorization["render_runtime_receipt_sha256"] = runtime_receipt("render", frozen_sha)
            dump(PROBE / ("ROOT-GO-" + stage + ".json"), authorization)
            c.go(stage, snapshot=False)
            command = [PYTHON, "-B", str(PROBE / "run.py"), stage]
            log = OUT / ("EXECUTION-" + stage + ".log")
            code = None
            error = post_error = None
            try:
                with log.open("x") as stream:
                    code = subprocess.run(command, cwd=PROBE, stdout=stream, stderr=subprocess.STDOUT,
                                          timeout=STAGE_TIMEOUT_SECONDS, check=False).returncode
            except BaseException as caught:
                error = repr(caught)
            finally:
                after = None
                try:
                    after = guard()
                    assert after == before
                except BaseException as caught:
                    post_error = repr(caught)
                dump(OUT / ("EXECUTION-" + stage + ".json"), {
                    "stage": stage, "command": command, "returncode": code,
                    "call_error": error, "post_guard_error": post_error,
                    "source_freeze_sha256": frozen_sha,
                    "stage_timeout_seconds": STAGE_TIMEOUT_SECONDS,
                    "log_sha256": sha(log) if log.exists() else None,
                    "partial_outputs_retained_no_retry": True})
            assert code == 0 and error is None and post_error is None, (stage, code, error, post_error)
            runtime_receipt(stage, frozen_sha)
            if stage == "build":
                for history in HISTORIES:
                    assert c.model_lock(history)["error"] is None
            if stage == "render":
                admitted_render_receipt(c, frozen_sha)
            completed.append(stage)
            print(stage + " completed; next stage remains conditional.", flush=True)
        guard()
        dump(OUT / "RUN-RECEIPT.json", {
            "source_freeze_sha256": frozen_sha, "source_lock_sha256": LOCK_SHA,
            "independent_source_review": review_binding, "execution_driver_sha256": driver_sha,
            "completed_stages": completed,
            "compile_receipt_sha256": {h: sha(c.compile_receipt(h)) for h in HISTORIES},
            "stage_runtime_receipt_sha256": {s: sha(PROBE / ("RUNTIME-" + s + ".json")) for s in STAGES},
            "render_receipt_sha256": sha(PROBE / "RECEIPT-render.json"),
            "comparison_json_sha256": sha(PROBE / "comparison/COMPARISONS.json"),
            "no_reference_acquisition_candidate_production_Git_write_or_device_action": True})
        print(json.dumps({"completed_stages": completed, "run_receipt_sha256": sha(OUT / "RUN-RECEIPT.json")}, indent=2), flush=True)
    except BaseException as caught:
        dump(OUT / "RUN-FAILURE.json", {
            "stage": stage, "completed_stages": completed, "error": repr(caught),
            "source_freeze_sha256": frozen_sha, "execution_driver_sha256": driver_sha,
            "all_partial_outputs_preserved_no_retry": True})
        raise


if __name__ == "__main__":
    main()
