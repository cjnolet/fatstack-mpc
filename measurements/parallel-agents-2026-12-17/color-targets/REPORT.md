# Final Color coefficient storage experiment

**Decision: reject this candidate; keep accepted H2.** Rounding only the final Color target coefficients to Float32 produces small low-Color improvements, but fails the declared minimum improvement and regresses other controls.

The candidate preserves H2's Double RBJ calculation, then rounds its final five normalized coefficients to Float32 before the existing absolute Double interpolation. Audio state, interpolation, initialization, control smoothing, high-pass filters, gains, compressor and limiter remain unchanged. This differs from prior all-Float target math and accumulated coefficient-current models. It uses one general calculation, with no fitted constants, per-setting table or waveform correction.

The starting source is accepted H2, SHA256 `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`, from `/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK/plugins/Fatstack/src/Fatstack.cpp`. The newer V8–V23 reports and current reference-matching policy were consulted. The source-only V23 raw-output-division candidate was not executed or modified.

## Complete raw results

Six existing known selection recordings cover Color25/100, Fatness0/50/100, Gain-normalized1, 96 kHz and block128. Each is 624,000 stereo frames. All six freshly compiled baseline outputs reproduce every accepted H2 cache word exactly: 7,488,000 Float32 channel words. Every candidate output is finite. Scoring retains all original raw frames, without alignment, gain fitting, normalization or trimming. The separate post100ms diagnostic is retained in `RESULTS.json`.

| Fatness / Color | H2 peak FS | Candidate peak FS | H2 RMS FS | Candidate RMS FS | RMS change |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 / 25 | .0558336973 | .0557787418 | .00764697889 | .00764087789 | 0.0798% better |
| 50 / 25 | .0889116526 | .0888172388 | .0105267172 | .0105184908 | 0.0781% better |
| 100 / 25 | .116742864 | .116678953 | .0142405064 | .0142300298 | 0.0736% better |
| 0 / 100 | .000101149082 | .000101685524 | .0000171035319 | .0000171026616 | 0.0051% better; peak regresses |
| 50 / 100 | .0000675916672 | .0000670552254 | .00000418706423 | .00000420300853 | 0.3808% worse |
| 100 / 100 | .000102818012 | .000101864338 | .00000561533575 | .00000563283330 | 0.3116% worse |

The frozen screen required at least 1% improvement in both full peak and RMS on every Color25 case, with no full peak/RMS regression on any of the six records. All three Color25 cases fail the minimum improvement; all three Color100 cases fail nonregression. Neither graph passes the 1e-6 full-peak criterion on any of these deliberately difficult records. The tiny numerical reductions are not perceptual similarity percentages.

Candidate `H1.cpp` SHA256 is `5ba5c8ca66d98a252ef5f3aa03da1f3b5c235e6446e80d4beab156e8872e5847`; complete patch `H1.patch` SHA256 is `708990e5f8cc3b4b44e1010c873179f049a9c0002d5b3e3e3e37a633e0831906`.

## Reproduction and files

Use `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python`. The standalone executor is `run.py`; its stages are `prepare`, `build`, and `evaluate`. Preparation intentionally refuses to overwrite an existing freeze. To repeat preparation, copy the script into a new empty output directory and run the stages there in order.

`PROTOCOL.json` and `FROZEN-BEFORE.json` lock the hypothesis, program, source snapshots and input/reference/cache hashes before build and audio. `BUILD.json` records commands and compiled library hashes. `H1.patch` is the complete source change. `RESULTS.json` retains every case, original raw error, diagnostic window, hash, regression and gate. `audio/H0` and `audio/H1` retain all twelve full stereo WAVs; the name is the zero-based record index in `RECORDS.json`. `build/` contains private source copies, bridge, libraries and compile logs. Final hash checks passed.

These are known selection data, not unseen validation or a blind listening test. Because the screen failed, no broader candidate/reference acquisition, release build, production edit, installation or deployment followed. Both repository checkouts, prior research evidence and installed plugins remain untouched.
