#!/usr/bin/env python3
"""Rerender a rebuilt candidate against a saved, repeatability-tested matrix."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-index", type=Path, required=True)
    parser.add_argument("--host", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent = args.prior_index.resolve().parent
    previous = json.loads(args.prior_index.read_text())
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if (output / "run-index.json").exists():
        parser.error("choose a fresh output directory")
    replacements, jobs = {}, []
    for run in previous["runs"]:
        if run["kind"] not in ("grid", "matrix"):
            continue
        old = (parent / run["candidate"]).resolve()
        destination = output / "renders" / run["name"]
        # JUCE's recursive directory creation can race across host processes.
        destination.mkdir(parents=True, exist_ok=True)
        replacements[str(old)] = str(destination)
        cases = [{"name": p.name, "parameters": json.loads((p / "manifest.json").read_text())["normalized_parameters"]}
                 for p in sorted(old.iterdir()) if p.is_dir()]
        plan = output / (run["name"] + "-plan.json")
        plan.write_text(json.dumps({"cases": cases}, indent=2) + "\n")
        jobs.append((run, destination, plan))

    def execute(job):
        run, destination, plan = job
        command = [str(args.host.resolve()), "--plugin", str(args.candidate.resolve()),
                   "--input", str(parent / f"input-{run['sample_rate']}"), "--output", str(destination),
                   "--plan", str(plan), "--sample-rate", str(run["sample_rate"]), "--block-size", str(run["block_size"])]
        with (output / (run["name"] + ".log")).open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        return run["name"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        for future in as_completed([pool.submit(execute, job) for job in jobs]):
            print("Rendered", future.result(), flush=True)
    runs = []
    for old in previous["runs"]:
        run = dict(old)
        for key in ("reference", "candidate"):
            absolute = str((parent / run[key]).resolve())
            run[key] = replacements.get(absolute, absolute)
        runs.append(run)
    index = dict(previous)
    index.update(prior_index=str(args.prior_index.resolve()), candidate_plugin=str(args.candidate.resolve()),
                 candidate_identity="Actual rebuilt FATSTACK 0.2.0 with independently measured filter, compressor, limiter, and startup models.",
                 runs=runs)
    (output / "run-index.json").write_text(json.dumps(index, indent=2) + "\n")


if __name__ == "__main__":
    main()
