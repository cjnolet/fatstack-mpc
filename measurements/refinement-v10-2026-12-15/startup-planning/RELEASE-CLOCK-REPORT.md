# Startup release: simple coordinate, initial-state and clock laws rejected

The retained 44.1 kHz / Gain +36 dB failure cannot be explained by one constant
detector-coordinate factor, by an error confined to the first attack state, or
by applying the previous sample's envelope under the declared public-power and
shared-upstream assumptions. The permitted standard float-envelope variants
also fail. These are conditional existing-data constraints, not direct
observations of proprietary state or a newly validated compressor model.

No reference or candidate waveform was generated. Complete primary raw v9
recordings/scores remain unchanged, including the 6.192922592163086e-5 FS startup
maximum. Product source, Git and the MPC were untouched. The only compiled code
is a local scalar public-math helper, with the public BSD notice retained.

## Ratio cells and public node values

`RELEASE-FROZEN-BEFORE.json` pins assumptions, source/operands and all allowed
variants before math results. The helper enumerates all 16,777,216 float input
words strictly above 1 through 4 through the unchanged negative-power function.
It preserves every equal-gain run, including nonmonotone/disjoint preimages;
requested gain words can have up to 39 disjoint runs. Float input words expand
to conservative real round-to-nearest cells. The exact unity branch additionally
admits ratio 0–1. Completeness is within this declared 0–4 domain, wider than the
current startup's approximately 1–1.8 range.

All 3,233 requested public gain words have preimages. There are no empty
reference ratio cells. Every current-source positive-control interval intersects
its own public-function preimage cells: 4,072/4,072 full and 4,094/4,094 half.

| Public/source node | Value |
| --- | ---: |
| fastdb(0) | 1 exactly |
| Standard F0 threshold | 1 exactly |
| fastdb(1), B | 1.1219635009765625 |
| Limiter L = fastdb(.1) | 1.011566162109375 |
| Ceiling C = fastdb(-.1) | .9885520935058594 |
| P = L*C | .9999858472729102 |
| P², current detector normalization | .99997169474612 |
| float(P²) | .9999716877937317 |
| Current detector linear B*P | 1.1219476221333284 |
| Current attack increment | .00839442 |
| Current release increment | .0006889700889587402 |

Thus fastdb(0) itself supplies no F0 threshold bias. More generally, the constant
factor test below rejects every single coordinate factor under the retained
model assumptions, rather than selecting a particular normalization correction.

## Release-only coordinate constraints

Effective reference E cells are ratio preimages times current P² at threshold 1.
They are inferred conditional coordinates. A frame qualifies as release-only
only when level's upper bound is below both the own envelope and the reference
E-cell lower bounds at the preceding frame, both products have non-unity
reduction, and both consecutive frames are eligible. Every qualifying point is
retained: 1,501 full-input frames in runs 270–277 and 301–1793. Half-input has no
active-compression release points and remains a negative control.

Dividing each reference E-cell union by the complete own E interval gives
necessary coordinate-factor unions. No single factor intersects all points;
the union intersection first becomes empty at frame 320. Even replacing every
union by its more permissive hull cannot yield a factor:

```
maximum lower bound = 1.0000692386262253
minimum upper bound = 1.0000668133661401
```

The factor-hull midpoints have mean 1.0000683964462884, population variance
9.087749680918019e-12 and population standard deviation 3.0145894713738417e-6.
Their range is 1.0000565771645098–1.0000758965649914. These are descriptive
identification statistics; no factor was applied to audio or selected as a
source constant.

To allow an arbitrary first-attack state error, a separate constraint starts at
the full reference E union before each release run, applies the unchanged
double-FMA release recurrence with the source-known level bounds, and intersects
the next reference cells on every sample. The 8-frame run survives. The long
1,493-frame run becomes impossible at frame 316 after 15 successful steps. Under
the stated coordinates/public power law, changing only the preceding attack
state cannot account for the long release trajectory.

All 18 predeclared combinations of three attack laws, two detector input
boundaries, and double increment-FMA / float increment-FMA / float decay-FMA
envelope arithmetic fail all 1,501 reference release points. Float interval
updates exhaustively enumerate every possible float state and level inside the
bound; no endpoint-monotonicity assumption is needed. Maximum observed state
interval widths are at most 71 words, and no enumeration cap is reached. Every
prior full-input failure and every half-input control remains reported.

## Separately frozen one-sample clock test

`CLOCK-FROZEN-BEFORE.json` fixes a later additive discriminator without modifying
the release freeze: apply E[n−1] then update, versus current update then apply
E[n]. Threshold, normalization, attack, release and public power remain fixed;
there is no hybrid current-envelope gate.

| Reference compatibility | Current E[n] | Previous E[n−1] |
| --- | ---: | ---: |
| All full eligible points | 2441/4072 | 2442/4072 |
| Active-compression union | 0/1631 | 2/1631 |
| Release-only points | 0/1501 | 2/1501 |
| Half-input points | 4094/4094 | 4094/4094 |

Every H0 own-source point passes and exactly reproduces the earlier bounds. At
maximum-error frame 903, reference requires R=.6876106262207031; current predicts
.6876602172851562, while the one-sample delay predicts .6875801086425781. The
delay overshoots the required reduction. At frame 151 it predicts R=1 while the
reference is already compressed. At 1794 it predicts .9997062683105469 while the
reference has returned to exact unity. The delay is therefore rejected rather
than promoted for its one additional compatible point.

## Evidence limits and retained failures

`RELEASE-RESULTS.json` retains all ratio-cell unions, factor intervals/statistics,
every recurrence run, float-envelope failure and public grid hash.
`CLOCK-RESULTS.json` retains every point and the transition/max-error examples.
Earlier attack, detector-boundary and reciprocal failures remain unchanged.

Two platform-only helper build recoveries are explicit: default CLT search first
missed libc++ headers, then lacked the SDK C-header sysroot. Original failures
and an empty premature receipt are preserved. The successful retry adds explicit
libc++ include and SDK sysroot paths with unchanged scalar source; its binary is
pinned before any math invocation. No failed build produced math/audio output.

These rejections leave the accepted public power law, exact detector coordinates,
shared upstream assumptions, and a more general state law as possible remaining
causes. They do not identify which is wrong. They provide no basis for per-frame
corrections, attack retuning, a product candidate, or a claim of whole-plugin
sonic identity. Fresh independent validation remains necessary after any later
general mechanism is selected.
