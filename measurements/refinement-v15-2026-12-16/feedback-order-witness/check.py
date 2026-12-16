"""Known-witness arithmetic, not an identification or a source candidate."""
from pathlib import Path
from fractions import Fraction
import hashlib
import importlib.util
import json

HERE = Path(__file__).resolve().parent
MATH = HERE.parent.parent / 'refinement-v12-2026-12-16/color25-instrument/instrument_math.py'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    declaration = json.loads((HERE / 'DECLARED-BEFORE.json').read_text())
    assert declaration['script_sha256'] == sha(__file__)
    assert declaration['math_sha256'] == sha(MATH)
    spec = importlib.util.spec_from_file_location('owned_rounding', MATH)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    a1, a2 = 0xbffec476, 0x3f7d8cdc
    y1 = m.B(Fraction(11212327, 2**55))
    y2 = m.B(Fraction(14249349, 2**55))
    observed = 0x2f7a5b5a
    old = m.fma(a2 ^ 0x80000000, y2, m.mul(a1 ^ 0x80000000, y1))
    alternative = m.fma(a1 ^ 0x80000000, y1, m.mul(a2 ^ 0x80000000, y2))
    assert old == 0x2f7a5b5e
    out = dict(
        status='KNOWN_ONE_STEP_ARITHMETIC_ONLY',
        a1_hex=hex(a1), a2_hex=hex(a2), y1_hex=hex(y1), y2_hex=hex(y2),
        observed_hex=hex(observed), old_DFI_hex=hex(old), TDF2_zero_input_hex=hex(alternative),
        old_matches=old == observed, alternative_matches=alternative == observed,
        old_word_distance=abs(m.rank(old)-m.rank(observed)),
        alternative_word_distance=abs(m.rank(alternative)-m.rank(observed)),
        limitation='Denominator words came from the previously rejected DFI necessary box. '
                   'They are not established reference coefficients or a complete TDF2 search. '
                   'One matching witness cannot establish a kernel, state, input, forcing or sonic identity.',
        no_new_audio_fit_build_or_runtime_change=True,
        declaration_sha256=sha(HERE / 'DECLARED-BEFORE.json'))
    with (HERE / 'RESULTS.json').open('x') as stream:
        stream.write(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
