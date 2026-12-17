# Independent V22 data audit: PASS

All three read-only audits found no discrepancy in complete stereo, channel, fixed-window peak/RMS, exact-word counts, repeated captures, cache controls, activity/input contracts or the compared producer metrics. The auditor uses direct NumPy reductions and imports no producer metrics, DSP model or plugin. Its source was pinned before the first audio read.

The observation audit checks all six primary pairs; the prefix audit checks all ten primary pairs, eight path contrasts, eight prefix contrasts and four explicitly rounded Float64 interactions. Complete buffers and tails remain included. All original/active cache checks pass. The old exact-isolation failure is independently reproduced: two RIGHT suffix words differ per native repeat at frames 928910 and 935975, peak 2.3283064365386963e-10 FS.

Both roles have word-identical silent-prefix path suffixes. The reference active-prefix suffix contrast remains peak 0.06270307302474976 FS / RMS 0.008245276267967845 FS. This is a public context observation, not private-state ownership or a fix. Every original primary accuracy failure remains recorded.

Both six-record screens reproduce all baseline caches exactly. All six candidate rows fail at least one frozen gate in each screen. The no-control-snap candidate regresses all six full peak and RMS scores; identity-start regresses five peaks and four RMS scores. Their intended screen failures and passing post-runtime audits remain distinct. No rejection is promoted.

All files, metadata/source receipts and runtime package pins checked by each stage are rehashed afterward. The pinned runtime includes the existing 2343-file manifest and package file sets. An initial command invoked the resolved interpreter without its virtualenv; its package guard stopped before NumPy import or any audio read. That attempt is retained, and only the invocation was corrected. The pinned audit source and scientific plan did not change.

This is an independent audit of known selection data, not blind validation. It shares the admitted NumPy/SciPy runtime/decoder and validates the requested metrics rather than every possible metric or private mechanism. No new DSP variant, reference measurement, render, build, product/Git/device action or frozen-packet mutation occurred.
