from pathlib import Path
parent=Path(__file__).resolve().parent
base=parent.parent/'color-targets/run.py'
s=base.read_text()
s=s.replace('Frozen final normalized-coefficient Float storage experiment, known data only.','Frozen Float32 limiter arithmetic experiment, known data only.')
a=s.index("    start = source.index('Coefficients colorFilter(')")
b=s.index("    (OUT/'H0.cpp').write_text(source)",a)
s=s[:a]+'''    start = source.index('    double limit(double value, double normalizedKnee = .9) const {')
    end = source.index('\\n    }\\n};', start)+len('\\n    }')
    old = source[start:end]
    replacement = """    double limit(double value, double normalizedKnee = .9) const {
        // Private Float32 scalar/table arithmetic hypothesis, unchanged table/law.
        const float x = measuredAudioFloat(value);
        const float cap = static_cast<float>(ceiling);
        const float start = cap * std::clamp(static_cast<float>(normalizedKnee), 0.f, 1.f);
        const float span = cap - start;
        if (span <= 0.f) return std::clamp(x, -cap, cap);
        const float magnitude = std::abs(x);
        if (magnitude <= start) return x;
        const float argument = (magnitude - start) / span;
        if (argument >= 8.f) return std::copysign(cap, x);
        const float position = argument * (float(tableSize) / 8.f);
        const auto index = static_cast<size_t>(position);
        const float fraction = position - float(index);
        const float low = static_cast<float>(tanhValues[index]);
        const float high = static_cast<float>(tanhValues[index + 1]);
        const float shaped = std::fma(fraction, high - low, low);
        return std::copysign(std::fma(span, shaped, start), x);
    }"""
    candidate = source[:start] + replacement + source[end:]
''' + s[b:]
s=s.replace("tofile='Float-stored final Color endpoint'","tofile='Float32 limiter scalar and table arithmetic'")
a=s.index("    dump(OUT/'PROTOCOL.json'")
b=s.index("    for model in ['H0','H1']:",a)
s=s[:a]+'''    dump(OUT/'PROTOCOL.json',{'hypothesis':'Evaluate limiter input projection, knee start/span, argument and existing4096 linear table interpolation in Float32, with Float32 FMA interpolation/output. Keep table grid, knee smoothing, ceiling, upstream graph and every other path unchanged.', 'basis':'Accepted measured module boundaries use Float32 samples but limiter internal scalar/table arithmetic is Double; single-precision module arithmetic is a distinct hypothesis from previously rejected analytical Double tanh.', 'prior':'V8 analytical Double tanh replacement already rejected; not repeated. No coefficient/control fit or table-grid change.', 'selection':'Six existing known V22 high-drive records, C25/C100, Fatness0/50/100,96kHz,Gain1. Selection only.', 'gate':'Baseline must reproduce accepted H2 cache words exactly. All outputs finite. Candidate must improve complete RMS >=1% on all three C25 records and not regress complete peak/RMS or numeric passes on any six. Failure stops screen. No promotion from selection alone.', 'primary':'Complete raw stereo; no alignment, fitted gain, normalization or trimming. Post100ms separate diagnostic.', 'not_claimed':'Independent validation, perceptual equality or identified private arithmetic.'})
''' +s[b:]
(parent/'run.py').write_text(s)
