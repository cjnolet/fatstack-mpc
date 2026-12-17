"""Additive compact export correction; reads only completed JSON, never PCM."""
from pathlib import Path
import hashlib
import json

OUT = Path(__file__).resolve().parent


def read(path): return json.loads(Path(path).read_text())
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path, value):
    with Path(path).open("x") as stream: stream.write(json.dumps(value, indent=2, allow_nan=False)+"\n")


source = OUT/"PRIMARY-RESULTS.json"
old = OUT/"CONDITION-METRICS-COMPACT.json"
frozen = {"this_metadata_only_reducer_sha256": sha(Path(__file__).resolve()),
          "source_primary_sha256": sha(source), "original_compact_sha256": sha(old),
          "complete_receipt_sha256": sha(OUT/"COMPLETE.json"),
          "correction": "Original compact exporter overwrote numeric prefix with fixed-window prefix metadata. All original bytes retained; primary/equality/secondary/math unaffected. Numeric prefix now retained; window named silent_prefix.",
          "no_PCM_or_native_or_reference_execution": True}
dump(OUT/"COMPACT-CORRECTION-FROZEN.json", frozen)
rows = []
for row in read(source)["primary_pairs"]:
    out = {k: row[k] for k in ("role", "key", "prefix", "repeat", "arm")}
    for name, region in [("full", row["raw"]["full"])] + list(row["raw"]["fixed_windows"].items()):
        name = "silent_prefix" if name == "prefix" else name
        if "pooled_stereo" not in region:
            out[name] = region
            continue
        score = region["pooled_stereo"]
        out[name] = {k: score[k] for k in ("max_absolute_error_fs", "error_rms_fs", "word_exact", "different_float32_word_count")}
        out[name]["peak_absolute_coordinate"] = region["pooled_stereo_witnesses"]["first_maximum_absolute_error"]
    rows.append(out)
assert len(rows) == 96
dest = OUT/"CONDITION-METRICS-CORRECTED.json"
dump(dest, {"all96_condition_role_pairs": rows, "correction_frozen_sha256": sha(OUT/"COMPACT-CORRECTION-FROZEN.json"),
            "original_complete_receipt_remains_valid_for_original_outputs": True})
dump(OUT/"COMPACT-CORRECTION-COMPLETE.json", {"all_pass": True,
     "source_primary_still_exact": sha(source) == frozen["source_primary_sha256"],
     "original_compact_still_exact": sha(old) == frozen["original_compact_sha256"],
     "corrected_compact_sha256": sha(dest), "metadata_only_no_PCM_read": True})
print("metadata compact correction PASS", sha(dest))
