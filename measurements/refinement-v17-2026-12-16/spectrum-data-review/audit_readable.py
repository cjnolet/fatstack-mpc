#!/usr/bin/env python3
"""Audit layout-only follow-up without running chart code or reading audio."""
from pathlib import Path
import hashlib
import json
import re

OUT = Path(__file__).resolve().parent
CHART = OUT.parent / 'spectrum-charts'
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run():
    initial = json.loads((CHART / 'CHARTS-COMPLETE.json').read_text())
    target = CHART / 'readable/CHARTS-COMPLETE.json'
    assert sha(target) == 'c3fec7bf21b5b5955db8cf6e7b48c3c15b2141bd6d8873fb0eecb010ee226cb1'
    readable = json.loads(target.read_text())
    helper = CHART / 'make_charts_readable.py'
    assert sha(helper) == readable['helper_sha256'] == '9e3a23e2c2b915810647ab6b6f838fb14287174f5038bf9b9550c4363e252411'
    original_source = (CHART / 'make_charts.py').read_text()
    normalized = helper.read_text().replace("OUTPUT=HERE/'readable'\nOUTPUT.mkdir(exist_ok=False)\n", '')
    normalized = normalized.replace('OUTPUT', 'HERE').replace('bottom=.17,top=.86,hspace=.30', 'bottom=.11,top=.86,hspace=.37')
    assert normalized == original_source, 'Only output routing and stated layout margins may change'
    audit = json.loads((OUT / 'INITIAL-CHART-AUDIT.json').read_text())
    assert audit['audited_chart_receipt_sha256'] == sha(CHART / 'CHARTS-COMPLETE.json')
    for key in set(initial) | set(readable):
        if key not in {'helper_sha256', 'figures', 'pdf'}:
            assert initial[key] == readable[key], key
    for name, digest in initial['exports'].items():
        assert sha(CHART / name) == sha(CHART / 'readable' / name) == digest
        assert (CHART / name).read_bytes() == (CHART / 'readable' / name).read_bytes()
    for source, digest in readable['source_files'].items():
        assert sha(source) == digest
    assert len(readable['figures']) == 28
    for item in readable['figures']:
        path = Path(item['path'])
        assert path.stat().st_size == item['bytes'] and sha(path) == item['sha256']
    pdf = Path(readable['pdf']['path'])
    assert sha(pdf) == readable['pdf']['sha256']
    assert len(re.findall(rb'/Type\s*/Page\b', pdf.read_bytes())) == 14
    result = dict(status='READABLE_LAYOUT_ONLY_FOLLOWUP_AUDIT_PASS',
        initial_chart_receipt_sha256=sha(CHART / 'CHARTS-COMPLETE.json'),
        readable_chart_receipt_sha256=sha(target), readable_helper_sha256=sha(helper),
        source_diff_sha256=sha(CHART / 'READABLE-LAYOUT.patch'),
        initial_all_row_numerical_audit_sha256=sha(OUT / 'INITIAL-CHART-AUDIT.json'),
        audit_source_sha256=sha(__file__),
        exact_only_changes='Output routing to readable/; absolute grid bottom .11 to .17; hspace .37 to .30.',
        both_CSV_exports_byte_identical=True, every_other_nonartifact_receipt_field_identical=True,
        source_pins_maxima_axes_settings_counts_and_failures_identical=True,
        all28_readable_figure_hashes_and_14_page_PDF_hash_verified=True,
        plot_polarity_and_labels_inherit_initial_source_review=True,
        visual_layout_review='Root reports viewing final 96kHz immediate plot and confirming footer clear; independent reviewer checked source/layout scope and hashes, not pixels.',
        no_chart_helper_import_execution_plot_generation_audio_data_rewrite_or_V18_action=True)
    destination = OUT / 'READABLE-LAYOUT-AUDIT.json'
    with destination.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps(result, indent=2))
    print(sha(destination), destination.name)


if __name__ == '__main__':
    run()
