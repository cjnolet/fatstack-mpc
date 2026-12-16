# Gain range saved-state checks

The actual owned-artifact checks preserve Gain values to small float rounding
errors, with one measured SDK v2 near-zero migration exception. **The declared
blanket 2e-5 dB recall gate fails**: an old +0.000100135803223 dB Gain restores as
+0.000150203704834 dB, a +0.000050067901611 dB change. No tolerance is revised and
no state migration or production source is changed by this study.

The helper loads only newly created private FATSTACK instances. It never loads
the reference plugin, reads user sessions or processes audio. The signed raw209
candidate project is read-only. All frozen source, native/plugin binaries,
metadata and reused public JUCE module objects are unchanged after testing.

## Actual state results

There are 41 Gain positions per source, including both endpoints, off-grid
positions, float neighbors of normalized 0/.5/1, and plain values near zero.
SDK v1 records are mechanically converted from the actual v2 saved chunk by
omitting its normalized words and changing the version field; actual v2 chunks
are unmodified. The SDK host restores each chunk into the actual raw209 native
library. The UI20-to-raw test checks the four common controls only; it does not
claim that a four-parameter raw plugin replaces the 17-parameter enhanced UI.

| Source → raw209 | State format | Exact plain / 41 | Maximum Gain change, dB |
| --- | --- | ---: | ---: |
| raw208 | MPCP v1 | 20 | 2.861022949e-6 |
| raw208 | MPCP v2 | 19 | 5.006790161e-5 |
| enhanced UI20/raw208 | MPCP v1 | 20 | 2.861022949e-6 |
| enhanced UI20/raw208 | MPCP v2 | 19 | 5.006790161e-5 |
| raw209 | MPCP v1 | 37 | 5.722045898e-6 |
| raw209 | MPCP v2 | 41 | 0 |
| actual Mac raw208 VST3 | hosted component/XML state | 19 | 2.861022950e-6 |
| actual Mac raw209 VST3 | hosted component/XML state | 39 | 5.722045902e-6 |

Other common plain controls (Output, Fatness and Color) restore exactly in every
condition. Each source saves nondefault values for those controls. SDK UID CnFs,
both VST3 component/controller CIDs, desktop description UID and all desktop
parameter IDs/names remain stable. All seven factory programs retain exact
Gain=0 dB / normalized .5. Fresh actual desktop instances also begin at Gain=0.

The VST3 tests save and load the actual JUCE-hosted state, retaining component
and controller data. The helper decodes only FATSTACK's own XML inside the saved
component to report exact plain values. These are actual signed-bundle tests,
not a source-linked substitute. Each restored desktop state is recalled five
additional times. Old→new total drift after those repeats reaches
5.722045902e-6 dB. New→new states remain stable after their initial recall.

## Explanation and limitations

SDK MPCP v2 contains both plain and normalized values. The SDK retains the old
normalized word when its newly decoded plain value differs from saved plain by
at most `1e-4*(1+abs(plain))`; otherwise saved plain wins. Near zero, this test can
accept the old normalized position even though widening the Gain range scales
its small nonzero dB value by 1.5. Two cases per old source fail the declared
2e-5 dB gate. MPCP v1 always uses plain and avoids this tolerance exception.
The preserved reports include every case and all low-bit differences.

Desktop XML stores plain float Gain, then restores through normalized mapping.
The changed denominator can alter low bits. These results establish bounded
control recall, not sample-identical session recall. External normalized
automation changes meaning when the same parameter range changes from
−24…+24 to −36…+36 dB; chunk/XML migration cannot repair an automation lane.

The first execution's factory-program test selected Init while the hosted
plugin already reported Init. JUCE hosting skips that same-program request,
leaving the prior edited value. `attempt1-results/` preserves that failed
observation, helper and frozen inputs. The corrected control forces selection
away and back before checking each program, and separately checks a fresh
instance's default. No plugin change was made. Initial host build failure
(missing standard C++ include search path) and its dependency freeze are also
retained. Only the new helper translation unit is compiled; existing public
JUCE host module objects are linked read-only, without any plugin rebuild.

`FROZEN-BEFORE.json` declares the gate and pins all execution inputs before
the final outputs. `RESULTS.json` retains its failure. `STATE-BREAKDOWN.json`
splits formats descriptively without replacing that gate. `run.py` reproduces
the own-artifact test with the original read-only inputs; it exits nonzero for
the declared near-zero failure. `summarize.py` produces the descriptive split
and text-only checkpoint manifest. Generated private saved-state binaries,
host executable/object and all candidate build artifacts remain local.

## Parameter precision audit

The separate `parameter-audit/REPORT.md` verifies that JUCE 8.0.12 stores a
plain float. `AudioParameterFloat::getValue()` re-inverts that plain state, so
the proposed simple `setNormalised(getValue())` replacement repeats the same
inverse as `set(get())` and does not retain original incoming normalized words.
An exhaustive parameter-only check finds a matching ±1 normalized float
neighbor for every plain value generated by `fma(72,n,-36)` over all
1,065,353,217 nonnegative float normalized words in [0,1]. It establishes no
reference arithmetic law and changes no audio implementation.
