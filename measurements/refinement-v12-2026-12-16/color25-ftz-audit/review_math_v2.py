"""Synthetic-only cross-review of independent and producer public math."""
import hashlib, json, sys
from pathlib import Path
import independent_ftz as own
P = Path(__file__).resolve().parent
OTHER = P.parent/'color25-ftz-math'
sys.path.insert(0, str(OTHER))
import ftz_math as other

sha = lambda q: hashlib.sha256(q.read_bytes()).hexdigest()
read = lambda q: json.loads(q.read_text())
decl = read(P/'MATH-REVIEW-v2-DECLARED-BEFORE.json')
for name, value in decl['files'].items():
    assert sha(Path(name)) == value, name
locked = read(OTHER/'FROZEN-BEFORE-MATH.json')
for name, value in locked['files'].items():
    assert sha(Path(name)) == value, name
assert own.self_check()['status'] == 'PASS'
assert tuple(other.MODEL_IDS) == own.MODELS
cells_checked = pairs_checked = 0
seen = set()

def same_cell(a,b):
    if a is None or b is None:return a is None and b is None
    return all(a[k]==b[k] for k in ['low_exact','high_exact','low_closed','high_closed'])

def compare(q, e):
    global pairs_checked
    if (q, e) in seen:
        return
    seen.add((q, e))
    a, b = own.pair(q, e), other.compatibility_pair(q, e)
    assert a['surviving_models'] == b['surviving_models'], (q, e, 'survivors')
    assert a['boundary_or_underflow_ambiguity'] == b['boundary_or_underflow_ambiguity']
    for mode in own.MODELS:
        x, y = a['models'][mode], b['models'][mode]
        assert x['real_compatible'] == y['real_compatible']
        assert same_cell(x['common_real_cell'], y['real_interval'])
        assert x['Float_compatible'] == y['float_compatible']
        z = x['Float_preimage']
        assert z['count'] == y['float_word_count']
        assert y['float_rank_intervals'] == ([] if not z['count'] else [[z['first_rank'], z['last_rank']]])
        assert y['float_interval_endpoint_bits'] == ([] if not z['count'] else [[int(z['first_word'],16), int(z['last_word'],16)]])
        assert y['no_interval_member_selected']
    pairs_checked += 1

centers = [0, 1, 0x007fffff, 0x00800000, 0x00ffffff, 0x01000000,
           0x017fffff, 0x01800000, 0x01ffffff, 0x02000000,
           0x3d123456, 0x3e800000, 0x3f000000, 0x3f7fffff]
for sign in [0, 0x80000000]:
    for center in centers:
        for positive in range(max(0, center-16), min(0x3f800000, center+16)+1):
            u = positive | sign
            for mode in own.MODELS:
                assert own.model_cell(u, mode) == other.output_cell(u, mode)
                cells_checked += 1
                q, e = own.forward(u, 4, mode), own.forward(u, 8, mode)
                assert q == other.forward_float(u, 2, mode)
                assert e == other.forward_float(u, 3, mode)
                if mode != 'gradual':
                    assert q == other.forward_float(u, 2, mode, True)
                    assert e == other.forward_float(u, 3, mode, True)
                compare(q, e)
                if min(q & 0x7fffffff, e & 0x7fffffff) > 0x00800000:
                    compare(q, e+1 if e >> 31 == 0 else e-1)
compare(0, 0x80000000)
compare(0x00ffffff, 0x00800000)
compare(0x80ffffff, 0x80800000)
generic = {}
for mode in own.MODELS:
    c = own.m.intersect(own.m.scale(own.model_cell(0, mode), 2**125),
                        own.m.scale(own.model_cell(0, mode), 2**126))
    r = own.show_ranks(own.rank_interval(c, False))
    b = other.compatibility_pair(0, 0, 125, 126)['models'][mode]
    assert same_cell(own.m.show(c), b['real_interval']) and r['count'] == b['float_word_count']
    assert b['float_rank_intervals'] == [[r['first_rank'], r['last_rank']]]
    generic[mode] = r
assert generic['fz_before_rne']['count'] > 10**9
for name, value in decl['files'].items():
    assert sha(Path(name)) == value, name
result = {'status': 'PASS', 'producer_math_freeze_sha256': sha(OTHER/'FROZEN-BEFORE-MATH.json'),
          'declaration_sha256': sha(P/'MATH-REVIEW-v2-DECLARED-BEFORE.json'),
          'independent_cell_comparisons': cells_checked,
          'distinct_pair_three_model_comparisons': pairs_checked,
          'all_exact_cells_survivors_and_complete_Float_rank_endpoints_counts_match': True,
          'generic_symbolic_zero_preimages_125_126_shifts': generic,
          'minimum_normal_counterexample_retained': own.pair(0x00ffffff,0x00800000),
          'known_native_WAVs_not_classified_by_this_review': True,
          'no_DSP_plugin_reference_library_load_or_audio': True,
          'strict_interior_normal_and_global_model_controls_pass': True}
with (P/'MATH-REVIEW.json').open('x') as out:
    out.write(json.dumps(result, indent=2)+'\n')
print('MATH_REVIEW_PASS', pairs_checked, 'pairs', cells_checked, 'cells', sha(P/'MATH-REVIEW.json'))
