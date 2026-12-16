# Reused actual Gain automation regression

All frozen regression gates pass for ARM and Intel. All12 actual H2 outputs
equal their known H2 native goldens byte for byte. The two quiet Gain
automation recordings per architecture equal the historical reference
exactly. The four hot recordings per architecture equal the prior H1 actual
outputs exactly, preserving their unresolved reference errors.

**Reference accuracy remains4/12 within1e−6FS: all eight hot outputs exceed
that threshold.** These are four distinct hot conditions repeated across two
architectures; no new reference, input or condition was created.

| Architecture | Actual/native words exact | Quiet/reference | Hot/H1 |
|---|---:|---:|---:|
|h2-arm64|6336000|2/2exact|4/4exact|
|h2-x86_64|6336000|2/2exact|4/4exact|

| Hot condition | Reference maximum FS | Reference RMS FS |
|---|---:|---:|
|hot-events-48000/F0/probe.wav|7.36713409424e-05|1.41877375249e-05|
|hot-events-48000/F71/probe.wav|3.2365322113e-05|4.70940028612e-06|
|hot-events-96000/F0/probe.wav|7.31945037842e-05|1.42566940132e-05|
|hot-events-96000/F71/probe.wav|3.8206577301e-05|4.70350777805e-06|

Complete raw startup, automation and release samples were scored. Initial
public host-cache parameter words and requested event words match exactly.
Event metadata reports requested values; the frozen host checks event
readback with1e−5tolerance and exact event readback is not claimed.

This is reused actual regression evidence, not fresh validation or complete
plugin identity. No source/build/plan/threshold changes, reference rerenders,
output overwrites, Git actions, product promotion or device changes occurred.
