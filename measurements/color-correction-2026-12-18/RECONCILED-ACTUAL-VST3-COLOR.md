# Reconciled1.0.1 actual Mac VST3 audio parity

The freshly rebuilt, signed ARM64 Mac VST3 reports version1.0.1 in every
manifest. Its executable SHA256 is
`0980e0b5052d99c2472c4edb3f5695ec96276e12ae6c1f5085cf082167cc52ff`.
Strict/deep code signature checks pass before and after ordinary public-plugin
loading. The new canonical source, complete bundle/resources, frozen host,
plans, original inputs and archived references are pinned and reverified.

All **12 complete Color-focus raw output hashes equal the preceding validated
Color-build actual Mac VST3 outputs exactly**. The same12 plan files were copied
byte for byte, with unchanged input/reference bindings and original event/frame
positions. The physical Gain48→72 adaptor and its exact target words remain
unchanged. Manifest checks compare parameter Float32 words, key sets and exact
event positions, retaining the earlier JSON-serialization correction without
repeating its failed assertion.

The12 cases use twelve fresh host processes. All44,529 public latency queries
remain zero, with no changes, compensation, fitted delay, waveform shift,
normalization, gain fitting or omitted startup/tails. Actual process-block/event
counts match their plans. All reference metrics reproduce the preceding
actual-artifact phase, including exact weak prime/Color-transition/late windows
and the retained small full-timeline startup/tail differences.

The sibling Gain phase additionally proves all **42 complete Gain output hashes
equal its preceding actual-build outputs exactly**. Its221,298 latency queries
remain zero. Together, all54 complete actual-plugin outputs preserve their raw
words across the release-history/UI reconciliation; all265,827 public latency
queries are zero. The output/metadata footprint is about260MiB, below500MiB.

This proves audio parity of the tested rebuilt1.0.1 artifact with the previously
qualified Color implementation. It does not establish global sample identity:
the prior Gain maximum-wake residual and broader reference discrepancies remain.
Version1.0.1 is an unreleased reconciliation; this phase publishes no release,
changes no installed plugin/device, and modifies none of the preceding test
artifacts or immutable1.0.0 release assets.

PREPARED and ACTUAL-PROTOCOL-PREPARED preserve the protocol prepared before
sign-ready; FROZEN-BEFORE records the source/artifact/data hashes only after the
parent's explicit sign-ready handoff. EXPECTED-PREVIOUS-ACTUAL pins the exact
previous result used for each raw-output equality check.
