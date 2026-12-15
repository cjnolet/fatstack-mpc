# Subthreshold activity research

New eight-second burst/tail/re-entry probes at44.1/96kHz straddle the1e-5 activity level. Complete generated input definitions/hashes and raw per-window differences are preserved; late slopes are diagnostic identification fits, not acceptance metrics. No matching delay or output-level fit is applied to the candidate/reference differences.

The reference changes processing on sufficiently long subthreshold tails. F0/C0 eventually returns the raw input (apart from the~1e-18 noise floor), first observed around1.47s after an active burst ends at0.4s. A1.25e-5 carrier continues through its normal filters;3e-6 and7.5e-6 carriers eventually behave differently. Other settings retain drive while filters/gain can take different quiet paths. Thus this is not a simple whole-plugin bypass. Fatness50/Gain-12 and Gain0 produce the same late slope in these probes, whereas Gain+12 stays amplified.

`idle-laws.json` records further control combinations. Those extra reference renders use `plan-idle-laws.json` with exact copies of tail-1/tail-3 inputs from the main generator. They are identification data only. `bypass-identification.json` includes late fitted slopes and block boundaries, with float rounding in the residual.

No activity shortcut is added to production: threshold timing, individual stage behavior, and reactivation state are not yet identified well enough. The existing raw tail differences remain reported.

Reproduce main probes with `tools/research_sample_activity.py generate`, then `render`, then `analyze`; the reference and frozen0.2.2 plugin paths are declared in that script. Additional control plans and input hashes preserve the extra identification renders.
