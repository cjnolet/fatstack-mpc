"""Snapshot authorized tracked sources and predeclare audio controls; no DSP."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

OUT = Path(__file__).resolve().parent
PROJECT = OUT / "project"
CANONICAL = Path("/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK")
SDK = OUT.parents[2].parent / "mpc-plugin-builder-sdk"
H2 = OUT.parent / "control-wake-recovery/control-wake-recovery/model.cpp"
UI21 = "measurements/refinement-v9-2026-12-15/gain-ui21/project"
STAGING = OUT.parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def git(*args):
    return subprocess.check_output(["/usr/bin/git", "-C", str(CANONICAL), *args])


def tracked_copy(prefixes, destination, trim=None):
    names = [n.decode() for n in git("ls-files", "-z", "--", *prefixes).split(b"\0") if n]
    rows = {}
    for name in names:
        source = CANONICAL / name
        assert source.is_file() and not source.is_symlink()
        relative = Path(name).relative_to(trim) if trim is not None else Path(name)
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        assert not target.exists()
        shutil.copy2(source, target)
        assert sha(source) == sha(target)
        rows[str(relative)] = {"canonical_path": str(source), "sha256": sha(source), "bytes": source.stat().st_size,
                              "mode": "100755" if source.stat().st_mode & 0o111 else "100644"}
    return rows


def main():
    assert git("rev-parse", "HEAD").decode().strip() == "3eb5d09601d5eebfab872996935c2fed640585ee"
    assert not PROJECT.exists()
    files = tracked_copy(["mpc-skin", "plugins/Fatstack", "desktop", "docs/BUILD.md", "docs/USER_GUIDE.md", "LICENSE", ".gitignore"], PROJECT)
    assert sha(PROJECT / "plugins/Fatstack/src/Fatstack.cpp") == "094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b"
    assert sha(H2) == "677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6"
    controls = {}
    for name in ("meter-wake-current-new-core", "pre-popup-new-core", "legacy-v0213"):
        prefix = UI21 + "/baselines/" + name
        destination = OUT / "baselines" / (name + "-h0" if name != "legacy-v0213" else name)
        controls[str(destination)] = tracked_copy([prefix], destination, prefix)
        assert controls[str(destination)]
        if name != "legacy-v0213":
            source = (destination / "src/Fatstack.cpp").read_text()
            assert 'floatParam("gain", "Gain", -36, 36, 0, "dB", 1)' in source
            assert "core.setNormalised(3, gain);" in source
            assert "gain = getNormalised(3);" in source
            h2_control = OUT / "baselines" / (name + "-h2")
            shutil.copytree(destination, h2_control)
    full = OUT / "baselines/full-ui21-h0"
    full_sources = {}
    for relative, row in files.items():
        prefix = "mpc-skin/plugins/Fatstack/"
        if relative.startswith(prefix):
            rest = relative[len(prefix):]
            target = full / rest
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PROJECT / relative, target)
            full_sources[rest] = row
    controls[str(full)] = full_sources
    legacy = STAGING / "measurements/refinement-v8-2026-12-15/ui20-integration/project/baselines/legacy-binaries"
    legacy_rows = {}
    for version in ("0.2.3", "0.2.4", "0.2.10", "0.2.13", "0.2.15", "0.2.16"):
        name = "fatstack-v" + version + ".dylib"
        source, target = legacy / name, OUT / "baselines/legacy-binaries" / name
        assert source.is_file()
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        legacy_rows[name] = {"source": str(source), "sha256": sha(source), "copied_sha256": sha(target)}
    skills = [SDK / ".agents/skills/mpc-plugin-build/SKILL.md", SDK / ".agents/skills/mpc-plugin-test/SKILL.md"]
    dump(OUT / "ORIGINS-BEFORE.json", {"canonical_head": "3eb5d09601d5eebfab872996935c2fed640585ee",
        "project_files": files, "baseline_sources": controls, "legacy_binaries": legacy_rows,
        "H2_source": {"path": str(H2), "sha256": sha(H2)},
        "SDK": str(SDK), "SDK_AGENTS_sha256": sha(SDK / "AGENTS.md"),
        "skills_used": [{"path": str(p), "sha256": sha(p)} for p in skills],
        "predeclared_controls": "Freeze H0 and mechanically synchronized H2 old-wrapper controls before candidate audio; H2-vs-H0 expected-change diagnostic, same-H2-core exact wrapper gate. Preserve all assertions.",
        "before_any_raw_substitution_generated_core_change_build_or_audio": True,
        "only_read_only_Git_used": True, "no_canonical_or_device_mutation": True})
    print(json.dumps({"project_tracked_files_copied": len(files), "controls": len(controls), "origins_sha256": sha(OUT / "ORIGINS-BEFORE.json")}, indent=2))


if __name__ == "__main__":
    main()
