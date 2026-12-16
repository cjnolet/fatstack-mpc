#!/usr/bin/env python3
"""Root-only optional continuation after external timeout; no automatic retries."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import re
import stat
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
STUDY = OUT.parent / 'color-transient-feedthrough'
FREEZE = 'a22a3456126f4b0ab81eb4bc9fe912b2e70e55967116fcee367a75ddefe99865'
CHUNK = 1 << 20


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def create(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def artifact(path):
    path = Path(path)
    assert path.is_file() and not path.is_symlink(), path
    return dict(path=str(path), bytes=path.stat().st_size, sha256=sha(path))


def verify_artifact(row):
    assert artifact(row['path']) == row, row['path']


def tree(root):
    """Preserve lexical files, empty directories and links without following links."""
    root = Path(root)
    assert root.is_dir() and not root.is_symlink(), root
    result = {'.': dict(kind='directory', mode=stat.S_IMODE(root.stat().st_mode))}
    for current, directories, files in os.walk(root, followlinks=False):
        current = Path(current)
        for name in sorted(directories + files):
            path = current / name
            rel = str(path.relative_to(root))
            info = path.lstat()
            if path.is_symlink():
                result[rel] = dict(kind='symlink', target=os.readlink(path), mode=stat.S_IMODE(info.st_mode))
                if name in directories:
                    directories.remove(name)
            elif path.is_dir():
                result[rel] = dict(kind='directory', mode=stat.S_IMODE(info.st_mode))
            else:
                assert path.is_file(), ('Unsupported filesystem object', path)
                result[rel] = dict(kind='file', mode=stat.S_IMODE(info.st_mode), bytes=info.st_size, sha256=sha(path))
    return result


def load(go_sha):
    """Verify the new operational authority before importing any frozen module."""
    go_path = OUT / 'ROOT-OPERATIONAL-GO.json'
    assert sha(go_path) == go_sha
    go = read(go_path)
    assert go['event'] == 'continue_after_external_exec_timeout_only'
    assert go['original_exec_timeout_observed'] is True
    assert go['original_reference_process_and_host_stopped'] is True
    assert go['acknowledge_new_post_timeout_output_anchors_not_prior_hash_proofs'] is True
    assert go['source_freeze_sha256'] == FREEZE == sha(STUDY / 'FROZEN-BEFORE.json')
    assert go['helper_sha256'] == sha(Path(__file__))
    assert go['authorization_reference_sha256'] == sha(STUDY / 'AUTHORIZATION-reference.json')
    assert sha(STUDY / 'ROOT-GO.json') == go['authorization_reference_sha256']
    assert not (STUDY / 'RENDER-reference.json').exists(), 'Never replace an existing final role receipt'
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,95}', go['operational_attempt_id'])
    assert '..' not in go['operational_attempt_id']
    for row in go['original_timeout_evidence']:
        Path(row['path']).resolve().relative_to(OUT.parent)
        verify_artifact(row)
    assert go['original_timeout_evidence'], 'Root records the original external timeout explicitly'
    pins = read(STUDY / 'FROZEN-BEFORE.json')['files']
    for name in ('run.py', 'prepare.py', 'predicates.py', 'scalar_math.py'):
        source = STUDY / name
        assert sha(source) == pins[str(source.resolve())], ('Frozen import source changed', source)
    # Imports occur only when Root executes an authorized operation. No frozen
    # file is edited, no patched replacement is installed, and no render occurs here.
    sys.path.insert(0, str(STUDY))
    spec = importlib.util.spec_from_file_location('v17_frozen_reference_executor', STUDY / 'run.py')
    frozen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    f, _ = frozen.go('reference')
    jobs = frozen.p.jobs()
    assert len(jobs) == 6 and len({j['name'] for j in jobs}) == 6
    assert set(go['interrupted_jobs']) <= {j['name'] for j in jobs}
    assert len(go['interrupted_jobs']) <= 1, 'Original frozen executor runs jobs sequentially'
    assert type(go['interrupted_preflight']) is bool
    attempt = OUT / 'attempts' / go['operational_attempt_id']
    return go, frozen, f, jobs, attempt


def command(frozen, f, job):
    # Byte-for-byte argument values and order from frozen run.py render(reference).
    return ['/usr/bin/arch', '-arm64', f['bindings']['host'], '--plugin',
        f['bindings']['reference_bundle'], '--input', job['input'], '--output',
        str(STUDY / 'renders/reference' / job['name']), '--plan', job['reference_plan'],
        '--sample-rate', str(frozen.p.RATE), '--block-size', str(job['block'])]


def original_attempt(frozen, f, job):
    path = STUDY / f'reference-{job["name"]}-ATTEMPT.json'
    if not path.exists():
        return None
    row = read(path)
    assert row['job'] == job['name'] and row['command'] == command(frozen, f, job)
    assert Path(row['log_file']) == STUDY / f'reference-{job["name"]}.log'
    assert row['log_sha256'] == sha(row['log_file'])
    return row


def completed(frozen, f, job, row):
    assert row['returncode'] == 0
    directory = STUDY / 'renders/reference' / job['name']
    before = tree(directory)
    metadata = frozen.metadata('reference', job, f)
    assert tree(directory) == before, 'Completed output changed during validation'
    return dict(job=job['name'], original_attempt=row,
        original_attempt_artifact=artifact(STUDY / f'reference-{job["name"]}-ATTEMPT.json'),
        original_log_artifact=artifact(row['log_file']), metadata=metadata,
        output_tree=before, anchor_kind='NEW_POST_TIMEOUT_SHA_ANCHOR_NOT_PRE_TIMEOUT_OUTPUT_HASH_PROOF')


def preserve_directory(source, destination):
    source, destination = Path(source), Path(destination)
    assert not destination.exists() and not destination.parent.exists()
    before = tree(source)
    destination.parent.mkdir(parents=True, exist_ok=False)
    manifest = destination.parent / 'PRESERVATION-MANIFEST.json'
    create(manifest, dict(original_canonical_directory=str(source), preserved_directory=str(destination),
        exact_lexical_tree=before, manifest_written_before_move=True,
        originals_not_trimmed_filtered_or_semantically_reencoded=True))
    # The complete directory moves as one unit, including temporary/partial files.
    source.rename(destination)
    assert not source.exists() and tree(destination) == before
    receipt = destination.parent / 'MOVE-RECEIPT.json'
    create(receipt, dict(manifest=artifact(manifest), original_directory_absent=True,
        exact_bytes_modes_links_and_empty_directories_preserved=True, destination=str(destination)))
    return dict(manifest=artifact(manifest), move_receipt=artifact(receipt))


def prepare(go_sha):
    go, frozen, f, jobs, attempt = load(go_sha)
    assert not attempt.exists(), 'Preparation is append-only; no automatic retry or reuse'
    frozen.verify_native()
    frozen.verify_role('h0-arm64')
    attempt.mkdir(parents=True, exist_ok=False)
    originals = []
    for job in jobs:
        for suffix in ('.log', '-ATTEMPT.json'):
            path = STUDY / f'reference-{job["name"]}{suffix}'
            if path.exists():
                originals.append(artifact(path))
    for name in ('AUTHORIZATION-reference.json', 'reference-FAILURE.json'):
        if (STUDY / name).exists():
            originals.append(artifact(STUDY / name))
    accepted, pending, interrupted, moves = [], [], [], []
    render_root = STUDY / 'renders/reference'
    if render_root.exists():
        assert {p.name for p in render_root.iterdir()} <= {j['name'] for j in jobs}
    # Validate all original completion evidence before moving any partial job.
    for job in jobs:
        row = original_attempt(frozen, f, job)
        directory = render_root / job['name']
        if row is not None and row['returncode'] == 0:
            accepted.append(completed(frozen, f, job, row))
        else:
            pending.append(job['name'])
            if directory.exists() or row is not None:
                interrupted.append(job['name'])
    assert [item['job'] for item in accepted] == [job['name'] for job in jobs[:len(accepted)]], (
        'Original completed jobs must be the frozen sequential prefix')
    assert set(interrupted) == set(go['interrupted_jobs'])
    preflight = STUDY / 'preflight/reference'
    assert preflight.exists() == go['interrupted_preflight']
    for jobname in interrupted:
        source = render_root / jobname
        if source.exists():
            moves.append(preserve_directory(source, attempt / 'failed-attempts' / jobname / 'original-job'))
    if preflight.exists():
        moves.append(preserve_directory(preflight, attempt / 'failed-attempts' / 'reference-preflight' / 'original-preflight'))
    for row in originals:
        verify_artifact(row)
    frozen.check()
    path = attempt / 'PREPARED.json'
    create(path, dict(source_freeze_sha256=FREEZE, operational_go_sha256=go_sha,
        helper_sha256=sha(Path(__file__)), authorization_reference_sha256=go['authorization_reference_sha256'],
        original_attempt_log_and_authorization_artifacts_unchanged=originals,
        completed_original_jobs=accepted, pending_whole_jobs=pending,
        interrupted_evidence_preservation=moves, no_host_execution_in_prepare=True,
        no_scientific_gate_pass_required_to_preserve_original_completed_jobs=True))
    print(json.dumps(dict(prepared_file=str(path), prepared_sha256=sha(path), pending_whole_jobs=pending)))


def prepared(go_sha, prepared_sha):
    go, frozen, f, jobs, attempt = load(go_sha)
    path = attempt / 'PREPARED.json'
    assert sha(path) == prepared_sha
    value = read(path)
    assert value['operational_go_sha256'] == go_sha and value['helper_sha256'] == sha(Path(__file__))
    assert value['source_freeze_sha256'] == FREEZE
    for row in value['original_attempt_log_and_authorization_artifacts_unchanged']:
        verify_artifact(row)
    for row in value['completed_original_jobs']:
        directory = STUDY / 'renders/reference' / row['job']
        assert tree(directory) == row['output_tree']
    for move in value['interrupted_evidence_preservation']:
        verify_artifact(move['manifest']); verify_artifact(move['move_receipt'])
        manifest = read(move['manifest']['path'])
        assert tree(manifest['preserved_directory']) == manifest['exact_lexical_tree']
    return go, frozen, f, jobs, attempt, value


def verified_new_job(go_sha, prepared_sha, frozen, f, job, attempt):
    folder = attempt / 'new-job-attempts' / job['name']
    receipt_path = folder / 'JOB-COMPLETE.json'
    receipt = read(receipt_path)
    assert receipt['operational_go_sha256'] == go_sha and receipt['prepared_sha256'] == prepared_sha
    assert receipt['helper_sha256'] == sha(Path(__file__)) and receipt['source_freeze_sha256'] == FREEZE
    verify_artifact(receipt['attempt'])
    row = read(receipt['attempt']['path'])
    assert row['job'] == job['name'] and row['command'] == command(frozen, f, job) and row['returncode'] == 0
    assert row['log_sha256'] == sha(row['log_file'])
    assert tree(STUDY / 'renders/reference' / job['name']) == receipt['output_tree']
    return row, artifact(receipt_path)


def run_job(go_sha, prepared_sha, jobname):
    go, frozen, f, jobs, attempt, value = prepared(go_sha, prepared_sha)
    assert jobname in value['pending_whole_jobs']
    position = value['pending_whole_jobs'].index(jobname)
    for earlier in value['pending_whole_jobs'][:position]:
        previous = next(j for j in jobs if j['name'] == earlier)
        verified_new_job(go_sha, prepared_sha, frozen, f, previous, attempt)
    for later in value['pending_whole_jobs'][position + 1:]:
        assert not (attempt / 'new-job-attempts' / later).exists(), 'Preserve original frozen job order'
    job = next(j for j in jobs if j['name'] == jobname)
    directory = STUDY / 'renders/reference' / jobname
    assert not directory.exists(), 'Every continuation job starts with no canonical output directory'
    folder = attempt / 'new-job-attempts' / jobname
    folder.mkdir(parents=True, exist_ok=False)
    log = folder / 'reference.log'
    cmd = command(frozen, f, job)
    with log.open('x') as stream:
        process = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT)
    row = dict(job=jobname, command=cmd, returncode=process.returncode,
        log_file=str(log), log_sha256=sha(log))
    create(folder / 'ATTEMPT.json', row)
    assert process.returncode == 0, 'Failure retained; no automatic retry'
    before = tree(directory)
    metadata = frozen.metadata('reference', job, f)
    assert tree(directory) == before
    frozen.check()
    receipt = folder / 'JOB-COMPLETE.json'
    create(receipt, dict(source_freeze_sha256=FREEZE, operational_go_sha256=go_sha,
        prepared_sha256=prepared_sha, authorization_reference_sha256=go['authorization_reference_sha256'],
        helper_sha256=sha(Path(__file__)), attempt=artifact(folder / 'ATTEMPT.json'),
        metadata=metadata, output_tree=before, same_whole_job_fresh_process=True,
        no_case_subset_restart_mixed_outputs_or_scientific_pass_assumption=True))
    print(json.dumps(dict(job=jobname, receipt_file=str(receipt), receipt_sha256=sha(receipt))))


def finalize(go_sha, prepared_sha):
    go, frozen, f, jobs, attempt, value = prepared(go_sha, prepared_sha)
    frozen.verify_native()
    frozen.verify_role('h0-arm64')
    attempts, all_metadata, continuation = [], [], []
    original_by_job = {j['job']: j for j in value['completed_original_jobs']}
    for job in jobs:
        name = job['name']
        if name in original_by_job:
            item = original_by_job[name]
            verify_artifact(item['original_attempt_artifact']); verify_artifact(item['original_log_artifact'])
            row = original_attempt(frozen, f, job)
            assert row == item['original_attempt'] and row['returncode'] == 0
        else:
            row, new_receipt = verified_new_job(go_sha, prepared_sha, frozen, f, job, attempt)
            continuation.append(new_receipt)
        attempts.append(row)
        all_metadata.extend(frozen.metadata('reference', job, f))
    assert not (STUDY / 'preflight/reference').exists(), 'Do not mix or replace an existing preflight attempt'
    controls = frozen.ck.preflight('reference')
    frozen.check()
    destination = STUDY / 'RENDER-reference.json'
    # Same scientific fields as frozen run.py render(reference), plus one
    # operational provenance object. Reference failure remains false, not waived.
    frozen.p.dump(destination, dict(source_freeze_sha256=FREEZE,
        authorization_sha256=go['authorization_reference_sha256'],
        native_h0_receipt_sha256=frozen.p.sha(STUDY / 'NATIVE-h0.json'),
        outputs=1776, attempts=attempts, metadata=all_metadata,
        native_parity_all1776_exact=None, native_parity_rows=[], preflight=controls,
        preflight_all_pass=controls['all_pass'], files=frozen.p.inventory(STUDY / 'renders/reference'),
        no_compensation_fit_alignment_or_correction=True,
        operational_provenance=dict(reason='External exec timeout; unchanged whole-job continuation',
            operational_go=artifact(OUT / 'ROOT-OPERATIONAL-GO.json'),
            original_reference_authorization=artifact(STUDY / 'AUTHORIZATION-reference.json'),
            helper=artifact(Path(__file__)), prepared=artifact(attempt / 'PREPARED.json'),
            continuation_job_receipts=continuation,
            original_completion_anchors_are_post_timeout_not_prior_output_hash_proofs=True,
            original_attempts_logs_failed_partial_directories_preserved=True,
            unchanged_frozen_sources_host_commands_parameters_and_scientific_gates=True,
            no_optional_negative_control_or_model_execution=True)))
    print(json.dumps(dict(render_receipt=str(destination), sha256=sha(destination),
        reference_preflight_all_pass=controls['all_pass'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('prepare', 'run-job', 'finalize'))
    parser.add_argument('--go-sha', required=True)
    parser.add_argument('--prepared-sha')
    parser.add_argument('--job')
    args = parser.parse_args()
    if args.stage == 'prepare':
        assert args.prepared_sha is None and args.job is None
        prepare(args.go_sha)
    elif args.stage == 'run-job':
        assert args.prepared_sha and args.job
        run_job(args.go_sha, args.prepared_sha, args.job)
    else:
        assert args.prepared_sha and args.job is None
        finalize(args.go_sha, args.prepared_sha)
