"""Independent exact three-model scalar cells; no DSP or producer imports.

Models are necessary public-coordinate hypotheses, not private FP-mode claims.
Complete Float preimages use monotonic rank intervals, never capped enumeration.
"""
import sys
from pathlib import Path
from functools import lru_cache
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'color25-direct-audit'))
import exact_cells as m

MODELS = ('gradual', 'fz_after_rne', 'fz_before_rne')
MIN_NORMAL = m.two(-126)
AFTER_BOUNDARY = MIN_NORMAL - m.two(-150)
FINITE_BEGIN, FINITE_END = 0x00800000, 0xff800000

def is_subnormal(u):
    return ((u >> 23) & 255) == 0 and bool(u & 0x7fffff)

def model_cell(u, mode):
    assert mode in MODELS and ((u >> 23) & 255) != 255
    magnitude = u & 0x7fffffff
    if mode == 'gradual':
        return m.cell(u)
    if is_subnormal(u):
        return None
    if magnitude == 0:
        limit = AFTER_BOUNDARY if mode == 'fz_after_rne' else MIN_NORMAL
        return (-limit, m.F(0), False, True) if u >> 31 else (m.F(0), limit, True, False)
    c = m.cell(u)
    if mode == 'fz_before_rne' and magnitude == 0x00800000:
        # Exact tiny values are flushed before the normal/subnormal RNE boundary.
        return (c[0], -MIN_NORMAL, c[2], True) if u >> 31 else (MIN_NORMAL, c[1], True, c[3])
    return c

def first_rank(x, strict):
    """First finite Float rank whose exact value is > x (or >= x)."""
    lo, hi = FINITE_BEGIN, FINITE_END
    while lo < hi:
        mid = (lo + hi) // 2
        v = m.rational(m.from_rank(mid))
        if v > x or (not strict and v == x):
            hi = mid
        else:
            lo = mid + 1
    return lo

def rank_interval(c, negative):
    if c is None:
        return None
    begin = first_rank(c[0], not c[2])
    end = first_rank(c[1], c[3])
    # Signed zeros are distinct Float tokens even though both have rational 0.
    if negative:
        end = min(end, 0x80000000)
    else:
        begin = max(begin, 0x80000000)
    if begin >= end:
        return None
    return (begin, end)

def show_ranks(r):
    if r is None:
        return {'count': 0, 'first_word': None, 'last_word': None, 'first_rank': None, 'last_rank': None}
    a, b = r
    return {'count': b - a, 'first_word': f'{m.from_rank(a):08x}', 'last_word': f'{m.from_rank(b-1):08x}', 'first_rank': a, 'last_rank': b-1}

def forward(u, divisor, mode, daz=False):
    sign = bool(u >> 31)
    x = m.F(0) if daz and is_subnormal(u) else m.rational(u)
    x /= divisor
    if mode == 'fz_before_rne' and abs(x) < MIN_NORMAL:
        return 0x80000000 if sign else 0
    result = m.round_word(x, sign)
    if mode == 'fz_after_rne' and is_subnormal(result):
        return 0x80000000 if sign else 0
    return result

@lru_cache(maxsize=None)
def pair(q, e):
    assert abs(m.rational(q)) <= 1 and abs(m.rational(e)) <= 1
    same_sign = (q >> 31) == (e >> 31)
    records = {}
    for mode in MODELS:
        c = m.intersect(m.scale(model_cell(q, mode), 4), m.scale(model_cell(e, mode), 8))
        if not same_sign:
            c = None
        ranks = rank_interval(c, bool(q >> 31))
        # Check both endpoints algebraically without enumerating a potentially
        # multimillion-word zero preimage. All interior words follow monotonicity.
        if ranks is not None:
            for r in {ranks[0], ranks[1]-1}:
                u = m.from_rank(r)
                assert forward(u, 4, mode) == q and forward(u, 8, mode) == e
        records[mode] = {'real_compatible': c is not None,
                         'common_real_cell': m.show(c),
                         'Float_preimage': show_ranks(ranks),
                         'Float_compatible': ranks is not None,
                         'survives': c is not None and ranks is not None}
    if m.normal(q) and m.normal(e) and min(q & 0x7fffffff, e & 0x7fffffff) > 0x00800000:
        prior = m.pair(q, e)
        assert all(not row['survives'] for row in records.values()) or (prior['real_compatible'] and prior['Float_family_compatible'])
    return {'models': records,
            'surviving_models': [mode for mode in MODELS if records[mode]['survives']],
            'boundary_or_underflow_ambiguity': any((u & 0x7fffffff) <= 0x00800000 for u in [q, e]),
            'no_private_state_or_LTI_claim': True}

def self_check():
    m.self_check()
    assert model_cell(0, 'fz_after_rne') == (m.F(0), AFTER_BOUNDARY, True, False)
    assert model_cell(0, 'fz_before_rne') == (m.F(0), MIN_NORMAL, True, False)
    assert model_cell(0x00800000, 'fz_before_rne')[0] == MIN_NORMAL
    for mode in MODELS:
        assert not pair(0, 0x80000000)['models'][mode]['survives']
        p = pair(0, 0)['models'][mode]
        assert p['Float_preimage']['count'] > 0
    assert pair(0, 0)['models']['fz_after_rne']['Float_preimage']['count'] == 0x017fffff
    assert pair(0, 0)['models']['fz_before_rne']['Float_preimage']['count'] == 0x01800000
    assert pair(0, 0)['models']['gradual']['Float_preimage']['count'] == 3
    assert pair(0x80ca84c6, 0x80000000)['surviving_models'] == ['fz_after_rne', 'fz_before_rne']
    # Neither a cap at 16 nor pointwise model choice is valid.
    first = set(pair(0x00400000, 0x00200000)['surviving_models'])
    second = set(pair(0x00ca84c6, 0)['surviving_models'])
    assert first and second and not (first & second)
    assert forward(0x017fffff, 4, 'fz_after_rne') == 0x00800000
    assert forward(0x017fffff, 4, 'fz_before_rne') == 0
    # Minimum normal is a rounding boundary even though IEEE calls it normal.
    # This valid Float preimage disproves strict lift equality at that boundary.
    assert pair(0x00ffffff, 0x00800000)['models']['gradual']['Float_preimage']['first_word'] == '01ffffff'
    for sign in [0, 0x80000000]:
        for u in [0, 1, 2, 3, 0x7fffff, 0x800000, 0x800001, 0x17ffffe, 0x17fffff, 0x1800000, 0x1ffffff, 0x2000000, 0x3d123456]:
            u |= sign
            for mode in MODELS:
                q, e = forward(u, 4, mode), forward(u, 8, mode)
                info = pair(q, e)['models'][mode]['Float_preimage']
                assert info['first_rank'] <= m.rank(u) <= info['last_rank']
    return {'status': 'PASS', 'three_models_exact': True,
            'symbolic_complete_Float_intervals_not_capped_enumeration': True,
            'signed_zeros_and_open_ties_checked': True,
            'global_model_intersection_counterexample_checked': True,
            'no_DSP_or_audio': True}

if __name__ == '__main__':
    import json
    print(json.dumps(self_check(), indent=2))
