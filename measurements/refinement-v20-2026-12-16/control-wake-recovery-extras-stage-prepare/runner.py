"""Strict original harness adapter. Root extras GO required before build or run."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
EXTRAS = OUT.parent / "control-wake-recovery-extras"


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False)+"\n")


def source_check():
    for path, digest in read(OUT / "SOURCE-LOCK.json")["files"].items():
        assert sha(path) == digest, path
    for item in read(OUT / "REFERENCES.json").values():
        assert sha(item["path"]) == item["sha256"], item["path"]
    tools = read(read(OUT / "REFERENCES.json")["toolchain_metadata"]["path"])["files"]
    for path, digest in tools.items():
        assert sha(path) == digest, path


def authorize(path, operation):
    assert not sys.flags.optimize
    assert Path(path).resolve().parent == EXTRAS.resolve()
    go = read(path)
    action, core, suite = operation.split(":")
    assert action in ("build", "run") and core in ("h0", "h2") and suite in ("baseline", "edge-and-own-wake")
    assert go["stage"] == action+"-stage-guards" and go["authorized"] is True
    assert go["source_freeze_sha256"] == sha(EXTRAS / "SOURCE-FROZEN.json")
    assert go["stage_adapter_source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
    assert operation in go["stage_adapter_allowed"]
    source_check()
    return action, core, suite, go


def fixtures_check():
    item = read(OUT / "REFERENCES.json")["declared_fixture_metadata"]
    assert sha(item["path"]) == item["sha256"]
    rows = read(item["path"])
    assert len(rows) == 32
    for row in rows:
        assert sha(row["input"]) == row["input_sha256"], row["input"]
        assert sha(row["reference"]) == row["reference_sha256"], row["reference"]
    return {"cases": 32, "all64_original_declared_WAV_hashes_exact": True,
            "metadata_sha256": item["sha256"]}


def main(go_path, operation):
    action, core, suite, auth = authorize(go_path, operation)
    key = core+":"+suite
    plan = read(OUT / "BUILD-COMMANDS.json")
    row = plan["generated"][key]
    folder = Path(row["output_directory"])
    executable = folder / "check"
    receipt = folder / ("COMPILE.json" if action == "build" else "RUN.json")
    assert not receipt.exists(), "No retry/overwrite; preserve the original attempt."
    if action == "build":
        folder.mkdir(parents=True, exist_ok=False)
    else:
        compiled = read(folder / "COMPILE.json")
        assert compiled["returncode"] == 0 and compiled["call_error"] is None and compiled["post_source_controls_pass"] is True
        assert compiled["source_lock_sha256"] == sha(OUT / "SOURCE-LOCK.json")
        assert compiled["extras_source_freeze_sha256"] == auth["source_freeze_sha256"]
        assert compiled["command"] == plan["commands"][key]
        assert compiled["executable_sha256"] == sha(executable)
        assert compiled["harness_sha256"] == sha(row["harness"]) == row["harness_sha256"]
    command = plan["commands"][key] if action == "build" else [str(executable)]
    status = None; error = None; post_error = None; fixture_before = fixture_after = None
    try:
        if action == "build":
            with (folder / "compile.log").open("x") as stream:
                result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=1200)
        else:
            fixture_before = fixtures_check()
            environment = os.environ.copy()
            environment["ASAN_OPTIONS"] = "detect_leaks=0:halt_on_error=1:abort_on_error=1"
            environment["UBSAN_OPTIONS"] = "halt_on_error=1:print_stacktrace=1"
            with (folder / "stdout.log").open("x") as stdout, (folder / "stderr.log").open("x") as stderr:
                result = subprocess.run(command, stdout=stdout, stderr=stderr, timeout=1200, env=environment)
        status = result.returncode
    except BaseException as exception:
        error = repr(exception)
    finally:
        try:
            source_check()
            if action == "run":
                fixture_after = fixtures_check()
                assert fixture_before == fixture_after
        except BaseException as exception:
            post_error = repr(exception)
        retained = {str(p): sha(p) for p in sorted(folder.iterdir()) if p.is_file() and p != executable}
        dump(receipt, {"operation": operation, "command": command, "returncode": status, "call_error": error,
            "post_error": post_error, "post_source_controls_pass": post_error is None,
            "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"), "extras_source_freeze_sha256": auth["source_freeze_sha256"],
            "Root_GO_path": str(Path(go_path).resolve()), "Root_GO_sha256": sha(go_path),
            "harness_sha256": sha(row["harness"]), "core_source_sha256": sha(row["core_source"]),
            "executable_sha256": sha(executable) if executable.exists() else None,
            "fixture_before": fixture_before, "fixture_after": fixture_after, "retained_files": retained,
            "no_retry_or_assertion_change": True})
    assert status == 0 and error is None and post_error is None, "Failure retained; no assertion/source correction or automatic retry."
    if action == "run":
        report = read(folder / "stdout.log")
        assert report["status"] == "PASS"
        extras = {}
        for line in (folder / "stderr.log").read_text().splitlines():
            if line.startswith("EDGE_JSON "):
                assert "edge" not in extras; extras["edge"] = json.loads(line[10:])
            elif line.startswith("WAKE_JSON "):
                assert "own_wake_and_fixtures" not in extras; extras["own_wake_and_fixtures"] = json.loads(line[10:])
            elif line:
                raise AssertionError("Unexpected sanitizer stderr retained: "+line)
        if suite == "baseline":
            assert not extras
        else:
            assert set(extras) == {"edge", "own_wake_and_fixtures"}
            edge, wake = extras["edge"], extras["own_wake_and_fixtures"]
            assert edge["status"] == wake["status"] == "PASS"
            assert edge["rate_io_cases"] == 44 and edge["zero_frame_null_buffer_calls"] == 484
            assert wake["own_wake_cases"] == 9 and wake["first_wake_sample_checks"] == 18 and wake["idle_contract_checks"] == 35
            assert wake["frozen_public_fixture_cases"] == 32
        dump(folder / "REPORT.json", {"operation": operation, "source_lock_sha256": sha(OUT / "SOURCE-LOCK.json"),
            "run_receipt_sha256": sha(receipt), "report": report, **extras,
            "original_assertions_and_declared_fixture_tolerances_unchanged": True,
            "no_production_promotion_or_reference_identity_claim": True})
    print(operation, "receipt retained", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--go", type=Path, required=True)
    parser.add_argument("--operation", required=True)
    args = parser.parse_args(); main(args.go, args.operation)
