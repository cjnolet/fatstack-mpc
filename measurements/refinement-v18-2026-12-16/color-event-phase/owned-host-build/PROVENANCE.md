# Owned measurement-host provenance — source review only

The old frozen host is retained unchanged at
`measurements/refinement-v6-2026-12-15/unseen-full-plugin/frozen-host/FatstackRender`,
SHA-256 `245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341`.
The owned V6 validator copies it from staging `build-mac` output, and older
receipts co-list source and artifact hashes. These records do not establish
which exact source bytes were compiled. The Ninja hash is a command hash, not a
source SHA. Old exact-source-at-build provenance remains unresolved. No binary
inspection was used, and no further historical inference is required for V18.

Canonical owned `desktop/OfflineRender.cpp` has SHA-256
`c81f3869ffac099310134d8da7080adcd07a2f02ee7c2871c91a54d92e438653`.
The exact copy in `source/OfflineRender.cpp` has the same hash. Event parsing
requires an object but permits an empty object (lines 224–236). `applyParameters`
loops its properties (lines 94–120), so `{}` invokes zero parameter setters.
The event scheduler still cuts at the next frame and advances the event index
(lines 320–324). This is a source claim, not an assertion about the old binary.

The standalone CMake file retains the canonical host target name, source, C++17,
JUCE host definitions and `juce_audio_utils` linkage. It removes plugin/validator
targets and the plugin-only MPC SDK requirement. No plugin source is referenced.
Existing `build-mac` cache/Ninja files are read only to identify source dependency
and toolchain settings; no generated file, object, cache or built helper is reused.

Root must approve the plan before configure. JUCE configure can itself compile
compiler probes and public juceaide, and execute those public helper tools.
`BUILD-PLAN.json` therefore separates preconfigure source/toolchain pins,
configuration outputs, host-target compilation and final executable receipt.
Generated inputs do not exist yet and are not claimed to be pinned now.
All compile/link commands and generated source/header inputs must be recorded
before the host target compiles; dependencies and pins are rechecked afterward.

The planned new host is used identically for actual accepted H0 and reference in
V18. Native/current-value synchronization still differs from actual event setter
semantics, so full new native/actual H0 word parity remains mandatory. Existing
V17 host context is different: cross-study comparisons remain descriptive.
No proprietary source or binary has been inspected. Nothing here builds, loads
or invokes a plugin, changes production or authorizes an audio stage.
