#!/usr/bin/env python3
"""Finalize evidence after the frozen spectrum runner closes its log."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    before = json.loads((OUT / 'run-freeze-before.json').read_text())
    after = json.loads((OUT / 'run-freeze-after.json').read_text())
    assert after['dependencies_unchanged']
    for name, digest in before['files'].items():
        assert sha(ROOT / name) == digest, name
    report = json.loads((OUT / 'comparison.json').read_text())
    summary = report['aggregate']
    assert summary['cases'] == 81
    assert summary['rms_error']['improved'] == 81
    assert summary['rms_error']['regressed'] == 0
    path = OUT / 'README.md'
    text = path.read_text().replace('original v4 analyses', 'original v5 analyses')
    point = '| Rate | Raw maximum'
    if 'Across all 81' not in text:
        prefix = (f"Across all 81 complete warmed recordings, mean case RMS falls from "
                  f"{summary['v025']['mean_case_rms']:.10g} to "
                  f"{summary['v026']['mean_case_rms']:.10g} FS. All 81 RMS errors improve; "
                  f"{summary['v026']['passes_1e_minus6']}/81 pass the 1e-6 raw sample tolerance "
                  f"(previously {summary['v025']['passes_1e_minus6']}/81). "
                  "These existing warm probes are diagnostics, separate from fresh cold/automation validation.\n\n")
        assert text.count(point) == 1
        text = text.replace(point, prefix + point)
        path.write_text(text)
    evidence = {str(path.relative_to(ROOT)): sha(path)
                for path in sorted(OUT.rglob('*'))
                if path.is_file() and not path.is_symlink()
                and path.suffix in {'.json', '.py', '.csv', '.md', '.log'}
                and path.name != 'provenance.json'
                and not any(part.startswith('input-') for part in path.relative_to(OUT).parts)}
    result = {'frozen_dependencies_unchanged': True,
              'note': 'Final report corrects v4 to v5 in inherited runner wording; original frozen runner retained. Log hashes are collected after runner exits.',
              'files': evidence}
    (OUT / 'provenance.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
