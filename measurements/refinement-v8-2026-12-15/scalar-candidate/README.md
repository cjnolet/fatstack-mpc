# Private scalar candidate 0.2.8

This build is not a promoted release. It is the selected scalar-audio graph with
only its plugin version changed from 207 to 208. The desktop and SDK metadata use
0.2.8. `SOURCE-FROZEN-BEFORE-BUILD.json` pins all project inputs; `SDK-CHECKS.json`
verifies version-only DSP containment and records native/ARM32/ARM64 compilation,
zero validator errors/warnings and 19 passing host-simulator checks. The two
unchanged unused-constant compiler warnings are disclosed there.

The actual universal VST3 is independently signed, frozen and validated by
`../unseen-scalar-v028/`; its fresh validation remains a separate gate. These
build checks alone do not establish reference equality or justify promotion.
No system VST3 install, MPC install, restart or public release occurred.

Only source, metadata, reports and hashes belong in Git. Build caches, libraries,
plugin bundles and the simulator's WAV remain local. The current product sources
and enhanced MPC UI are unchanged during validation.
