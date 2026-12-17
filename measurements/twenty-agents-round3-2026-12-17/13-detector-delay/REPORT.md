# Experiment 13: half-sample averaged detector scheduling

Rejected by both prospective screens. All 159 complete raw stereo records were actually compiled/rendered for H0 and H1; all 159 current-main H0 goldens reproduced exactly and every output is finite.

Prior review found the assigned previous-frame detector recurrence duplicates the v10 previous-envelope clock graph: with zero initial state and fixed attack/release, advancing the follower on the previous level yields the previous current-input envelope. `startup-planning/envelope_clock.py` and `RELEASE-CLOCK-REPORT.md` already reject that graph conditionally on retained 44.1 kHz startup scalar constraints (no native waveforms there). Before freeze, the parent was informed of a distinct bounded hypothesis: use the arithmetic mean of current and previous linked detector levels. This conventional two-tap detector FIR introduces half-sample detector integration while adding no audio buffering or latency. It is not represented as the original one-sample test or proprietary state identification.

The previous linked Double level starts at zero, resets to zero, updates unconditionally for every processed frame, and persists across callbacks and all compressor gate transitions. The mean drives the unchanged envelope recurrence. Current audio uses current envelope/reduction/current threshold. Control smoothing, short-wake and idle helpers, makeup, 17 parameters, wrapper32 latency, source audio indices and defaults remain unchanged. No fitting, tuning, gain normalization, alignment, trimming or reference acquisition occurred.

| Full-record measure | Result |
|---|---:|
| RMS improved / regressed / unchanged | 1 / 80 / 78 |
| Peak regressed | 70 |
| Strict failing records | 80 |
| Peak ≤1e-6 FS H0 / H1 | 53 / 53 |
| Lost 1e-6 passes | 0 |
| Maximum RMS error increase | 0.035745222711243758 FS |
| Maximum peak error increase | 0.11561733484268188 FS |
| Meaningful joint improvement indices | [] |
| Exact silence controls | 18/18 |
| Engineering screen | FAIL |

The strict screen fails on every listed RMS/peak increase; the engineering screen fails its maximum 1e-6 FS increase criterion and its required ≥1% joint RMS/peak improvement on a nonsilent H0 RMS>1e-5 FS record. No promotion is justified.

`run.py` is the exact outer script, its SHA256 is prospectively pinned in `trial/PROTOCOL.json`. `trial/FROZEN-BEFORE.json` freezes protocol, sources, patch, all inputs/reference/goldens, strict runner and bridge before build/output. `trial/H1.patch` contains the complete mechanism change; `H0.cpp`/`H1.cpp` are exact sources. `BUILD.json` retains strict compilation commands and library hashes; both build trees/logs/libraries are retained. `RECORDS.json` enumerates all 159 records. `RESULTS.json` retains every metric/hash; `METRICS-INDEX.csv` maps every record to complete losslessly compressed native H0/H1 stereo arrays. `ALL-REGRESSIONS.json` and `.csv` retain all 80 failures without exclusions. `ENGINEERING-SCREEN.json` retains the additional prospective screen. Compressed arrays use verified SHA256 content-addressed hard links to the shared lossless store.

Known shared159 recordings provide selection/regression evidence, not independent validation. No fresh reference, wrapper/MPC parity, CPU or listening assessment was performed; rejection makes release validation unnecessary. No product, Git, device or installation changes occurred.
