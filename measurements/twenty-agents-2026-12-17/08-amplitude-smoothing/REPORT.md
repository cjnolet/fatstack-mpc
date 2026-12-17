# Color power-gain smoother: rejected

The tested candidate fails the frozen fullraw nonregression gate. All 141 stereo recordings were evaluated without fitting, alignment, normalization, trimming or supplemental scoring windows. H0 reproduced all 114 required main-source cached goldens exactly; all outputs were finite. No product, shared source, Git or device changes were made.

## Prior review and the single frozen alternative

The requested Float linear-amplitude smoother is already present in retained `FATSTACK-build/fatstack-mpc/tools/research_color_transient_v6.py`, mode2: reset amplitude1, target Float(pow(10,gain/40)), recovered Float FMA/stagnation smoother and global32 coefficient interpolation. That was a feedthrough-only diagnostic and not a strict current-main fullraw candidate. It is distinct from prior amplitude **target** arithmetic/quantization studies, which retain gain-dB state smoothing. Rather than describe that known coordinate as novel, the coordinator approved one distinct conventional coordinate: linear power gain `P=A²`.

Frozen candidate: reset Float `P=1`; calculate `targetP=float(pow(10.0,double(float(8*color))/20.0))`; update `P=smoothFloat(P,targetP,controlDecay)` on the inherited per-sample clock; coefficient builder consumes Double `sqrt(double(P))` as RBJ amplitude. This tests **coordinate plus Float target precision**, not a claim of exact baseline steady-target words. The same mathematical target does not imply exact Double arithmetic parity. Frequency, recovered decay/FMA/snap, BW1.893, coefficient normalization/interpolation, activation, audio and every other control remain inherited. No constants were fitted. No further candidate was tried.

Source and protocol were frozen in `trial-complete/FROZEN-BEFORE.json` before either private compile or output. `PROTOCOL.json` includes the hypothesis, exact prior source hash and generator script hash. `H0.cpp`, `H1.cpp`, `H1.patch`, copied build sources, strict compiler commands/logs, library hashes, and all input/reference/golden hashes are retained.

A preliminary `trial/` directory contains an interrupted pre-freeze setup: an execution timeout occurred while hashing data, before a freeze, compile or candidate output. It is preserved as evidence. The successful `trial-complete/` uses the same single candidate; no response-informed variant was made.

## Fullraw result

| Cohort | N | RMS improved | RMS regressed | Max regressed | Record gate failures | H0/H1 passes ≤1e-6 FS |
|---|---:|---:|---:|---:|---:|---:|
| all141 | 141 | 11 | 66 | 48 | 69 | 49/49 |
| main114 | 114 | 9 | 50 | 36 | 53 | 46/46 |
| benchmark27 | 27 | 2 | 16 | 12 | 16 | 3/3 |
| critical18 | 18 | 2 | 16 | 12 | 16 | 0/0 |

RMS is the root mean square error over the entire native stereo array; max is the largest absolute error across all frames/channels. Passing means fullraw max ≤1e-6 FS. The gate requires both metrics to be nonincreasing for every record and no lost pass. Selection recordings are not unseen validation. These failures reject promotion and do not establish audible similarity from isolated improvements.

## Critical 18 matched-Gain0 Color25/100 records

| Record | H0 RMS FS | H1 RMS FS | H0 max FS | H1 max FS |
|---|---:|---:|---:|---:|
| benchmark/44100/F0_C25_G0 | 4.77441530613e-05 | 5.33029937163e-05 | 0.00128653645515 | 0.00190672278404 |
| benchmark/44100/F0_C100_G0 | 1.648294936e-06 | 1.97372933447e-05 | 1.5527009964e-05 | 0.00195796787739 |
| benchmark/44100/F50_C25_G0 | 7.70376537007e-05 | 0.000106842350112 | 0.00313046574593 | 0.00434604287148 |
| benchmark/44100/F50_C100_G0 | 2.59170204286e-06 | 3.23976471738e-05 | 6.41942024231e-05 | 0.00291335582733 |
| benchmark/44100/F100_C25_G0 | 0.000145231870402 | 0.00017916257609 | 0.0130758881569 | 0.0169365406036 |
| benchmark/44100/F100_C100_G0 | 3.46772619471e-06 | 4.43756746308e-05 | 0.000106267631054 | 0.00439140200615 |
| benchmark/48000/F0_C25_G0 | 8.77049347651e-05 | 8.77057342389e-05 | 0.000450491905212 | 0.000450491905212 |
| benchmark/48000/F0_C100_G0 | 1.51145066586e-06 | 1.70094639595e-06 | 1.20997428894e-05 | 4.75379056297e-05 |
| benchmark/48000/F50_C25_G0 | 7.52262006283e-05 | 7.52267275351e-05 | 0.000838279724121 | 0.000838279724121 |
| benchmark/48000/F50_C100_G0 | 2.70188252063e-06 | 4.2786786505e-06 | 5.07235527039e-05 | 0.000143731944263 |
| benchmark/48000/F100_C25_G0 | 0.000100212335967 | 0.000100224368259 | 0.00135272741318 | 0.00135272741318 |
| benchmark/48000/F100_C100_G0 | 3.50241341476e-06 | 2.05940476344e-05 | 7.30454921722e-05 | 0.000931138172746 |
| benchmark/96000/F0_C25_G0 | 0.00521919996225 | 0.00521920014502 | 0.0267017483711 | 0.0267017483711 |
| benchmark/96000/F0_C100_G0 | 1.57415999985e-06 | 1.86656929428e-06 | 1.29044055939e-05 | 5.59154141229e-05 |
| benchmark/96000/F50_C25_G0 | 0.00793755247086 | 0.00793755201533 | 0.0598740577698 | 0.0598740577698 |
| benchmark/96000/F50_C100_G0 | 2.91682925876e-06 | 5.59519550706e-06 | 5.09023666382e-05 | 0.000212539918721 |
| benchmark/96000/F100_C25_G0 | 0.0102679925891 | 0.0102679912981 | 0.0771332457662 | 0.0771332159638 |
| benchmark/96000/F100_C100_G0 | 3.76108201936e-06 | 3.05023159091e-05 | 6.64889812469e-05 | 0.00135178491473 |

## Complete evidence/index

`trial-complete/RESULTS.json` retains every raw metric, output hash, pass and regression. `FULLRAW.csv` maps every index/id to complete H0/H1 RMS/max/pass and output array path. `REGRESSIONS.csv` retains every failed per-record gate; `CRITICAL18.csv` retains the required matched-Gain0 subset. `RECORDS.json` is the frozen complete input/reference/golden/control schedule mapping. All 282 untrimmed native Float32 stereo arrays remain at `audio/H0/000.npy` … `140.npy` and `audio/H1/000.npy` … `140.npy`. No deployment recommendation.
