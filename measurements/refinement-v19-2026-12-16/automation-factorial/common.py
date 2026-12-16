"""V19 fixed contracts and authorization; imports no scientific or DSP module."""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import platform
import struct
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
RATE = 44100
FRAMES = 639674
CHANNELS = 2
BLOCK = 128
REPEATS = ("A", "B")
ARMS = ("original", "fatness_color_held", "fatness_gain_held", "color_gain_held", "all_controls_held")
ROLES = ("native", "actual", "reference")
STAGES = ("synthetic", "native", "actual", "reference", "analyze")
TIMEOUT_SECONDS = 1200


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
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def verify(pins):
    for name, expected in pins.items():
        if sha(name) != expected:
            raise AssertionError(("hash mismatch", name))


def inventory(folder):
    return {str(p.resolve()): sha(p) for p in sorted(Path(folder).rglob("*")) if p.is_file()}


def word(value):
    return f"0x{struct.unpack('>I', struct.pack('>f', value))[0]:08x}"


def same_parameters(actual, expected):
    # Cardinality AND insertion order are relevant to this fixed setter study.
    assert list(actual) == list(expected), (list(actual), list(expected))
    assert all(word(actual[k]) == word(expected[k]) for k in expected)


def referenced(name):
    return Path(read(OUT / "REFERENCES.json")[name]["path"])


def input_path():
    return referenced("input_file")


def artifacts():
    return read(referenced("artifact_lock"))


def proposal():
    return read(OUT / "PROPOSAL.json")


def plans():
    return {role: read(OUT / f"{role}-plan.json") for role in ROLES}


def validate_plans():
    proposed = proposal()["schedule"]["arms_fixed_order"]
    ps = plans()
    for role in ROLES:
        assert [c["name"] for c in ps[role]["cases"]] == list(ARMS)
        for case, arm in zip(ps[role]["cases"], proposed):
            assert case["name"] == arm["id"]
            if role == "native":
                assert [word(x) for x in case["initial"]] == arm["initial_float32_words"]
                assert case["event_frames"] == [e["frame"] for e in arm["events"]]
                assert len(case["event_values"]) == 11
                for values, event in zip(case["event_values"], arm["events"]):
                    assert [word(x) for x in values] == event["float32_words"]
            else:
                key = "h0" if role == "actual" else "reference"
                same_parameters(case["parameters"], arm[f"{key}_initial_parameters"])
                assert len(case["events"]) == 11
                for event, original in zip(case["events"], arm["events"]):
                    assert list(event) == ["frame", "parameters"]
                    assert event["frame"] == original["frame"]
                    same_parameters(event["parameters"], original[f"{key}_parameters"])
    return ps


def callback_schedule():
    # Source-derived schedule only, not an instrumented frozen-host trace.
    frames = proposal()["schedule"]["event_frames"]
    result = []
    offset = event = 0
    while offset < FRAMES:
        applied = []
        while event < len(frames) and frames[event] == offset:
            applied.append(event + 1)
            event += 1
        end = min(offset + BLOCK, FRAMES)
        if event < len(frames):
            end = min(end, frames[event])
        assert end > offset
        result.append({"index": len(result), "begin": offset, "end": end,
                       "events_applied_before_call": applied})
        offset = end
    assert event == len(frames)
    return result


def runtime_identity():
    return {"executable": str(Path(sys.executable).resolve()),
            "version": sys.version, "machine": platform.machine(),
            "pointer_bits": struct.calcsize("P") * 8,
            "numpy_version": importlib.metadata.version("numpy"),
            "scipy_version": importlib.metadata.version("scipy")}


def check():
    lock_path = OUT / "SOURCE-INPUT-PLAN-LOCK.json"
    lock = read(lock_path)
    verify(lock["files"])
    verify(read(OUT / "REFERENCES.json")["file_pins"])
    assert {p.name for p in input_path().parent.iterdir()} == {"probe.wav"}
    artifacts = read(referenced("artifact_lock"))
    verify(artifacts["pins"])
    for bundle, files in artifacts["bundle_inventories"].items():
        assert inventory(bundle) == files, bundle
    runtime = read(referenced("python_runtime"))
    verify(runtime["files"])
    assert runtime_identity() == runtime["identity"]
    for folder, expected_files in runtime["package_file_sets"].items():
        actual = sorted(str(p.resolve()) for p in Path(folder).rglob("*")
                        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
        assert actual == expected_files, folder
    validate_plans()
    assert not sys.flags.optimize, "Run without Python -O; assertions are required."
    frozen = read(OUT / "FROZEN-BEFORE.json")
    assert frozen["source_input_plan_lock_sha256"] == sha(lock_path)
    assert frozen["records_per_role"] == 10 and frozen["shared_inputs"] == 1
    review = frozen["independent_source_review"]
    assert sha(review["path"]) == review["sha256"]
    review_data = read(review["path"])
    assert review_data["all_required_source_controls_pass"] is True
    assert review_data["source_input_plan_lock_sha256"] == sha(lock_path)
    return frozen


def receipt(stage):
    assert stage in STAGES
    return OUT / f"RECEIPT-{stage}.json"


def verify_receipt(stage, require_pass=True):
    data = read(receipt(stage))
    assert data["stage"] == stage
    assert data["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    assert data["source_input_plan_lock_sha256"] == sha(OUT / "SOURCE-INPUT-PLAN-LOCK.json")
    verify(data["files"])
    if stage in ROLES:
        assert data["outputs"] == 10
        assert inventory(OUT / "renders" / stage) == data["output_inventory"]
    if require_pass:
        assert data["all_pass"] is True, (stage, "failed controls block dependent stage")
    return data


def authorize(stage):
    assert stage in STAGES
    frozen = check()
    auth = read(OUT / f"ROOT-GO-{stage}.json")
    assert auth["stage"] == stage and auth["authorized"] is True
    assert auth["source_freeze_sha256"] == sha(OUT / "FROZEN-BEFORE.json")
    assert auth["source_input_plan_lock_sha256"] == sha(OUT / "SOURCE-INPUT-PLAN-LOCK.json")
    assert auth["independent_source_review"] == frozen["independent_source_review"]
    required = {"synthetic": [], "native": ["synthetic"],
                "actual": ["synthetic", "native"],
                "reference": ["synthetic", "native", "actual"],
                "analyze": ["synthetic", "native", "actual", "reference"]}[stage]
    assert list(auth["dependency_receipt_sha256"]) == required
    for previous in required:
        assert auth["dependency_receipt_sha256"][previous] == sha(receipt(previous))
        # This extension requires every reference control before analysis too.
        # Failed role receipts/outputs remain evidence without advancing stages.
        verify_receipt(previous, require_pass=True)
    return frozen, auth


def authorization_snapshot(stage):
    destination = OUT / f"AUTHORIZATION-{stage}.json"
    with destination.open("xb") as stream:
        stream.write((OUT / f"ROOT-GO-{stage}.json").read_bytes())
    return sha(destination)


def output(role, repeat, arm):
    assert role in ROLES and repeat in REPEATS and arm in ARMS
    return OUT / "renders" / role / repeat / arm / "probe.wav"


def source_arm(name):
    return next(a for a in proposal()["schedule"]["arms_fixed_order"] if a["id"] == name)


def receipt_header(stage, authorization_sha256):
    return {"stage": stage, "source_freeze_sha256": sha(OUT / "FROZEN-BEFORE.json"),
            "source_input_plan_lock_sha256": sha(OUT / "SOURCE-INPUT-PLAN-LOCK.json"),
            "authorization_sha256": authorization_sha256,
            "no_fit_alignment_compensation_or_audio_correction": True}
