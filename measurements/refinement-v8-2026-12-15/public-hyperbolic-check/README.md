# Public hyperbolic-math check

Nominal RBJ bandwidth 1.9 combined with either published fastapprox scalar sinh
function does not simply produce the current model's coarse effective bandwidth
1.893. At low frequencies, `fastsinh` implies approximately 1.899966–1.899984,
and `fastersinh` approximately 1.876689–1.876723. At 6,720 Hz the latter changes
further with sample rate. The exact float-libm control remains approximately 1.9.

This is a mathematical diagnostic of three declared functions at one nominal
bandwidth, three rates and four frequencies. No coefficients, audio, gain or
bandwidth were fitted. There is no plugin render, proprietary inspection,
production source change or selected DSP candidate. The coarse model parameter
1.893 is not a directly observed reference constant; these results cannot reject
arbitrary joint trigonometric/gain/control models or identify reference code.

`PUBLIC-PROVENANCE.json` identifies four public BSD-licensed fastapprox headers by
their Git blob IDs. Their complete notices and original bytes are retained and
verified. The diagnostic uses the published scalar functions with contraction
disabled. This differs from the explicit FMA adaptation in the production math
header and does not change it. `FROZEN-BEFORE.json` records source, compiler,
command and question before calculation; `BUILD-BEFORE.json` pins the executable
before running it. The executable stays local. `RESULTS.csv` contains all 36
computed rows, without an audio-accuracy claim.
