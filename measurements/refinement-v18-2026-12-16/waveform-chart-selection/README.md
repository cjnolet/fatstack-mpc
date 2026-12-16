# Accepted Fatstack209 waveform selection — metadata only

This is an explicit posthoc worst-case selection from all930 completed records. No waveform has been decoded or newly rendered. All930 peak/RMS rankings remain in the two CSV files.

| Example | Complete peak error FS | Complete RMS error FS | Relative RMS dB | Peak witness |
| --- | ---: | ---: | ---: | --- |
| largest_complete_peak_and_RMS_stress | 0.967933502048 | 0.018129300643 | -26.0226446039 | frame353175 RIGHT, 8.0085034s |
| ordinary_controls_reference_example | 8.82148742676e-05 | 6.57980666255e-06 | -96.9938159691 | frame163251 LEFT, 3.4010625s |
| nonextreme_controls_known_lowColor_discrepancy | 0.0598739981651 | 0.00793755245982 | -35.399372057 | frame312015 RIGHT, 3.25015625s |
| largest_static_grid_RMS_extreme_gain | 0.116742864251 | 0.0142405064409 | -34.4571477674 | frame240959 RIGHT, 2.50998958s |

There are genuinely large residuals in the worst automation case and in some96k static low-Color settings. The centered48k example is much closer. These chosen records do not establish the distribution of real-music audibility. The corpus is synthetic; no real-music example is available in this930.

SELECTION.json retains exact initial normalized controls, complete event vectors, rate/block/history/prefix, complete/per-channel/window metrics, original input/H0/reference paths and inherited hashes, full peak witness and source manifests. H0 is accepted raw209 only, proven byte-equivalent to the cached original actual Desktop0.2.9 recordings. The enhanced MPC wrapper and new composition candidate are outside this selection.

Root should plot complete frame0…EOF raw data with original stereo positions and levels. No alignment, trimming, normalization, fitted gain/delay or correction. A labelled local zoom can explain a peak but does not replace the full waveform. Peak-error time is a residual witness, not measured latency.
