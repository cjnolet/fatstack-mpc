"""Post-execution exact independent check of the declared own-math helper."""
import hashlib, json, struct
from fractions import Fraction
from pathlib import Path
import independent_ftz as f

P = Path(__file__).resolve().parent
sha = lambda q: hashlib.sha256(q.read_bytes()).hexdigest()
d = json.loads((P/'SYNTHETIC-RESULT.json').read_text())
assert d['returncode'] == 0 and not d['stderr']
built = json.loads((P/'SYNTHETIC-BUILT-BEFORE-EXECUTION.json').read_text())
assert sha(P/'synthetic_fp_mode') == built['executable_sha256']
assert sha(P/'synthetic_fp_mode.cpp') == built['source_sha256']
assert d['built_before_execution_sha256'] == sha(P/'SYNTHETIC-BUILT-BEFORE-EXECUTION.json')
rows = []
for topology, original in [('Float_product', d['parsed']['rows']), ('Double_product_to_Float', d['parsed']['double_product_to_float_rows'])]:
    for row in original:
        if topology == 'Float_product':
            aw, bw = int(row['a'], 16), int(row['b'], 16)
            a, b = f.m.rational(aw), f.m.rational(bw)
            sign = bool((aw ^ bw) >> 31)
            daz_a = f.m.F(0) if f.is_subnormal(aw) else a
            daz_b = f.m.F(0) if f.is_subnormal(bw) else b
            x = daz_a * daz_b
        else:
            a, b = [Fraction(struct.unpack('>d', bytes.fromhex(row[k]))[0]) for k in ['a', 'b']]
            sign = bool((int(row['a'], 16) ^ int(row['b'], 16)) >> 63)
            x = a * b  # Here b is one or an exact power of two: no double rounding.
        gradual = f.m.round_word(a*b, sign)
        before = (0x80000000 if sign else 0) if abs(x) < f.MIN_NORMAL else f.m.round_word(x, sign)
        after = f.m.round_word(x, sign)
        if f.is_subnormal(after):
            after = 0x80000000 if sign else 0
        assert int(row['gradual'], 16) == gradual
        assert row['active_fpcr'] == '0000000001000000'
        assert row['restored_fpcr'] == '0000000000000000'
        rows.append({'topology': topology, **row,
                     'predicted_exact_pre_round_tiny_with_Float_input_DAZ': f'{before:08x}',
                     'predicted_RN32_then_FZ_with_Float_input_DAZ': f'{after:08x}',
                     'pre_round_tiny_matches': int(row['SDK_FZ'], 16) == before,
                     'RN32_then_FZ_matches': int(row['SDK_FZ'], 16) == after})
assert d['parsed']['original_fpcr'] == d['parsed']['final_fpcr'] == '0000000000000000'
assert len(rows) == 23 and all(r['pre_round_tiny_matches'] for r in rows)
assert sum(not r['RN32_then_FZ_matches'] for r in rows) == 11
result = {'status': 'PASS', 'scalar_cases': len(rows), 'all_gradual_RNE_controls_exact': True,
          'all_local_SDK_FZ_pre_round_tiny_predictions_match': True,
          'RN32_then_FZ_with_input_DAZ_mismatches': 11,
          'local_control_register_restored': True, 'rows': rows,
          'limits': 'Only declared synthetic cases on this local arm64 process. Not a proof of every ARM operation, every private node, or Sausage Fattener mode. Original instrument failure and three separately named successor hypotheses remain unchanged.',
          'files': {str(q): sha(q) for q in [Path(__file__), P/'independent_ftz.py', P/'SYNTHETIC-RESULT.json', P/'SYNTHETIC-EXPANDED-DECLARED-BEFORE.json', P/'SYNTHETIC-SDK-RETRY-DECLARED-BEFORE.json']}}
with (P/'SYNTHETIC-CHECK.json').open('x') as out:
    out.write(json.dumps(result, indent=2)+'\n')
print('SYNTHETIC_CHECK_PASS', sha(P/'SYNTHETIC-CHECK.json'))
