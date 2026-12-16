# Existing three-knob benchmark triage

The large errors separate into a retained low-Color response and a brief first-activation/automation burst. Color25 is a macroscopic problem in this benchmark. A high-Fatness compressor discrepancy alone cannot explain it.

This read-only study froze its script, selection, metrics and 402 retained dependencies before calculations (`FROZEN-BEFORE.json`, SHA256 `6cf22d14aa2184da4c6de7a08ebc83cb48168045592ba64547128218a5c41f39`). It analyzed all786 main grid/automation scores and independently reread84 selected complete raw pairs. Every selected whole peak/RMS reproduces the published benchmark. No holdout row entered calculations and no holdout WAV was opened. Existing published holdout aggregates and selected-row text were visible in the handed-off report; they were not used for fitting or probe selection. All plans, metadata, actual parameter readbacks, complete raw scores and failures remain in `RESULTS.json`.

## Retained Color25 response

All27 static-grid conditions with error above .01FS have Color25%. All150 Color0 grid conditions have maximum error at most `7.659196853637695e-5`FS; none exceeds .001FS. Color25 has73/150 conditions above .001FS and zero1e-6 peak passes. Those are the predefined grid slices, not a setting selected from the sealed off-grid cohort.

| 96k fixed setting | Immediate complete peak/RMS FS | Delayed complete peak/RMS FS |
|---|---:|---:|
| F100/C25/G+36dB | .116742864 / .0142405064 | .003855795 / .0002877816 |
| F0/C25/G+36dB | .055833697 / .0076469789 | .001593351 / .0001523586 |
| F100/C25/G0dB | .077133238 / .0102679925 | .002822280 / .0002041820 |
| F100/C0/G+36dB | .000048161 / .0000013327 | .000020325 / .0000008568 |

For immediate F100/C25/G+36,49.19% of squared error occurs in the right-key interval2.5–3.25s and28.87% in the left-key interval3.4–4.15s. The .116742864FS maximum is at liveframe240959,2.50998958s, within the right key near the first sparse transient. The error remains large after the first100ms. F0 and Gain0 comparisons retain the same Color25/history concentration. This supports investigating Color's retained startup-conditioned transfer and its interaction with nonlinear stages. It does not identify a coefficient update law or exclude a smaller concurrent compressor error.

The whole grid's worst peak at44.1/48/96k changes from `.01307595/.01093823/.11674286` with immediate audio to `.00104386/.00121033/.00385579` with delayed audio. The history intervention is therefore broader than one reported maximum. Complete raw accuracy scores still include all prefixes and startup.

## Brief 44.1k delayed jump burst

`main-r44100-delayed/automation_jumps` has maximum `.967933502048254`FS at liveframe151. FATSTACK right is `.9876109957695007` while reference right is `.01967749372124672`. The last early request is liveframe65, so the maximum is86frames after it. Early requests occur at1,31,63,64,65; their public normalized triples and exact host splits are retained.

The first100ms contains99.9667046% of this record's squared error. After that window, the remaining raw maximum is `.008567571640014648`FS. The full peak/RMS remains the primary failure; the diagnostic partition does not trim it from scoring.

Block segmentation is materially involved in delayed first activation. For the same44100 delayed jump record, block63 versus128 changes FATSTACK by maximum `1.0025522038340569`FS and the reference by `.32376184687018394`FS. For immediate44100 jumps, FATSTACK is byte-identical across blocks and reference maximum is approximately3.13e-12FS. Other delayed automation also changes both products strongly at44100. At48/96k, selected delayed block comparisons leave FATSTACK byte-identical but change reference by up to .0911/.2599FS respectively. Thus universal host-block invariance would be an incorrect reference contract. Each model must match the corresponding recorded block/history.

This evidence prioritizes a controlled first-wake/host-split investigation for the44100 jump burst. It does not prove whether the unobserved cause is Color first-wake snapping, another stage's activation timing, or their interaction. Purely moving scalar compressor precision cannot be assumed to fix it.

## Next bounded work

The proposed first Color own-wake timing trial is reviewed separately in `WAKE-TRIAL-REVIEW.md`. Keep its startup question separate from the persistent96k Color25 question. Preserve the frozen C1 direct-isolation work unchanged. After its gates are interpreted, a separately declared direct Color25 instrument could address the setting dominating the grid, with fresh guard proof rather than a coefficient table. Do not consume32off-grid settings or reserved C.067 dense outputs for tuning.

No new audio, model, build, production/UI/Git change or device operation occurred here.
