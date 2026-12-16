# Automation localization: independent completed-data review

All8 full stereo pairs and all432 full/window/event/channel metric rows were independently recomputed. Recorded metric/witness mismatches: 0. No producer analysis module was imported and no new audio was rendered.

| Repeat | Arm | Full peak error FS | Full RMS error FS | Error/reference RMS dB | Peak frame/channel |
| --- | --- | ---: | ---: | ---: | --- |
| A | original | 0.967933502 | 0.01812930064 | -26.022645 | 353175/1 |
| A | color_held_0 | 0.9631116893 | 0.01805957142 | -26.082353 | 353186/1 |
| A | gain_held_0dB | 0.3575015664 | 0.004415779552 | -36.758235 | 353251/1 |
| A | fatness_held_0 | 0.3472195361 | 0.005729161901 | -32.60765 | 353267/1 |
| B | original | 0.967933502 | 0.01812930064 | -26.022645 | 353175/1 |
| B | color_held_0 | 0.9631116893 | 0.01805957142 | -26.082353 | 353186/1 |
| B | gain_held_0dB | 0.3575015664 | 0.004415779552 | -36.758235 | 353251/1 |
| B | fatness_held_0 | 0.3472195361 | 0.005729161901 | -32.60765 | 353267/1 |

Native/cache, all8actual/native, all4reference-repeat and both1e-9reference-cache gates were independently recomputed from recorded WAV samples; see SUMMARY.json for every result.

Holding Color0 leaves the large original residual. Holding Gain0dB or Fatness0 changes the early residual substantially. These interventions also change startup, drive, compression/EQ/knee and nonlinear history; they do not isolate HP, a smoother or any private stage. Every repeat, channel, fixed window and event interval is retained in the machine-readable outputs.

The remaining four factorial hold combinations can be proposed to test public-control interactions. No arm is selected as a product fix. All samples retain original positions/levels and complete EOF; no alignment, trim, fitted gain/delay, normalization or floor subtraction.
