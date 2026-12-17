# Real-biquad class diagnostic — source only

This known-data diagnostic asks how one fixed real normalized-five-coefficient
biquad approximates the reference's measured Color/C0 weighting within each
rate/history/Color context. It is descriptive system identification, not private
coefficient extraction, a production endpoint table, a candidate or acceptance.
Color/C0 is an effective FFT ratio; it need not be a literal isolated filter.
The original nonstationarity and other failure witnesses remain visible.

There are36 groups: six Color positions, three rates and two histories. Each
uses only period0/full-level/LEFT for its one fit, retaining all96 original bins.
For z=exp(-i2πf/fs), the unrestricted real vector c=[b0,b1,b2,a1,a2] minimizes
complex equation error using A=[1,z,z²,-H*z,-H*z²], rhsH; real rows are stacked
before imaginary rows. NumPy lstsq(rcond=None) runs once per group. No coupling,
weighting/scaling, ridge, seed, nonlinear fit, precision grid, delay, coefficient
rounding, bin exclusion or alternate training slice is allowed.

All singular values, numeric rank/default cutoff, condition and right-singular
vectors/nullspace are retained. C0's ideal unity self-ratio is structurally
nonunique; its unrestricted numeric solution/rank is still reported unchanged.
Rank-deficient solutions are minimum-norm representatives, not uniquely inferred
coefficients. Representative poles/Jury margins are diagnostic only and do not
characterize all nonunique solutions. No instability clipping or refit occurs.

Every frozen representative is evaluated against all eight period/level/channel
curves in its group. All96 bins retain measured/predicted complex values,
algebraic and transfer errors, magnitude/circular-phase errors and defined flags.
An undefined bin makes the full96-bin summary undefined, rather than selecting
a finite subset. Derived nonfinite values/division failures receive explicit
flags and null numeric components; every row remains. No coefficients are
changed to repair a derived failure. Undefined training data leave the group unfitted with every
measured row retained. SVD/solver errors stop the run without another method.

This is equation-error LS, not globally optimal transfer-error or stable-family
search. Good finite-bin agreement cannot prove a private LTI implementation;
a bad or unstable representative cannot uniquely identify private arithmetic,
state, forcing or topology. No physical precision or stationarity is assumed.
There is no adequacy/acceptance threshold. No residual or predicted response is
applied as a waveform gain, delay, alignment, correction or new raw accuracy score.

Every failed observational/stationarity/common-level witness from original V14
and completed V22 is copied verbatim into diagnostic results. The historical
failures remain failures, independently of fit quality. Inputs are the existing
admitted serialized reference CSV rows; no PCM decode, FFT, candidate/helper
import, native/plugin load, capture, build, reserved data or device is involved.

The new HEAD binding is e5ca2137289f1c07e018ded9d94fc9cdd44d66e1,
a documentation/research checkpoint. All58 accepted runtime file hashes/modes
were checked unchanged. The executable analysis guard checks this NEW actual
HEAD itself; no old frozen d546 guard is invoked or disabled. Old compile
receipts remain historical evidence of their original source/build provenance;
this diagnostic uses no compiled DSP. Before/after checks cover actual HEAD,
source/input hashes/modes and the pinned2343-file Python/package identity.

Root must independently review the final SOURCE-LOCK, then create
FROZEN-BEFORE.json and ROOT-GO-analysis.json. Both bind source_lock_sha256,
protocol_sha256 and head_binding_sha256. Freeze additionally binds an
independent_source_review path/SHA containing all_required_source_controls_pass
true and matching source_lock_sha256. GO binds authorized:true, stage:analysis
and source_freeze_sha256. No such review authorization/freeze/GO is made here.

Only after that GO:

    '/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python' -B analyze.py

No CSV numeric row, model arithmetic, LS/SVD, FFT or PCM computation ran during
source preparation. Only source/text/metadata/AST/hash work and the explicitly
authorized read-only Git HEAD query ran. V22 files and Git state are untouched.
