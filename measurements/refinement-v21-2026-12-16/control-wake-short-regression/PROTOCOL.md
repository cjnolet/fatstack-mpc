# Public short-wake regression source preparation

This packet is source only. Root must separately approve synchronization,
post-sync source freezing, compilation and execution. No generator, compiler,
plugin, native model, recurrence or audio fixture has been run by preparation.
Canonical source, approved UI/artifacts and the completed experiments are
untouched.

The proposed extension copies the accepted H2 `core_parity.cpp` byte for byte,
retains its complete long-idle test and every old call, and adds one short-wake
public-audio function and a call after all existing checks. There are nine
cases:44.1/48/96kHz crossed with block64/127/128. Each compares two fresh public
canonical instances. Both have Output0, Fatness0 and Color0. The early arm has
Gain-36dB from creation; the late arm starts at0dB. Process exactlyfloor(rate/4)
positive-zero stereo input frames, then one more zero frame, then set both Gain
controls to exact normalized0 (-36dB) immediately before the first live callback.
No audio is processed between that final setter and the live input.

The live stimulus is the existing257-frame deterministic binary-fraction stereo
stimulus from the long-idle regression. Every output word must match between
histories, remain finite, and the output must not be all zero. This gives4626
word checks across nine cases. No delay, threshold tolerance, normalization or
private-state/counter injection is used. The diagnostic names exact rate,
block, frame, channel and the two mismatching words.

`project/` contains only the source/helper/notices/generator/test files necessary
to build this public ABI fixture, with H3 raw source6992c4cf. Its generated
header and CORE-SYNC manifest intentionally remain the exact H2 copies until
Root approves running its unchanged `mpc-skin/sync_core.py`. Root must preserve
the pre-sync manifest, run sync only in this isolated project, verify the only
generator transformations and generated files, and freeze those post-sync
bytes before compilation. No skin artwork/assets or package is copied/built.

`negative-project/` uses exact H2 raw677 and its exact matching generated header,
the unchanged wrapper and the same extended test. Both sides of its old parity
comparison therefore stay H2. It must pass every existing parity/high-rate/
long-idle assertion before failing specifically at the new short-wake assertion
with `SHORT_WAKE_GAIN_MISMATCH`. A compiler, sanitizer, earlier old-check or
unrelated failure is not an acceptable negative-control success.

The declared compiler commands use the existing public canonical bridge and
the same O2/ASan/UBSan/explicit FMA-contract-off test pattern, with pinned SDK
headers and compiler provenance. No build output exists yet. Root should retain
all logs and both actual exit codes and verify source immutability during each
run. The public property is a falsifier of H3's own proposed initialization rule;
it does not identify reference private Gain state or establish sonic identity.
