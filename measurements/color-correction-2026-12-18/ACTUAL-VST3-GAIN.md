# Actual new Mac VST3:42 C0 Gain timelines

The actual signed ARM64 Mac VST3 renders all42 original C0 Gain timelines using
the frozen calibrated72-span normalized plans at44.1/48/96kHz. Three fresh host
processes run one rate each; the existing public host creates a fresh plugin
instance per case/probe. Every complete waveform includes its prefix, wake,
live, held and tail regions, with stereo/per-channel metrics and raw hashes.

Full peak≤1e-6FS passes41/42. All42 held regions pass, maximum2.98023224e-8FS.
The known44.1kHz maximum-Gain wake error remains6.18696213e-5FS. Every one of
221,298 public latency queries is zero, with no latency changes/compensation,
sample shifts, alignment, normalization, fitting or omitted startup/tail.

Host, actual bundle/code signature, canonical source, plans, inputs and archived
references are pinned and verified afterward. The older stored007 native-hash
comparison is explicitly an old research comparator, not an asserted new-native
identity check. The sibling12-case actual Color qualification separately proves
all12 current final-v3 native raw hashes equal the actual VST3 outputs.

No original artifact, product checkout or install is overwritten. This is a
regression check on these42 C0 settings, not universal Gain/sample identity.
