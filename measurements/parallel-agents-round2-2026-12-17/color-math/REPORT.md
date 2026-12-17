# Float32 Color trigonometric nodes

**Decision: REJECT_NO_PROMOTION.** Isolating Float32 trigonometric argument/results worsens all six complete RMS errors. No production, installed plugin, device, Git or prior research files changed.

## One fixed source hypothesis

Accepted sonic H2 is the baseline, SHA256 `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`, from checkpoint `477e169d3e50e6c0e25e72000a6c676b5c121bb9`. This is a research comparison against H2, not a claim that H2 equals current remote main.

H1 computes the inherited Double angular frequency `w`, projects only the trigonometric argument to Float32, calls the Float32 overloads of `std::sin` and `std::cos`, then promotes their results to Double. The original Double `w` remains in the bandwidth argument. Amplitude, `sinh`, normalization, interpolation, filter state, clocks, first wake, all other stages and all constants remain unchanged.

This isolates one plausible source of low-frequency pole/zero sensitivity. The bounded prior search covered tools and V8/V12/V16/V22/V23 reports. Prior all-Float target graphs and separate Float32 amplitude/final-coefficient storage graphs were rejected, but this isolated trig-node graph was not found. The search does not establish exhaustive novelty. No constant, transfer, endpoint, history table, delay or output gain was fitted.

## Complete raw stereo results

Six previously known V22 selection records cover 96 kHz, block128, Gain-normalized1, Color25/100 and Fatness0/50/100. All six newly compiled H0 buffers exactly reproduce their accepted cached H2 output: 7,488,000 Float32 channel words. Candidate output is finite throughout. All624,000 stereo frames per recording enter the primary scores. No alignment, normalization, fitted gain, compensation or trimming is used. Separate post100ms diagnostics remain in RESULTS.json.

| Fatness / Color | Baseline peak FS | Candidate peak FS | Baseline RMS FS | Candidate RMS FS | RMS change |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 / 25 | 0.055833697319 | 0.056029498577 | 0.0076469788903 | 0.0076683848363 | 0.279927% worse |
| 50 / 25 | 0.088911652565 | 0.089230537415 | 0.01052671717 | 0.010555822519 | 0.27649% worse |
| 100 / 25 | 0.11674286425 | 0.11698696017 | 0.014240506441 | 0.014278515645 | 0.266909% worse |
| 0 / 100 | 0.00010114908218 | 0.00010126829147 | 1.7103531864e-05 | 1.7103994104e-05 | 0.0027026% worse |
| 50 / 100 | 6.7591667175e-05 | 6.7293643951e-05 | 4.1870642326e-06 | 4.1887585762e-06 | 0.0404661% worse |
| 100 / 100 | 0.00010281801224 | 0.00010228157043 | 5.6153357541e-06 | 5.6164602548e-06 | 0.0200255% worse |

Every Color25 complete RMS worsens by approximately0.267–0.280%, and every Color100 RMS worsens by0.0027–0.0405%. Four maximum errors regress and two improve. Numeric1e-6 passes remain0/6. Every Color25 target fails its >=1% peak-and-RMS improvement requirement, and all six cases fail strict nonregression because all six RMS errors increase. The failed graph receives no broader testing or rescue variant.

This rejects the declared mixed-precision graph on the declared screen. It neither identifies the proprietary coefficient calculation nor excludes all possible Float32 trig/control/filter combinations. These numerical error percentages do not measure audible similarity.

## Evidence and reproducibility

`run.py prepare` freezes one source/protocol before build/audio and refuses to overwrite its existing freeze. `run.py build` compiles private H0/H1 with strict CLT-O3 flags. `run.py evaluate` completes all baseline cache-word checks before any candidate output, retains all twelve complete WAVs under `audio/`, then checks frozen dependency hashes again. Use `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python` with NumPy and SciPy. Copy the source program into a new empty directory before repeating preparation; existing source paths/data must remain available.

`H1.patch` is the entire candidate change. `PROTOCOL.json`, `FROZEN-BEFORE.json`, `BUILD.json`, `RECORDS.json`, `BASELINE-PARITY.json` and `RESULTS.json` preserve the source, input/reference/cache dependencies, compiler commands, library hashes, exact containment and all scores. No new reference recording or reserved/sealed data was accessed.

H1 source SHA256: `8bf4f85a3803f2e2606ea0d2b27a4488382832bc02a53ec98b42d5bd555cec9c`.
H1 patch SHA256: `27bfe4d50d126918ec9991b67b142907b2f7ab5f2a5b6bf3c8f46a5ae12c9f92`.
