# Color arithmetic screens: both candidates rejected

These two independent known-data experiments test the unresolved Color response. Neither changes the production DSP or contributes to the CPU candidate.

Each starts from the same canonical H2 source (SHA-256 `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`). A fresh baseline first reproduces every sample and original score of six complete cached stereo recordings: 96 kHz, immediate startup, Color 25%/100%, Fatness 0/50/100%, Gain-normalized 1. These are known selection records, not blind validation. No reference plugin, reserved dataset, delay alignment or normalization is used.

The amplitude experiment rounds only the gain-to-RBJ-amplitude calculation to Float32. It leaves the large Color-25% errors essentially unchanged and worsens several Color-100% results. The target experiment rounds the five normalized coefficient targets to Float32 while preserving Double target math/interpolation, current controls and wakes. Its Color-25% improvement is below 0.2%; some Color-100% errors worsen.

Both fail the same prospective screen: every Color-25% complete peak and RMS must improve at least 1%; none of the six complete peak/RMS scores may regress or lose an existing exact/numeric pass. All original samples, both channels, startup windows and tails remain in the scores. Neither graph is retuned or accepted after failure. These experiments do not establish the reference's internal arithmetic.

`RESULTS.json` contains all six full/channel/window score sets for each graph, gates, protocols, source hashes and local receipt hashes. The two small patches completely specify the changes to H2. Full frozen executors, builds and PCM outputs remain in the isolated local experiment directories; processed audio and commercial plugin binaries are not included here. Raw latency remains zero, and no extra processing time is allowed for the MPC wrapper's existing 32-sample signal delay.
