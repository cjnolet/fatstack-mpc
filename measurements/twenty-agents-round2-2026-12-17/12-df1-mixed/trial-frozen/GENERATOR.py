from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'shared'))
import runner
base=(HERE.parent/'shared/baseline.cpp').read_text()
old='    void reset() { x1 = x2 = y1 = y2 = 0; }'
new='''    float colorX1 = 0, colorX2 = 0, colorY1 = 0, colorY2 = 0;
    void reset() { x1 = x2 = y1 = y2 = 0; colorX1 = colorX2 = colorY1 = colorY2 = 0; }

    double processColorMixed(double input) {
        const float x = static_cast<float>(input);
        const double accumulated = c.b0 * double(x) + c.b1 * double(colorX1)
            + c.b2 * double(colorX2) - c.a1 * double(colorY1) - c.a2 * double(colorY2);
        const float y = static_cast<float>(accumulated);
        colorX2 = colorX1; colorX1 = x; colorY2 = colorY1; colorY1 = y;
        return double(y);
    }'''
assert base.count(old)==1
candidate=base.replace(old,new)
old=':filters[ch][stage].process(a[ch][n]);'
new=':stage==2?filters[ch][stage].processColorMixed(a[ch][n]):filters[ch][stage].process(a[ch][n]);'
assert candidate.count(old)==1
candidate=candidate.replace(old,new)
protocol={'name':'Color DF1 float delays/output, double coefficients/accumulation','scope':'Color stage2 only at all rates; HP/audio/arithmetic/roles unchanged; current idle/shortwake and parameter laws unchanged','cast_boundaries':'Input double->float once; four actual float x/y delay states promoted exactly to double per product; original interpolated double coefficients; ordinary left-associated double products/add/add/sub/sub; one final float rounding stored as y1 and returned promoted to double. No FMA, reassociation, saturation or conditional repair. reset clears new states.','acceptance':'All finite; all159 H0 current goldens exact; every complete raw RMS/peak nonregression and no lost1e-6 pass. Any failure rejects.','data':'All159 known selection/regression records. No fitting, fresh reference, alignment, normalization, trimming, or unseen-validation claim.','prior':'Earlier20 #04 double FMA preserved double states; all-float measured kernel rounds coefficients and uses float FMA. Prior sample-accuracy linear simulate mode3 uses float states with double accumulation on HP cascades, so mixed DF1 itself is prior art; this precise general Color-only current-main candidate is a targeted scope test, not novelty of DF1.'}
out=HERE/'trial-frozen'
out.mkdir()
(out/'GENERATOR.py').write_bytes(Path(__file__).read_bytes())
runner.trial(out,candidate,protocol)
