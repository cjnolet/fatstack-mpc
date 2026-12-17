#!/usr/bin/env python3
"""Root-gated whole-V22 byte archive; no DSP, PCM decoding, Git or canonical writes."""
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import os
import stat

HERE = Path(__file__).resolve().parent
THRESHOLD = 262144
BINARY = {".wav", ".aif", ".aiff", ".caf", ".flac", ".mp3", ".m4a", ".mp4",
          ".npy", ".npz", ".f32", ".f32le", ".f32be", ".f64", ".f64le", ".f64be",
          ".pcm", ".raw", ".s16le", ".s24le", ".s32le", ".dylib", ".so", ".dll", ".exe", ".bin", ".o", ".obj",
          ".a", ".lib", ".bc", ".pyc", ".pyo", ".zip", ".tar", ".tgz", ".7z",
          ".xz", ".zst", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".ico"}
TABLE_GZ = (".csv.gz", ".tsv.gz", ".json.gz", ".jsonl.gz", ".txt.gz", ".md.gz")

def sha(data): return hashlib.sha256(data).hexdigest()
def file_sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""): h.update(block)
    return h.hexdigest()
def read(path): return json.loads(Path(path).read_text())
def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")
def under(path, root): return path == root or root in path.parents
def signature(path):
    s = path.lstat()
    return [s.st_size, s.st_mtime_ns, s.st_mode]
def walk_error(error): raise error
def listing(root):
    result = {}
    for folder, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
        for name in sorted(dirs[:]):
            path = Path(folder) / name
            result[str(path.relative_to(root))] = signature(path)
            if path.is_symlink(): dirs.remove(name)
        for name in sorted(files):
            path = Path(folder) / name
            result[str(path.relative_to(root))] = signature(path)
    return dict(sorted(result.items()))
def place(destination, relative, data, mode):
    target = destination / relative
    assert under(target.resolve(), destination) and not target.exists()
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as stream: stream.write(data)
    os.chmod(target, stat.S_IMODE(mode))
    assert file_sha(target) == sha(data)
    assert stat.S_IMODE(target.stat().st_mode) == stat.S_IMODE(mode)
    return target

def main(go_path):
    if __debug__ is False: raise RuntimeError("Optimized Python is forbidden")
    selection = read(HERE / "SELECTION.json")
    frozen = read(HERE / "SOURCE-FREEZE.json")
    assert frozen["collector_sha256"] == file_sha(__file__)
    assert frozen["selection_sha256"] == file_sha(HERE / "SELECTION.json")
    go_path = Path(go_path).resolve(); go = read(go_path)
    assert go["authorized"] is True
    assert go["collector_sha256"] == file_sha(__file__)
    assert go["selection_sha256"] == file_sha(HERE / "SELECTION.json")
    assert go["source_freeze_sha256"] == file_sha(HERE / "SOURCE-FREEZE.json")
    for key in ("all_V22_studies_and_audits_complete", "all_V22_writers_stopped",
                "final_Root_README_written", "portable_copy_authorized",
                "retained_local_full_byte_hashing_authorized"):
        assert go[key] is True, key
    review = go["independent_source_review"]
    assert file_sha(review["path"]) == review["sha256"]
    reviewed = read(review["path"])
    assert reviewed["all_required_source_controls_pass"] is True
    assert reviewed["collector_sha256"] == file_sha(__file__)
    guards = {str(p): [file_sha(p), signature(p)] for p in
              (Path(__file__), HERE/"SELECTION.json", HERE/"SOURCE-FREEZE.json", go_path, Path(review["path"]))}
    source = Path(selection["source_root"]).resolve()
    canonical = Path(selection["canonical_root"]).resolve()
    destination = Path(go["destination"]).resolve()
    assert source.is_dir() and not source.is_symlink()
    assert not under(destination, source) and not under(destination, canonical)
    assert not under(destination, HERE) and not destination.exists() and not destination.is_symlink()
    root_before = signature(source)
    before = listing(source)  # Includes root files, directories and every draft/failure.
    destination.mkdir(parents=True)
    portable, retained, directories, post_hashes, post_targets, aliases = [], [], [], {}, {}, {}
    used = {"ARCHIVE-MANIFEST.json", "RETAINED-LOCAL.json", "COLLECTION-RECEIPT.json", "COLLECTION-FAILURE.json"}
    try:
        for number, (name, sig) in enumerate(before.items(), 1):
            path = source / name; relative = Path(name)
            assert signature(path) == sig
            if path.is_symlink():
                link = os.readlink(path)
                row = dict(source=str(path), source_relative=name, kind="retained_local_symlink",
                           link_target=link, link_text_sha256=sha(os.fsencode(link)), mode=sig[2], copied=False)
                if path.is_file():
                    s = path.stat(); target_before = [s.st_size, s.st_mtime_ns, s.st_mode]
                    row.update(target_bytes=s.st_size, target_mode=s.st_mode,
                               target_sha256=file_sha(path), resolved_alias=str(path.resolve()))
                    s = path.stat(); assert [s.st_size, s.st_mtime_ns, s.st_mode] == target_before
                    post_targets[name] = target_before
                    post_hashes[name] = row["target_sha256"]
                retained.append(row)
            elif path.is_dir():
                directories.append(dict(source_relative=name, mode=sig[2]))
            elif stat.S_ISREG(sig[2]):
                precompressed = name.lower().endswith(TABLE_GZ)
                excluded = path.suffix.lower() in BINARY or (path.suffix.lower() == ".gz" and not precompressed)
                data = None if excluded else path.read_bytes()
                logical = gzip.decompress(data) if precompressed else data
                if logical is not None:
                    try: text = logical.decode("utf-8")
                    except UnicodeDecodeError: text = None
                    if text is None or "\0" in text:
                        assert not precompressed, ("Invalid scientific gzip text", name)
                        excluded = True
                if excluded:
                    digest = file_sha(path)
                    retained.append(dict(source=str(path), source_relative=name, kind="retained_local_data_binary_or_nontext",
                        bytes=sig[0], sha256=digest, mode=sig[2], resolved_alias=str(path.resolve()), copied=False))
                    post_hashes[name] = digest
                else:
                    digest = sha(data); post_hashes[name] = digest
                    whitespace = "\r" in text or "\t" in text or text.endswith("\n\n") or any(line.endswith((" ", "\t")) for line in text.splitlines())
                    force = path.suffix.lower() in {".patch", ".diff", ".log"}
                    compressed = not precompressed and (len(data) > THRESHOLD or force or whitespace)
                    stored = gzip.compress(data, compresslevel=9, mtime=0) if compressed else data
                    physical = name + ".gz" if compressed else name
                    if compressed and (physical in before or physical in used):
                        physical = name + ".source-" + digest + ".gz"
                    assert physical not in used and not physical.startswith("_collector/"), ("Archive name collision", physical)
                    used.add(physical)
                    target = place(destination, physical, stored, sig[2])
                    recovered = gzip.decompress(target.read_bytes()) if compressed else target.read_bytes()
                    assert recovered == data
                    if precompressed: assert gzip.decompress(recovered) == logical
                    row = dict(source=str(path), source_relative=name, resolved_alias=str(path.resolve()),
                        source_bytes=len(data), source_sha256=digest, source_mode=sig[2],
                        logical_bytes=len(logical), logical_sha256=sha(logical), archived_relative=physical,
                        archived_bytes=len(stored), archived_sha256=sha(stored), archived_mode=target.stat().st_mode,
                        encoding="precompressed-source-exact" if precompressed else "deterministic-gzip" if compressed else "source-bytes",
                        whitespace_sensitive=whitespace, forced_suffix=force, roundtrip_exact=True)
                    portable.append(row); aliases[name] = dict(archived_relative=physical, encoding=row["encoding"], source_sha256=digest)
            else:
                raise RuntimeError("Unsupported special source entry " + str(path))
            assert signature(path) == sig, ("Source changed while collecting", name)
            if number % 250 == 0: print(json.dumps({"enumerated": number, "portable": len(portable), "retained": len(retained)}), flush=True)
        assert listing(source) == before, "Source paths/modes/signatures changed; partial archive retained"
        for name, digest in post_hashes.items(): assert file_sha(source / name) == digest, ("Post-source hash", name)
        for name, expected in post_targets.items():
            s = (source/name).stat(); assert [s.st_size, s.st_mtime_ns, s.st_mode] == expected
        assert listing(source) == before, "Source changed during final hashes"
        assert signature(source) == root_before, "Source root mode/signature changed"
        for name in ("collect.py", "SELECTION.json", "SOURCE-FREEZE.json"):
            p = HERE / name
            place(destination, "_collector/" + name, p.read_bytes(), p.stat().st_mode)
        place(destination, "_collector/ROOT-GO.json", go_path.read_bytes(), go_path.stat().st_mode)
        review_path = Path(review["path"])
        place(destination, "_collector/INDEPENDENT-SOURCE-REVIEW.json", review_path.read_bytes(), review_path.stat().st_mode)
        for path, expected in guards.items(): assert [file_sha(path), signature(Path(path))] == expected, ("Collector control changed", path)
        assert file_sha(__file__) == frozen["collector_sha256"]
        assert file_sha(HERE / "SELECTION.json") == frozen["selection_sha256"]
        dump(destination / "ARCHIVE-MANIFEST.json", dict(source_root=str(source), scope="ENTIRE_V22_WITHOUT_SUCCESS_FILTER",
            collector_sha256=file_sha(__file__), selection_sha256=file_sha(HERE/"SELECTION.json"), source_freeze_sha256=file_sha(HERE/"SOURCE-FREEZE.json"),
            Root_GO_sha256=file_sha(go_path), compression_threshold_bytes=THRESHOLD, portable=portable,
            path_aliases=aliases, source_directories=directories, source_root_mode=root_before[2], complete_source_listing=before,
            all_portable_logical_physical_hashes_modes_and_roundtrips_verified=True, all_source_posthashes_and_modes_verified=True))
        dump(destination / "RETAINED-LOCAL.json", dict(source_root=str(source), files=retained,
            full_file_hashes_not_PCM_decodes=True, no_retained_payload_copied=True, symlink_directories_not_followed=True))
        dump(destination / "COLLECTION-RECEIPT.json", dict(all_pass=True, portable_files=len(portable), retained_local_entries=len(retained),
            manifest_sha256=file_sha(destination/"ARCHIVE-MANIFEST.json"), retained_inventory_sha256=file_sha(destination/"RETAINED-LOCAL.json"),
            no_Git_canonical_build_DSP_reference_or_device_action=True))
    except BaseException as error:
        failure = destination / "COLLECTION-FAILURE.json"
        if not failure.exists(): dump(failure, dict(error=repr(error), completed_portable=portable, completed_retained=retained, partial_archive_preserved=True))
        raise

if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--go", required=True)
    main(parser.parse_args().go)
