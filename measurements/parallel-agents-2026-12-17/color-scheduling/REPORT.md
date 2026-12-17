# Color smoother evaluation order experiment

Decision: **REJECT_NO_PROMOTION**. Known selection data only; complete raw stereo without alignment, trimming, gain fitting or normalization. No new reference capture or product change.

H0 is accepted H2 raw677. H1 moves only the two Color smoother advances after coefficient emission, preserving target formulas and global32 phase. Its targets therefore use previous-sample control state.

All six H0 recordings reproduce current H2 cached words exactly.

| Case | Baseline RMS | Candidate RMS | Baseline max | Candidate max |
|---|---:|---:|---:|---:|
| grid_F0_C1_G4 | 0.00764697889 | 0.007646978889 | 0.05583369732 | 0.05583369732 |
| grid_F2_C1_G4 | 0.01052671717 | 0.01052671716 | 0.08891165257 | 0.08891165257 |
| grid_F4_C1_G4 | 0.01424050644 | 0.01424050786 | 0.1167428643 | 0.1167428643 |
| grid_F0_C4_G4 | 1.710353186e-05 | 1.710420538e-05 | 0.0001011490822 | 0.0001011490822 |
| grid_F2_C4_G4 | 4.187064233e-06 | 4.317776448e-06 | 6.759166718e-05 | 6.759166718e-05 |
| grid_F4_C4_G4 | 5.615335754e-06 | 6.923608189e-06 | 0.0001028180122 | 0.0003265142441 |

The strict six-record gate requires at least1% improvement in both complete RMS and max for each C25 and no strict regression on any of six. Every failure is retained in RESULTS.json. This is not a listening test or evidence of perceptual equality.

Reproduce using `"/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python" run.py`. Native source, exact patch, compile commands, input hashes and full output WAVs are retained locally.

The first shell launch timed out during build before results; the unchanged script then completed with a longer shell timeout. PROVENANCE-NOTES.json records this infrastructure retry. No candidate variant followed the failed screen.
