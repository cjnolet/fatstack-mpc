# Closed short-prefix neutral analysis

The neutral arm matches the reference exactly, including both Float32 channel
words, throughout the first 20 ms and first 100 ms after onset at **all eight
prefix lengths and both fresh repeats**. H0 and H2 neutral outputs are also
word-exact across all sixteen complete recordings. This isolates an important
negative control: the large short-prefix automation discrepancy is absent when
Fatness and Color are held at zero and Gain at nominal 0 dB through the same
eleven event boundaries.

All 48 H0/reference and all 48 H2/reference complete raw comparisons remain
primary in `PRIMARY-RESULTS.json`. Each includes stereo and individual channels,
the original Q fixed windows and event intervals, and original-coordinate peak,
first numeric, and first word witnesses. No shift, fitted gain, normalization,
padding, endpoint replacement, model, or threshold selection was performed.
The exact unchanged Q metrics source is hash-pinned in `SOURCE-FROZEN.json`.

## All neutral conditions

Values below describe both H0 and H2, and both A and B repeats. First 20 ms and
first 100 ms have zero peak and RMS error and are word-exact in every row.

| Silent prefix, frames | Complete peak error FS | Complete RMS error FS |
| ---: | ---: | ---: |
| 0 | 5.960464477539063e-8 | 1.5744147581426704e-10 |
| 256 | 5.960464477539063e-8 | 1.5737121933192593e-10 |
| 8192 | 5.960464477539063e-8 | 1.552388621629176e-10 |
| 32768 | 5.960464477539063e-8 | 1.4914731247049798e-10 |
| 44032 | 5.960464477539063e-8 | 1.4658510664373854e-10 |
| 44288 | 5.960464477539063e-8 | 1.465283995759347e-10 |
| 65536 | 5.960464477539063e-8 | 1.4203948242388266e-10 |
| 353024 | 5.960464477539063e-8 | 1.0539397285869688e-10 |

The complete neutral recordings are not word-exact to the reference. Nonempty
silent prefixes contain the reference's approximately -1e-18 FS floor versus
owned zero. The later complete peak is at construction-relative live frame
129213, RIGHT channel, at every prefix. Larger silent prefixes also change the
complete RMS denominator. No complete record is replaced by its exact onset.

## Original and Gain-only context

Complete raw peak/RMS errors in FS are below. Every condition includes both
repeats in the JSON; A and B results agree exactly. The original and Gain-only
arms and their earlier cached reference recordings were retained unchanged.

| Prefix | Original H0 peak/RMS | Original H2 peak/RMS | Gain-only H0 peak/RMS | Gain-only H2 peak/RMS |
| ---: | ---: | ---: | ---: | ---: |
| 0 | .00692087412 / .000369272368 | .00692087412 / .000369272368 | .00159075856 / .0000392912925 | .00159075856 / .0000392912925 |
| 256 | .726357520 / .0179074703 | .726357520 / .0179074703 | .209021650 / .00502445858 | .209021650 / .00502445858 |
| 8192 | .967933502 / .0267033487 | .967933502 / .0267033487 | .344280196 / .00837450897 | .344280196 / .00837450897 |
| 32768 | .967933502 / .0256555133 | .967933502 / .0256555133 | .344280196 / .00804589450 | .344280196 / .00804589450 |
| 44032 | .967933502 / .0252147765 | .967933502 / .0252147765 | .344280196 / .00790767385 | .344280196 / .00790767385 |
| 44288 | .967933502 / .0252050220 | .00856757164 / .000469793600 | .344280196 / .00790461473 | .0000762343407 / .0000132033792 |
| 65536 | .967933502 / .0244328628 | .00856757164 / .000455401410 | .344280196 / .00766245580 | .0000762343407 / .0000127988919 |
| 353024 | .967933502 / .0181293006 | .00856757164 / .000337910016 | .344280196 / .00568557872 | .0000762343407 / .00000949683878 |

The Gain-only first 20/100 ms become word-exact for H2 at prefixes 44288, 65536,
and 353024. The shorter nonzero-prefix transients remain unchanged. The original
combined arm still has Color and other remaining error even in the improved
long-prefix H2 conditions. No further graph was selected from this analysis.

## Secondary construction-defined correspondence

After complete primary results were written, each role's known live suffix was
compared to that same role's prefix-353024 suffix at the declared construction
coordinates. All neutral complete suffixes are word-identical across prefixes
separately for H0, H2, and reference. The two live-243 samples are always
[-0.027243709191679955, 0.24333864450454712] FS. This is a specified input
construction correspondence, not an estimated alignment or latency result.

These observations constrain public-control interactions in this stimulus. They
do not uniquely identify reference internal Gain smoothing, HP state, control
clocks, filter coefficients, or private stage topology. In particular, they do
not resolve the separate held low-Color/96 kHz discrepancy, and do not establish
whole-plugin sonic identity.

## Execution and retained export correction

The acquisition's five frozen stages completed before a separate Root analysis
GO. Both 48-output native prediction locks predate the new reference runs;
actual H2/native parity, all 32 original reference/cache controls, all 24 fresh
A/B pairs per role, runtime inventory, and newly compiled host provenance pass.
The analysis ran once and stopped after 96 primary, 48 H0/H2, and 144 secondary
comparisons. `COMPLETE.json` pins the original outputs.

The first compact exporter used `prefix` for both the numeric condition and a
window field. Its original bytes remain intact. `compact_metadata.py` derives
`CONDITION-METRICS-CORRECTED.json` solely from completed primary JSON, retaining
the numeric prefix and naming the window `silent_prefix`. Its own frozen
correction and completion receipts are additive. Primary metrics, waveform
outputs, equalities, secondary diagnostics, and scientific execution were not
changed or repeated.
