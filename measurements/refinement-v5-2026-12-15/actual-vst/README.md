# Actual VST3 verification of v5 idle refinement

The signed, frozen 0.2.4 and 0.2.5 VST3 plugins were rendered with the original
locked plans and inputs. Both versions match all 90 main and 12 odd-block native
recordings **byte for byte in their audio data**: 204 exact comparisons. Their
raw reference metrics also match exactly. This proves that the native validation
results describe the actual VST3 artifact; it does not imply equality to the
reference plugin.

No source/model adjustments, fitting, alignment, latency compensation, startup
removal, or output-level normalization followed the fresh lock. Native files and
all earlier reports are preserved. The generic render host was copied locally
and hash-locked so both stages used the same executable during the rebuild.

## Main independent suite

The 72 audio cases improve RMS in every case. Mean complete-render RMS error falls
68.73%, from 3.6189073e-5 to 1.1315233e-5 FS. Worst sample error stays .005650878 FS.
Maximum error improves in 38 cases, regresses in 14, and ties in 20. The largest
increase among those 14 regressions is 7.4505806e-8 FS; every increase is recorded.
At the 1e-6 maximum-sample tolerance, 18/72 audio cases pass for both versions and
54 still fail. All 18 named-silence controls pass.

| Rate | Audio cases | Mean RMS before | Mean RMS after | Worst sample before/after | Max improved/regressed |
|---|---:|---:|---:|---:|---:|
| 44100 | 24 | 3.3040868e-5 | 7.3886321e-6 | .002819121 / .002819121 | 13/2 |
| 48000 | 24 | 3.3813773e-5 | 8.1149801e-6 | .002994433 / .002994433 | 12/7 |
| 96000 | 24 | 4.1712578e-5 | 1.8442087e-5 | .005650878 / .005650878 | 13/5 |

## Odd host blocks

At 63/65-frame host blocks, all six audio comparisons improve RMS. Mean error
falls 8.84%, from 3.3653908e-5 to 3.0677907e-5 FS. Worst sample error increases
.0026217401→.0026217699 FS (2.9802322e-8). Three cases regress in maximum error;
none pass the 1e-6 criterion. All six named-silence controls pass. These cases reuse
main-suite input files and must not be counted as a second independent dataset.

`REPORT.md`, `max-regressions.json`, and `max-regressions.csv` quantify all 17
main/odd maximum-error regressions, including raw before/after values, absolute
and percentage increases, and worst-sample positions. `results.json` retains every
complete-recording metric and failure. No regression is excused by its small size.

`proof-v024.json` and `proof-v025.json` retain actual/native audio hashes and raw
metric equality. Frozen-before/after manifests retain source, plan, input,
reference, native-output, host, and plugin hashes. Reproduction script:
`tools/validate_idle_vst_v5.py`. Generated WAVs and the copied host executable
remain local artifacts. No hardware connection, installation, or deployment was
performed by this validation.
