# Owned public host lifecycle qualification

Source inspection of OfflineRender.cpp confirms `create()` calls JUCE `format.createInstanceFromDescription`, and `auto plugin=create()` is inside the per-input render loop (lines272/276). Each input receives applyParameters, prepareToPlay and reset (282–286), then releaseResources (347) and destruction of the local unique pointer at loop end. This establishes a fresh plugin instance per input, not merely reset of one reused instance.

Inputs are sorted lexically (246–247), so the four-file order is both/early/late/zero in each independently launched batch. The VST format object/process remains shared within a batch. ScopedNoDenormals is present around each processBlock; the source does not establish fresh process-global/module state around each constructor/prepare/destructor. Exact repeats in the same file order alone would not rule out a deterministic cross-file global-state effect.

The later independent data audit therefore separately checks E/Z beforeEARLY, L/Z beforeLATE and B/E beforeLATE. All18 role/batch/pair stereo prefix comparisons are word-exact, with max/RMS0. This supplies the required observed matched-prefix evidence; it does not prove identity of unobserved private state or order independence. No new render, frozen source change, FP-state measurement or model correction was performed.

The inspected owned source SHA-256 is `c81f3869ffac099310134d8da7080adcd07a2f02ee7c2871c91a54d92e438653`; the pinned host artifact is `245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341`. The lifecycle claim is source inspection, not binary/disassembly inspection.
