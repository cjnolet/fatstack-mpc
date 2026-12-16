# Original Color EQ instrument — failed before actual plugin output

This original experiment fails its declared complete LOW output-headroom guard.
The failure is retained without changing its input, source, guard or result.
No actual FATSTACK H2 or Sausage Fattener reference was rendered here.

The owned spectral-analysis controls pass. The unchanged accepted native209
library then generates all 84 predictions, retaining 197,135,072 raw stereo
words. All activity and dual-mono controls pass, but six full-level, immediate
44.1 kHz LOW records exceed the fixed 0.2 FS complete-record bound:

| Color | Complete native peak FS |
| --- | ---: |
| 0 | 0.35267361998558044 |
| 0.125 | 0.35394996404647827 |
| 0.25 | 0.3555321991443634 |
| 0.5 | 0.3594743013381958 |
| 0.75 | 0.35560789704322815 |
| 1 | 0.3542903959751129 |

The original half-level LOW native controls all pass. This is known canonical
native behavior, not reference evidence or a new DSP improvement. Complete
startup samples and all 84 native WAVs remain retained; no favorable held window
replaces the failed complete headroom check.

Source freeze:
`6d6498fbe83d5a275854a3081b99cdf6ad6200c9d55df5d96ba4b7847c45545b`.
Native prediction lock:
`4869d16b4b2890f4e4dc5fa0b940744a06407e3244d7772e91dbc77452d8527d`.
`NATIVE-FAILURE.json` and `native.log` preserve the blocked stage. An earlier
source-parse typo, which executed no input or model calculation, is retained
separately under `preparation-attempt1-syntax`.

The separate [low-level successor](../color-eq-lowlevel/REPORT.md) globally
halves both LOW probe levels at every rate/history/Color. It keeps this original
failure intact and hash-binds it. Its calibration uses only this known native
headroom evidence; no reference data were available to select the change. No
original source, input, prediction, threshold or output was overwritten.
