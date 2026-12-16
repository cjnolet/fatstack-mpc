#!/usr/bin/env python3
"""Reduce closed accepted209 JSON metadata only; never open audio or a DSO."""
from pathlib import Path
import collections
import csv
import hashlib
import json

OUT = Path(__file__).resolve().parent
SOURCE = OUT.parent.parent / 'refinement-v15-2026-12-16/broad-checks'
sha = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(name, value):
    with (OUT / name).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def table(name, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with (OUT / name).open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)


def ratio(a, b):
    return a / b if b else None


def main():
    records_path, proof_path = SOURCE / 'RECORDS.json', SOURCE / 'BASELINE-PARITY.json'
    assert sha(records_path) == '47f914be980db26f0ff030c1abbc03daaaf5f51b9af3fa6b29b33c5c3bf36848'
    assert sha(proof_path) == 'a7bfb376e2a60a44e73a6f0abbc415ef5e714d90d70076c1b81953a05dfacdb2'
    records = json.loads(records_path.read_text())['records']
    proof = json.loads(proof_path.read_text())
    assert proof['all930_byte_exact_by_reused_prior_proof'] is True
    assert proof['accepted_native_sha256'] == '4af1d673e8f003e7adc243eaef0119b3a8123c9a8f79d1cddf5a3a109bab02fc'
    by_key = {row['key']: row for row in proof['records']}
    assert len(records) == len(by_key) == 930 and set(by_key) == {row['key'] for row in records}
    static = [row for row in records if row['suite'] == 'benchmark822' and row['family'] == 'grid' and row['initial'][3] == .5]
    grid = (.0, .25, .5, .75, 1.)
    assert len(static) == 150
    assert {(r['rate'], r['history'], r['initial'][1], r['initial'][2]) for r in static} == {
        (rate, history, fatness, color) for rate in (44100, 48000, 96000)
        for history in ('immediate', 'delayed') for fatness in grid for color in grid}
    full_rows, window_rows, originals, index = [], [], [], {}
    for row in sorted(static, key=lambda r: (r['rate'], r['history'], r['initial'][1], r['initial'][2])):
        assert row['initial'][0] == .800000011920929 and row['block'] == 128 and not row['events']
        evidence = by_key[row['key']]
        assert evidence['original_row_parameters_events_rate_block_file_identity_exact'] is True
        metrics = evidence['before_reference']; full = metrics['all']
        settings = dict(key=row['key'], rate=row['rate'], history=row['history'],
            Fatness_normalized=row['initial'][1], Color_normalized=row['initial'][2],
            Gain_normalized=row['initial'][3], Gain_nominal_dB=0,
            frames=row['frames'], prefix_frames=row['prefix'], block=row['block'],
            complete_seconds=row['frames'] / row['rate'], prefix_seconds=row['prefix'] / row['rate'],
            input_path_as_recorded=row['input'])
        saved = dict(settings, **full)
        full_rows.append(saved)
        index[(row['rate'], row['history'], row['initial'][1], row['initial'][2])] = saved
        originals.append(dict(record=row, accepted_proof_record=evidence))
        onset, split = row['prefix'], min(row['frames'], row['prefix'] + round(.1 * row['rate']))
        bounds = dict(prefix=(0, onset), first100ms=(onset, split), post100ms=(split, row['frames']))
        for name, metric in metrics['windows'].items():
            lo, hi = bounds[name]
            position = metric.get('peak_at_frame_channel')
            window_rows.append(dict(settings, window=name, begin_frame=lo, end_frame_exclusive=hi,
                window_seconds=(hi - lo) / row['rate'], **metric,
                peak_frame_absolute=lo + position[0] if position else None,
                original_complete_metric_not_replaced=True))
    matched = [r for r in full_rows if (r['Fatness_normalized'], r['Color_normalized']) in ((0., 0.), (0., .25), (.5, 0.), (.5, .25))]
    assert len(matched) == 24
    table('STATIC-GRID-150.csv', full_rows)
    table('STATIC-WINDOWS-450.csv', window_rows)
    table('MATCHED-CONTROLS-24.csv', matched)
    dump('ORIGINAL-STATIC-ROWS.json', dict(status='EXACT_CLOSED_METADATA_SUBSET_NO_AUDIO', rows=originals))
    pivots = []
    for rate in (44100, 48000, 96000):
        for history in ('immediate', 'delayed'):
            pivots.append(dict(rate=rate, history=history, Fatness_rows=list(grid), Color_columns=list(grid),
                complete_peak_FS=[[index[(rate, history, f, c)]['peak_FS'] for c in grid] for f in grid],
                complete_RMS_FS=[[index[(rate, history, f, c)]['rms_FS'] for c in grid] for f in grid],
                complete_reference_RMS_FS=[[index[(rate, history, f, c)]['reference_rms_FS'] for c in grid] for f in grid]))
    dump('GRID-PIVOTS.json', dict(no_averaging_or_row_omission=True, grids=pivots))
    window_index = {(r['rate'], r['history'], r['Fatness_normalized'], r['Color_normalized'], r['window']): r for r in window_rows}
    contrasts = []
    for rate in (44100, 48000, 96000):
        for history in ('immediate', 'delayed'):
            pictured, color_only, fatness_only = (index[(rate, history, f, c)] for f, c in ((.5, .25), (0., .25), (.5, 0.)))
            contrasts.append(dict(rate=rate, history=history,
                combined_over_Fatness_only_error_RMS_ratio=ratio(pictured['rms_FS'], fatness_only['rms_FS']),
                combined_over_Fatness_only_reference_RMS_ratio=ratio(pictured['reference_rms_FS'], fatness_only['reference_rms_FS']),
                combined_over_Color_only_error_RMS_ratio=ratio(pictured['rms_FS'], color_only['rms_FS']),
                combined_over_Color_only_reference_RMS_ratio=ratio(pictured['reference_rms_FS'], color_only['reference_rms_FS'])))
    histories = []
    for rate in (44100, 48000, 96000):
        for f, c in ((0., 0.), (0., .25), (.5, 0.), (.5, .25)):
            immediate, delayed = index[(rate, 'immediate', f, c)], index[(rate, 'delayed', f, c)]
            wi, wd = window_index[(rate, 'immediate', f, c, 'post100ms')], window_index[(rate, 'delayed', f, c, 'post100ms')]
            histories.append(dict(rate=rate, Fatness=f, Color=c,
                complete_error_RMS_immediate_over_delayed=ratio(immediate['rms_FS'], delayed['rms_FS']),
                post100ms_error_RMS_immediate_over_delayed=ratio(wi['rms_FS'], wd['rms_FS']),
                post100ms_reference_RMS_immediate=wi['reference_rms_FS'],
                post100ms_reference_RMS_delayed=wd['reference_rms_FS']))
    dump('DESCRIPTIVE-CONTRASTS.json', dict(matched_settings=contrasts, history_comparisons=histories,
        metrics_ratios_are_not_audio_subtractions_or_internal_drive_measurements=True))

    schedules, automation_summary, single_events = [], [], []
    parameter_names = ('Output', 'Fatness', 'Color', 'Gain')
    for row in records:
        if not row['events']:
            continue
        previous, changed_all, events = row['initial'], set(), []
        for number, event in enumerate(row['events']):
            changed = [i for i, (old, new) in enumerate(zip(previous, event['values'])) if old != new]
            changed_all.update(changed)
            record = dict(event_index=number, frame=event['frame'],
                frames_relative_to_prefix=event['frame'] - row['prefix'], values=event['values'],
                changed_indices=changed, changed_names=[parameter_names[i] for i in changed])
            events.append(record)
            if len(changed) == 1:
                single_events.append(dict(key=row['key'], rate=row['rate'], history=row['history'], block=row['block'],
                    prefix=row['prefix'], **record, prior_other_knob_history_not_held_fixed=True))
            previous = event['values']
        schedules.append(dict(record=row, events_with_value_change_annotations=events,
            changed_over_complete_record=sorted(changed_all), whole_case_single_knob=len(changed_all) == 1,
            all_parameters_unchanged_noop_only=not changed_all, accepted_full_metrics=by_key[row['key']]['before_reference']))
        automation_summary.append(dict(key=row['key'], suite=row['suite'], case=row['case'], rate=row['rate'],
            history=row['history'], block=row['block'], prefix=row['prefix'], frames=row['frames'],
            event_count=len(events), changed_over_complete_record=json.dumps(sorted(changed_all)),
            single_value_change_events=sum(len(e['changed_indices']) == 1 for e in events),
            multiple_value_change_events=sum(len(e['changed_indices']) > 1 for e in events),
            unchanged_events=sum(not e['changed_indices'] for e in events), whole_case_single_knob=len(changed_all) == 1))
    assert len(schedules) == 96 and not any(r['whole_case_single_knob'] for r in schedules)
    table('AUTOMATION-INVENTORY-96.csv', automation_summary)
    table('SINGLE-VALUE-CHANGE-EVENTS.csv', single_events)
    dump('ORIGINAL-AUTOMATION-SCHEDULES.json', dict(schedules=schedules,
        value_change_annotation_is_not_proof_of_exclusive_setter_calls_or_matched_callback_cuts=True))
    stats = dict(static_records=150, window_rows=len(window_rows), matched_controls=24,
        public_event_records=len(schedules), genuinely_single_knob_whole_records=0,
        single_value_change_events_inside_joint_histories=len(single_events),
        no_op_only_records=sum(r['all_parameters_unchanged_noop_only'] for r in schedules),
        accepted_native_sha256=proof['accepted_native_sha256'])
    dump('SUMMARY.json', stats)
    dump('SOURCE-PINS.json', dict(source_files={str(p): sha(p) for p in (records_path, proof_path, SOURCE / 'run.py')},
        reducer_source_sha256=sha(__file__), no_audio_DSO_candidate_fresh_data_or_V17_read=True,
        no_new_model_prediction_render_fit_normalization_or_Git=True))
    print(json.dumps(stats))


if __name__ == '__main__':
    main()
