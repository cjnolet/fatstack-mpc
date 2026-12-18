# Rejected analytical Color candidates

These nine source patches reproduce the exact autonomous research processors screened by Root's calibration, fixed-global snap/amplitude-node and unity experiments. All six remain rejected; they are excluded from the product build. Their complete full-waveform/channel errors are in the sibling `AUDIO-SCREENS.json`, with source experiment and family names matching `INDEX.json`.

The archived base is the frozen owned R3 research source, SHA-256 `6e66113dfe8f670ca359e5b346189e0b026bf378902e01045fb37e1cae2c8329`, rather than current product main. The files under `base/` preserve that source, a base copy for observation instrumentation, the public SDK bridge, and math/Gain helpers. The fastapprox helper carries its BSD-3-Clause text. The repository's MIT license applies to the owned project code.

Each patch reconstructs `model.cpp`, `observed.cpp` and `bridge.cpp` from those bases. `observed.cpp` adds an owned control trace; the trace is checked against the separate analytical oracle before the full processor renders audio. These sources use shared formulas and global constants; none contains a measured coefficient table or per-record correction.

To inspect one candidate, copy `base/` to a temporary directory and apply its patch with `patch -p1 -i /absolute/path/to/candidate.patch`. Verify each reconstructed SHA-256 against `INDEX.json`. The checkpoint's archival script applied all nine patches independently in fresh temporary directories, and all reconstructed sources match the exact screened files. Compiled libraries are deliberately omitted.

The bridge retains the historical physical-Gain remap through a 48 dB input transport coordinate before forwarding into the measured 72 dB research model. This is part of reproducing the experiment's declared physical settings; it is not the current product's normalized automation contract. Do not replace current-main transport with it.

Building a reconstructed source additionally requires the public MPC SDK framework/header environment described in the repository. Reproducing commercial-reference comparisons requires the omitted local audio/evidence and a licensed reference plugin. An exact source reconstruction is provenance validation, not a fresh reference render, full scientific replication or release acceptance.

`calibration-*` selects fitted shared physical constants using endpoint diagnostics before waveform rendering. `snap-nodes-*` uses fixed original physical globals, both Color-control stagnation snaps, and the named public amplitude node/clock. `unity-*` is the retained unity follow-up. Follow the sources and their index to distinguish graphs; identical family suffixes across experiments do not imply identical source or outcome.

The three `snap-validation-*` patches additionally preserve the globally calibrated half-decibel/snap candidates. Their 54 full comparison records and failed pre-compilation attempt are retained in the public follow-up metadata. They remain rejected independently of favorable endpoint fits.
