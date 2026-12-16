# MPC wrapper latency: source audit only

Current canonical UI21 `mpc-skin/plugins/Fatstack/src/Fatstack.cpp` declares
`static constexpr int latency=32` and assigns that value to
`PluginInfo.latencySamples`. At1x, the processed wet signal passes through an
explicit32-sample direct delay. The dry/mix path also uses that same32-sample
delay. Higher oversampling factors use their finite FIR up/downsampling paths;
the default oversampling choice is index2 (4x).

This wrapper reports32 samples independently of the raw/Desktop0.2.9 core's
public-host metadata. This study measures the raw/Desktop core and optional raw
native candidate. It does not measure wrapper/native FIR onset, hardware I/O,
MPC compensation or installed-device latency, and issues no device command.
FIR group delay and earliest nonzero FIR response are different quantities;
the source declaration alone does not establish measured causal onset.

The final latency-study freeze pins the exact wrapper source used for this
audit. No wrapper change is proposed by this note.
