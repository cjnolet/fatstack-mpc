# Automation localization: independent completed-data review

All10 full stereo pairs and all540 full/window/event/channel metric rows were independently recomputed. Recorded metric/witness mismatches: 0. No producer analysis module was imported and no new audio was rendered.

| Repeat | Arm | Full peak error FS | Full RMS error FS | Error/reference RMS dB | Peak frame/channel |
| --- | --- | ---: | ---: | ---: | --- |
| A | original | 0.967933502 | 0.01812930064 | -26.022645 | 353175/1 |
| A | fatness_color_held | 0.3442801964 | 0.005685578721 | -32.696546 | 353267/1 |
| A | fatness_gain_held | 0.01021569967 | 0.0004800739742 | -49.722652 | 481315/1 |
| A | color_gain_held | 0.3456543088 | 0.004269482745 | -36.987096 | 353249/1 |
| A | all_controls_held | 5.960464478e-08 | 1.053939729e-10 | -182.64657 | 482237/1 |
| B | original | 0.967933502 | 0.01812930064 | -26.022645 | 353175/1 |
| B | fatness_color_held | 0.3442801964 | 0.005685578721 | -32.696546 | 353267/1 |
| B | fatness_gain_held | 0.01021569967 | 0.0004800739742 | -49.722652 | 481315/1 |
| B | color_gain_held | 0.3456543088 | 0.004269482745 | -36.987096 | 353249/1 |
| B | all_controls_held | 5.960464478e-08 | 1.053939729e-10 | -182.64657 | 482237/1 |

All-held neutral first100ms both channels word-exact by repeat: {'A': True, 'B': True}

Native/cache, all10actual/native, all5reference-repeat and both1e-9reference-cache gates were independently recomputed from recorded WAV samples; see SUMMARY.json for every result.

The all-held neutral control and each two-held trajectory remain complete-chain public-control interventions. First100ms neutrality and every remaining residual are reported from full fixed windows; changed drive/startup/process context prevents a unique HP/smoother/private-stage attribution. Every repeat, channel, window and event interval is retained.

These four factorial hold combinations complete the missing public-control masks alongside a new original anchor. No arm is selected as a product fix. All samples retain original positions/levels and complete EOF; no alignment, trim, fitted gain/delay, normalization or floor subtraction.
