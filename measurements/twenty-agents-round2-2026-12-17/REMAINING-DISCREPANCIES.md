# Remaining discrepancies at current main2619a20e

The current27-record matched-Gain0 benchmark has3/27 complete recordings below1e-6FS peak error: Fatness0/Color0 at each sample rate. These figures are numerical differences, not listening-test audibility ratings. Primary scores retain every stereo frame and startup/tail; no alignment or output gain was fitted.

| Fatness / Color | 44.1k RMS FS | 48k RMS FS | 96k RMS FS |
|---|---:|---:|---:|
|0 /0|1.08e-8|1.09e-8|1.08e-8|
|0 /25|4.77e-5|8.77e-5|5.22e-3|
|0 /100|1.65e-6|1.51e-6|1.57e-6|
|50 /0|1.27e-6|1.22e-6|1.23e-6|
|50 /25|7.70e-5|7.52e-5|7.94e-3|
|50 /100|2.59e-6|2.70e-6|2.92e-6|
|100 /0|9.09e-7|6.90e-7|6.49e-7|
|100 /25|1.45e-4|1.00e-4|1.03e-2|
|100 /100|3.47e-6|3.50e-6|3.76e-6|

Color25 at96k is a particularly large remaining gap: this benchmark peaks at0.07713FS with Fatness100. The new independent callback diagnostic confirms substantial errors on a different fresh waveform (RMS0.00690–0.01324FS) and bit-identical reference waveforms across callback sizes31/64/96/127/128/129 and repeats. Callback packing therefore does not explain those tested failures.

Gain currently spans±24dB versus the reference's measured approximately±36dB. Experiment01's minimal wide-range candidate passes its separate prospective engineering gates and all four fresh endpoint statics, but both fresh hot automation recordings still fail1e-6FS peak. Seven tiny overlap RMS increases remain explicitly retained; the old strict gate remains failed. Range migration cannot currently preserve the meaning of existing normalized host automation under an unchanged parameter identity/range. Experiment02 validates an offline preconstruction migration primitive, not a drop-in host solution.

Compressor/Color interactions and automation history remain unresolved. Simple filter ordering, global bandwidth retuning, constant-Q, and several precision/realization substitutions have not provided a general correction. Silence-reentry microchanges do not produce a material improvement in this study. See the twenty experiment reports for exact scope and preserved failures.

Source: shared/DATASETS.json and independently rescored H0 arrays in03-constant-q/trial; AUDIT.json records the numerical audit. All previously known records are selection/regression data, not new unseen validation. Only the explicitly prospectively captured fresh Gain and callback datasets are new independent measurements this round.
