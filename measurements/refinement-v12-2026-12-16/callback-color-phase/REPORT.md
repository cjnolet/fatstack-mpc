# Rejected callback-local Color phase revisit

The candidate fails all five predeclared gates and is rejected. No source is
promoted, retuned or installed. This is a contextual revisit of an older,
unfavorable Color-only clock experiment, not a previously untested formula.

Exactly two canonical209 expressions change: Color target-update and absolute
interpolation phase use the sample offset within the actual process callback
instead of the global frame counter. Coefficient state persists across calls.
First-activation snapping, targets, all arithmetic, gates, other clocks and
parameters are unchanged. `SOURCE-DIFF.patch` retains the full change.

The freshly compiled unchanged-source control and pinned native209 first match
all 822 retained actual H2 recordings exactly, over 1,082,388,776 sample words.
The candidate then uses the same 750 static grid recordings, 36 main automation
recordings and 36 odd-block automation controls. The 32 off-grid settings and
reserved C.067 waveforms remain excluded. All complete raw stereo prefixes,
startup, events and tails participate without fitting, alignment or trimming.

| Frozen gate | Outcome |
|---|---|
| Per-record max/RMS increase <=1e-6 FS and no old peak-pass loss | Fail: 23 records |
| Overall mean RMS nonincrease | Fail |
| Every one of 18 cohort means nonincrease | Fail |
| Delayed 44.1 kHz jump maximum strictly improves | Fail |
| Delayed 44.1 kHz jump RMS strictly improves | Fail |

Overall complete mean RMS changes from `.0003381148003107577` to
`.00033841915598942387` FS. The target maximum changes from
`.967933502048254` to `.9679336212575436` FS; target RMS changes from
`.018129300643019583` to `.018129544252234852` FS. The large transient remains.
All six main automation cohort means regress.

There are 25 strict maximum regressions, 15 improvements and 782 ties; RMS has
45 regressions, 11 improvements and 766 ties. The 78 peak-tolerance passes,
73 combined passes and zero whole-reference exact recordings are unchanged.
Tolerance-pass counts are not sonic-similarity percentages. Every candidate
WAV, full score and failure remains retained with hashes.

The separately frozen [independent audit](../callback-color-phase-audit/REPORT.md)
rechecks all candidate/golden/reference hashes and independently recomputes
every raw/phase metric, cohort, tie, regression and gate, with zero discrepancies.
It verifies recorded native/control parity hashes against retained golden PCM
under the frozen alias rule, rather than rerendering those unretained exact
control arrays. The candidate is a native source prediction, not a new actual
VST3 render or reference recording. No production algorithm or identity claim
follows.
