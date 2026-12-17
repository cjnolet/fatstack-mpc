The existing-data diagnostic completed with every source, metadata and all19
WAV container hashes unchanged before/after. All18 complete zero-LEFT outputs
are retained through their original pinned WAVs. First/last16 exact LEFT words,
channel/window statistics and all64/128/192/384 phase summaries are in analysis/.

Reference LEFT starts negative and grows in magnitude over the first16 samples.
After its initial transient it remains oscillatory: in each complete second1–4
there are exactly48,000 positive and48,000 negative LEFT samples, no zeros and
no subnormal output samples. C0 RMS stays approximately2.099923e-16FS, C25
3.161678e-16FS, and C100 2.262873e-16FS over these fixed seconds. Native and
actual zero-LEFT controls stay zero. A/B outputs remain word identical.

The last-second phase means are strongly structured and nearly repeat at64
samples: for C0 phase0/64 are about+6.33853e-17FS, phase31/95 about−2.98991e-17,
and phase63/127 about+2.98890e-17. C25 has the same duplicated64-phase pattern
with different magnitude/shape. This is not just an isolated128-boundary jump.
It is not an identified private clock: the active RIGHT square has period192,
whose harmonics are commensurate with the inspected64/128 phases.

The trace is not described by a simple transient visibly decaying to zero over
these seconds. Recurrent forcing, a floating-point limit cycle seeded by a
nonzero initial state, and RIGHT-related interactions remain possible. A plain
constant output offset is not its shape. Constant or alternating internal IIR
feedback bias remains a hypothesis, not a chosen bias or established placement.
Sustained small Float recurrences cannot be excluded by a homogeneous Double
decay argument. Zero LEFT here is not zero stereo. Deterministic repeats do not
prove a particular RNG, denormal policy or hidden initialization mechanism.

The rejected V13 alternating ingress-bias and V8 final output-bias programs
remain rejected and were not rerun. No bias was estimated, model selected,
coefficient read/fitted, new reference captured or raw accuracy score changed.

A prospective causal discriminator would retain these exact input words and
settings but use a separately fixed127-frame callback condition alongside the
existing128-frame control. Matching native/actual words and complete per-role
repeats would precede reference. A change would establish callback-context
dependence of the public floor; a null would leave internal cadence, stable
limit cycles and guard interactions open. This proposal is not prepared or
executed here and would need Root authorization and a fixed protocol.
