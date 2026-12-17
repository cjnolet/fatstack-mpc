# Current-c655 Gain range successor

PASS under the separately prospective practical numeric criteria, with unresolved host-state integration. This is one minimal ±36 dB Gain and exact research inverse backport onto current main raw `c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6`, HEAD `2619a20e27f1f147b53a2ff6c10a71a35fa00341`. Current short-wake helpers, long-idle behavior and remaining DSP are preserved. No product, shared source, Git, device, installation or research data changed.

The previous study's strict any-RMS nonregression gate remains FAILED. This successor also has seven tiny RMS increases. Its distinct practical criteria were written in PROTOCOL.json before compilation/output: Gain0 controls word exact, overlap decoded physical Gain error ≤2e−5 dB, every overlap full-record reference peak/RMS worsening ≤1e−6 FS, and expanded-range improvement with hot failures retained. These tolerances were supplied prospectively, not selected after this run.

The actual native builds and complete raw tests cover 175 selection records plus 12 genuine fresh records. Every sample of each stereo record is scored, including startup, silence, automation and tails. No fitted gain, coefficient fitting, alignment, normalization or trimming was used. Existing data are selection/regression evidence; only the newly generated fresh waveforms and newly captured licensed-reference audio are independent validation of this fixed source.

| Panel | H0 pass ≤1e−6 FS | H1 pass ≤1e−6 FS | Additional result |
|---|---:|---:|---|
| Current-main159 | 53/159 | 53/159 | All159 H0 current-c655 goldens word exact;135 H0/H1 outputs word exact |
| Existing expanded/equal-position16 | 2/16 | 12/16 | All10 static and2 quiet-event pass;4 hot-event failures remain |
| Fresh overlap6 | 6/6 | 6/6 | Both Gain0 negative controls word exact |
| Fresh ±36 static4 | 0/4 | 4/4 | Both signs at48/96k improve |
| Fresh hot ±36 events2 | 0/2 | 0/2 | Both improve, both remain failures |

Correction to inherited old report counting: the current freshly executed 16-record equal-position panel has baseline2/16, as its retained per-record metrics show. The old report's4/16 prose is not used here.

All75 selection records whose Gain remains0 dB are H0/H1 word exact, including all27 benchmark and18 short-wake controls. All159 overlap records satisfy the prospective per-record1e−6FS peak/RMS worsening bound. The largest measured decoded Gain deviation in their complete control schedules is9.5367431640625e−7dB, below2e−5dB. No peak error increases; seven RMS increases peak at1.3143814001602416e−9FS. Every regression is retained in PRACTICAL-GATES.json and RESULTS.json. This does not mean every physical Gain is bitwise representable in both normalized ranges.

The fresh design uses a new seed `202612170136+rate`, stereo multisine/noise with an initial389-frame silence, rates48/96k, static0/±11.3/±36dB, and two hot±36 automation schedules. Source and fresh input/protocol hashes were frozen first; all24 H0/H1 native predictions were then pinned in fresh/PREDICTIONS-BEFORE-REFERENCE.json before first fresh reference capture. Reference captures use only public parameters/audio of the installed licensed VST3 in the existing JUCE offline host. Host commands and output hashes are retained. The host renders both input files for every case; the prospectively indexed intended waveform is scored for each case, and the other host outputs are retained.

Fresh−36 peak errors are1.22e−9 and2.55e−9FS. Fresh+36 peak errors are9.387731552124023e−7 and8.344650268554688e−7FS, so this stronger startup-containing test is close to the1e−6 criterion; do not describe it as wholly bit exact. Fresh hot-event candidate peaks are0.003730982542037964 and0.014225751161575317FS, with RMS0.00015863023500612094 and0.0015686900372586783FS. Broad Color/dynamics errors remain unresolved.

The exact source patch changes only the Gain range, Gain decode and desktop Gain normalized/plain bridge, adding the existing research three-neighbor inverse. Outside the old±24 range, equal normalized endpoints are an explicit capability comparison: baseline reaches±24 while candidate/reference reach±36. Within overlap, schedules are translated to match physical requests without clipping or output correction.

Compatibility remains a blocker to direct replacement. Old normalized automation changes meaning (`.25`:−12→−18dB;`.75`:+12→+18dB). A versioned parameter or explicit state/automation migration is required. This patch does not implement migration; Agent02 owns that distinct question. Plain values use the nearest representable new normalized target, but SDK-only set/get paths, saved-state recall, arbitrary host automation, MPC UI/device ranges and full-wrapper behavior are not established. The desktop source patch is retained but no complete JUCE/VST3 candidate was compiled; actual candidate binary/desktop wrapper parity remains untested. Native source and adapter compilation is real and retains compiler commands in BUILD.json.

Reproduction: use the documented numpy/scipy Python to run `run.py prepare`, `build`, `run` in a fresh copy with an unfrozen output folder; then `fresh.py prepare`, `predict`, `reference`, `evaluate`. Existing frozen folders intentionally refuse preparation overwrite. `summarize.py` computes the practical criteria and complete regression list. `candidate.patch`, H0/H1 sources, build sources/headers/logs, PROTOCOL/FROZEN/RECORDS/RESULTS, complete indexed audio arrays, fresh records/provenance, and FINAL-MANIFEST.json preserve the reviewable evidence. `encoding.cpp`/encoding.dylib are a supplemental actual-SDK encoding diagnostic; its per-schedule result is reported separately from audio scores.
