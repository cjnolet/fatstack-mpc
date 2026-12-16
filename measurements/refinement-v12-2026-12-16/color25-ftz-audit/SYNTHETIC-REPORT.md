The declared local arithmetic helper distinguishes the ARM SDK scope from an abstract RN32-then-FZ rule. All 23 gradual controls match exact binary32 RNE. All 23 SDK-FZ results match the declared pre-round tiny-result rule with Float input DAZ; RN32-then-FZ with Float input DAZ differs in 11 cases.

For normal Float operands `00800000 × 3f7fffff`, the exact result is the midpoint `2^-126 − 2^-150`. Gradual RNE gives `00800000`; the SDK scope gives `00000000`. The negative case preserves negative zero. Quarter/eighth versions show the same distinction.

The double-product-to-Float tests mirror the own model's double gain multiplication and final Float conversion. The exact midpoint, its next Double neighbor above, and the largest Double below minimum normal all give positive zero inside the SDK scope, while gradual RNE gives minimum normal. Exact minimum normal remains normal. Subnormal Float inputs that produce normal results with FZ off instead yield zero inside the SDK scope.

The helper observes FPCR `0` outside and `01000000` inside every SDK scope, with restoration after each case and before process exit. It runs in its own process and calls no DSP, plugin, native audio renderer or reference code. Source, all input words, compiler arguments and alternative predictions were declared before build and scalar execution. The first compile failed because the driver did not find `cstdint`; that failure is preserved, followed by a declared retry using the installed SDK C++ include path. Production code was untouched.

These are local synthetic arithmetic observations, not proof of every ARM instruction or any proprietary plugin mode. The successor retains three named arithmetic hypotheses and all zero/subnormal ambiguity. The original native instrument failure remains failed. No trace or observed word is corrected.

Evidence hashes:

- Expanded source/input/prediction declaration: `11824199cc5abb68ab10b40edc073440cf1bb69811769075d3571c937a549af9`
- SDK compiler retry declaration: `d27a9bb3b945ed8ed1d9fa9b9b6354c8c74d950c1afd0b977b54b857e34ea6e6`
- Built executable pin before execution: `c3df529eb96325bb3e101094ead030d4671ca5989b065609c7d5363c9e662570`
- Raw scalar receipt: `554fb1434183b0da38c3aeb77799906da4ad8812d753d853ee6d567124ee129f`
- Independent exact check: `574f217d218c05eadd78ede75841296b501f1e31c2082eeac3605cceddf75583`
