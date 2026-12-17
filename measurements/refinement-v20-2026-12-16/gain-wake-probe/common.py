"""V20 source/metadata contracts. No NumPy, DSP or PCM import."""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import platform
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
RATE, BLOCK, CHANNELS = 44100, 128, 2
OLD_PREFIX, OLD_FRAMES, SUFFIX = 353024, 639674, 286650
PREFIXES = (0, 256, 8192, 32768, 44032, 44288, 65536, 353024)
ARMS = ("original", "fatness_color_held")
REPEATS = ("A", "B")
ROLES = ("native", "actual", "reference")
STAGES = ("synthetic", "inputs", "native", "actual", "reference", "analyze")
DEPENDENCIES = {s: list(STAGES[:i]) for i, s in enumerate(STAGES)}
TIMEOUT_SECONDS = 1200


def read(path): return json.loads(Path(path).read_text())
def sha(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""): result.update(block)
    return result.hexdigest()
def dump(path, value):
    encoded = json.dumps(value, indent=2, allow_nan=False) + "\n"
    with Path(path).open("x") as stream: stream.write(encoded)
def verify(pins):
    for name, expected in pins.items(): assert sha(name) == expected, name
def inventory(folder):
    return {str(p.resolve()): sha(p) for p in sorted(Path(folder).rglob("*")) if p.is_file()}
def word(value): return f"0x{struct.unpack('>I', struct.pack('>f', value))[0]:08x}"
def frames(prefix):
    assert prefix in PREFIXES
    return prefix + SUFFIX
def label(prefix):
    assert prefix in PREFIXES
    return "p" + str(prefix)
def references(): return read(OUT / "REFERENCES.json")
def original_input(): return Path(references()["input_file"]["path"])
def input_path(prefix): return OUT / "inputs" / label(prefix) / "probe.wav"
def plan_path(role, prefix):
    assert role in ROLES
    return OUT / "plans" / (role + "-" + label(prefix) + ".json")
def plans(role, prefix): return read(plan_path(role, prefix))["cases"]
def output(role, prefix, repeat, arm):
    assert role in ROLES and repeat in REPEATS and arm in ARMS
    return OUT / "renders" / role / label(prefix) / repeat / arm / "probe.wav"
def old_cache(role, repeat, arm): return references()["old_caches"][role][repeat][arm]
def artifacts(): return read(references()["artifact_lock"]["path"])
def same_parameters(actual, expected):
    assert list(actual) == list(expected)
    assert all(word(actual[k]) == word(expected[k]) for k in expected)


def validate_plans():
    refs = references()
    for role in ROLES:
        item = refs["old_plans"][role]
        assert sha(item["path"]) == item["sha256"]
        old = read(item["path"])["cases"][:2]
        assert [x["name"] for x in old] == list(ARMS)
        for prefix in PREFIXES:
            cases = plans(role, prefix)
            assert [x["name"] for x in cases] == list(ARMS)
            for new, original in zip(cases, old):
                expected = json.loads(json.dumps(original))
                if role == "native":
                    expected["event_frames"] = [x - OLD_PREFIX + prefix for x in expected["event_frames"]]
                else:
                    for event in expected["events"]: event["frame"] += prefix - OLD_PREFIX
                # Exact JSON object order and scalar spellings are retained by preparation.
                assert json.dumps(new) == json.dumps(expected)
                cuts = new["event_frames"] if role == "native" else [e["frame"] for e in new["events"]]
                assert len(cuts) == 11 and cuts == sorted(set(cuts)) and 0 < cuts[0] < cuts[-1] < frames(prefix)
    return True


def arm_context(prefix, arm):
    case = next(x for x in plans("native", prefix) if x["name"] == arm)
    return {"native_initial_values": case["initial"], "events": [
        {"frame": frame, "native_values": values}
        for frame, values in zip(case["event_frames"], case["event_values"])]}


def callback_schedule(prefix):
    cuts = plans("native", prefix)[0]["event_frames"]
    offset = event = 0
    result = []
    while offset < frames(prefix):
        applied = []
        while event < len(cuts) and cuts[event] == offset:
            applied.append(event + 1); event += 1
        end = min(offset + BLOCK, frames(prefix))
        if event < len(cuts): end = min(end, cuts[event])
        assert end > offset
        result.append({"begin": offset, "end": end, "events_applied_before_call": applied})
        offset = end
    assert event == 11
    return result


def runtime_identity():
    return {"executable": str(Path(sys.executable).resolve()), "version": sys.version,
            "machine": platform.machine(), "pointer_bits": struct.calcsize("P") * 8,
            "numpy_version": importlib.metadata.version("numpy"),
            "scipy_version": importlib.metadata.version("scipy")}


def python_check():
    item = references()["python_runtime"]; assert sha(item["path"]) == item["sha256"]
    runtime = read(item["path"]); verify(runtime["files"])
    assert runtime_identity() == runtime["identity"] and not sys.flags.optimize
    for folder, expected in runtime["package_file_sets"].items():
        actual = sorted(str(p.resolve()) for p in Path(folder).rglob("*")
                        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
        assert actual == expected, folder


def source_check():
    frozen = read(OUT / "SOURCE-FROZEN.json"); verify(frozen["files"])
    validate_plans(); python_check()
    assert frozen["outputs_per_role"] == 32 and frozen["input_count"] == 8
    assert frozen["independent_source_review_passed"] is True
    return frozen


def artifact_check():
    item = references()["artifact_lock"]; assert sha(item["path"]) == item["sha256"]
    lock = artifacts(); verify(lock["pins"])
    for bundle, pins in lock["bundle_inventories"].items(): assert inventory(bundle) == pins


def receipt(stage): return OUT / ("RECEIPT-" + stage + ".json")
def verify_receipt(stage):
    value = read(receipt(stage)); verify(value["files"])
    assert value["stage"] == stage and value["source_freeze_sha256"] == sha(OUT / "SOURCE-FROZEN.json")
    assert value["all_pass"] is True
    if stage in ROLES:
        assert value["outputs"] == 32 and inventory(OUT / "renders" / stage) == value["output_inventory"]
    if stage == "inputs":
        assert inventory(OUT / "inputs") == value["input_inventory"]
        for prefix in PREFIXES:
            assert {p.name for p in input_path(prefix).parent.iterdir()} == {"probe.wav"}
    return value
def authorize(stage):
    assert stage in STAGES
    frozen = source_check(); auth = read(OUT / ("ROOT-GO-" + stage + ".json"))
    assert auth["stage"] == stage and auth["authorized"] is True
    assert auth["source_freeze_sha256"] == sha(OUT / "SOURCE-FROZEN.json")
    assert auth["independent_source_review"] == frozen["independent_source_review"]
    assert list(auth["dependency_receipt_sha256"]) == DEPENDENCIES[stage]
    for previous in DEPENDENCIES[stage]:
        assert auth["dependency_receipt_sha256"][previous] == sha(receipt(previous))
        verify_receipt(previous)
    return auth
def snapshot(stage):
    destination = OUT / ("AUTHORIZATION-" + stage + ".json")
    with destination.open("xb") as stream: stream.write((OUT / ("ROOT-GO-" + stage + ".json")).read_bytes())
    return sha(destination)
def write_receipt(stage, auth_sha, passed, files, **extra):
    source_check()
    dump(receipt(stage), {"stage": stage, "source_freeze_sha256": sha(OUT / "SOURCE-FROZEN.json"),
        "authorization_sha256": auth_sha, "all_pass": bool(passed), "files": files, **extra})


def freeze():
    assert not (OUT / "SOURCE-FROZEN.json").exists() and not (OUT / "inputs").exists() and not (OUT / "renders").exists()
    prepared = read(OUT / "SOURCE-PREPARATION.json"); verify(prepared["files"])
    auth = read(OUT / "ROOT-SOURCE-GO.json")
    assert auth["source_preparation_sha256"] == sha(OUT / "SOURCE-PREPARATION.json")
    assert auth["freeze_only_no_inputs_numerics_DSP_host"] is True and auth["independent_source_review_passed"] is True
    review = auth["independent_source_review"]; assert sha(review["path"]) == review["sha256"]
    files = dict(prepared["files"])
    files[str(OUT / "SOURCE-PREPARATION.json")] = sha(OUT / "SOURCE-PREPARATION.json")
    files[str(OUT / "ROOT-SOURCE-GO.json")] = sha(OUT / "ROOT-SOURCE-GO.json")
    files[review["path"]] = review["sha256"]
    for item in references()["metadata_files"]:
        assert Path(item["path"]).suffix == ".json" and sha(item["path"]) == item["sha256"]
        files[item["path"]] = item["sha256"]
    validate_plans(); python_check()
    dump(OUT / "SOURCE-FROZEN.json", {"files": files, "outputs_per_role": 32, "input_count": 8,
        "independent_source_review": review, "independent_source_review_passed": True,
        "Root_source_GO_sha256": sha(OUT / "ROOT-SOURCE-GO.json"),
        "no_inputs_numerical_model_or_host_authorized": True})


if __name__ == "__main__":
    assert sys.argv[1:] == ["freeze"]
    freeze()
