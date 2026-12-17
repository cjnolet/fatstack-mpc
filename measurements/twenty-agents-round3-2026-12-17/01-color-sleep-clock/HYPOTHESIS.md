Color control smoothers and coefficient interpolation advance only while its own activity gate is awake. Initial clock starts at zero and first own-awake sample snaps once after smoothing. Later wakes resume phase/endpoints without reset.

V11 own-wake changes first snap only, leaving continuous global smoothing/phase; round2/15 resets expired Color AUDIO history only. V7 first-active clock resets global counter once. This changes complete Color control lifecycle only.

Exact H0 goldens, finite, no lost1e-6 passes; every record both RMS and peak increase <=1e-6FS; >=1 nonsilent H0 RMS>1e-5FS record improves BOTH RMS and peak >=1%; all wholly silent inputs exact H0/H1 negative controls.
