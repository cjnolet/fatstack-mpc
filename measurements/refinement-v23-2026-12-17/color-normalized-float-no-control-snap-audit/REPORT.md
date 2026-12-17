# Independent six-record no-snap composition audit

Independent recomputation passes. The candidate remains **REJECTED**: all six full-record peak and RMS errors regress, and all three C25 records also fail both required 1% improvement gates. The prior accepted H2 runtime is unchanged.

The auditor is byte-identical to the previously reviewed rawFloat auditor except the packet-directory and freeze-hash literals. Source/result metadata and the declared Python runtime/file set were pinned before any PCM read. All full stereo buffers, both channels, declared windows and entire tails were used with original levels; no alignment, trim, gain fit or correction. Fresh H2 baseline words and all original metric dictionaries match exactly for all six records. Every producer metric dictionary, raw/file hash, cache flag and gate recomputes exactly.

| Record | H2 peak | Candidate peak | H2 RMS | Candidate RMS |
|---|---:|---:|---:|---:|
| main-r96000-immediate/grid_F0_C1_G4/probe.wav | 0.05583369732 | 0.1157202721 | 0.00764697889 | 0.01599277829 |
| main-r96000-immediate/grid_F2_C1_G4/probe.wav | 0.08891165257 | 0.1846442819 | 0.01052671717 | 0.02198470937 |
| main-r96000-immediate/grid_F4_C1_G4/probe.wav | 0.1167428643 | 0.2453887146 | 0.01424050644 | 0.02961070668 |
| main-r96000-immediate/grid_F0_C4_G4/probe.wav | 0.0001011490822 | 0.0001847743988 | 1.710353186e-05 | 2.11682883e-05 |
| main-r96000-immediate/grid_F2_C4_G4/probe.wav | 6.759166718e-05 | 0.0003030002117 | 4.187064233e-06 | 1.568786074e-05 |
| main-r96000-immediate/grid_F4_C4_G4/probe.wav | 0.0001028180122 | 0.0004912912846 | 5.615335754e-06 | 2.006395661e-05 |

All 18 failed gates agree with the fixed producer assessment. The candidate-stage error is the expected strict scientific screen assertion; the final source/runtime audit passed. All four stage GO/audit links, build source/bridge/library/log hashes, fresh baseline dependencies, correct model compile receipts and complete retained failure outputs pass metadata checks.

No producer module was imported, no library or plugin was loaded, and no model, new reference, production edit or device action occurred. All original failures remain preserved.
