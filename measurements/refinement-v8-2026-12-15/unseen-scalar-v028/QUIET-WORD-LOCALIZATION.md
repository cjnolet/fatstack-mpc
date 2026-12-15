# Read-only localization of the remaining quiet-control word

Saved condition: `main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav`; normalized Fatness 0, Color 0, nominal Gain 0 dB, Output 0 dB anchor, 96 kHz, host block 128, no automation or warmup.

Exactly one of 508,858 channel samples differs from reference, at zero-based frame 155194, left channel (time 1.61660416667 s).

| Role | Exact float32 word | Value widened to double |
|---|---|---:|
| reference | `0xb0439477` | -7.1151567970773044e-10 |
| old-arm64 | `0xb0439478` | -7.1151573521888167e-10 |
| new-arm64 | `0xb0439478` | -7.1151573521888167e-10 |
| new-x86_64 | `0xb0439478` | -7.1151573521888167e-10 |
| native208 | `0xb0439478` | -7.1151573521888167e-10 |

The difference is one float32 ULP, 5.551115123125783e-17 FS. The complete recording RMS error is 7.781833435625239e-20 FS. The old and new implementations have the same word here, so this particular failure predates the scalar candidate.

The following 17 samples include the required ±8-frame neighborhood. Left output values are shown without alignment, scaling, trimming or correction; hex columns are the raw IEEE 754 words.

| Offset | Frame | Reference left | Old left | New left | Ref word | Old word | New word |
|---:|---:|---:|---:|---:|---|---|---|
| -8 | 155186 | 5.3087696869624779e-05 | 5.3087696869624779e-05 | 5.3087696869624779e-05 | `0x385eaa7b` | `0x385eaa7b` | `0x385eaa7b` |
| -7 | 155187 | 5.0618968089111149e-05 | 5.0618971727089956e-05 | 5.0618968089111149e-05 | `0x38544fb4` | `0x38544fb5` | `0x38544fb4` |
| -6 | 155188 | 4.526553675532341e-05 | 4.526553675532341e-05 | 4.526553675532341e-05 | `0x383ddb80` | `0x383ddb80` | `0x383ddb80` |
| -5 | 155189 | 3.5233188100391999e-05 | 3.5233188100391999e-05 | 3.5233188100391999e-05 | `0x3813c759` | `0x3813c759` | `0x3813c759` |
| -4 | 155190 | 2.3334607249125838e-05 | 2.3334607249125838e-05 | 2.3334607249125838e-05 | `0x37c3beb0` | `0x37c3beb0` | `0x37c3beb0` |
| -3 | 155191 | 1.3689984371012542e-05 | 1.3689984371012542e-05 | 1.3689984371012542e-05 | `0x3765ae09` | `0x3765ae09` | `0x3765ae09` |
| -2 | 155192 | 7.5941225077258423e-06 | 7.5941229624731932e-06 | 7.5941225077258423e-06 | `0x36fed104` | `0x36fed105` | `0x36fed104` |
| -1 | 155193 | 3.4700342439464293e-06 | 3.4700342439464293e-06 | 3.4700342439464293e-06 | `0x3668debc` | `0x3668debc` | `0x3668debc` |
| +0 | 155194 | -7.1151567970773044e-10 | -7.1151573521888167e-10 | -7.1151573521888167e-10 | `0xb0439477` | `0xb0439478` | `0xb0439478` |
| +1 | 155195 | -2.3296463496080833e-06 | -2.3296463496080833e-06 | -2.3296463496080833e-06 | `0xb61c5705` | `0xb61c5705` | `0xb61c5705` |
| +2 | 155196 | -3.0696526209794683e-06 | -3.0696526209794683e-06 | -3.0696526209794683e-06 | `0xb64e003b` | `0xb64e003b` | `0xb64e003b` |
| +3 | 155197 | -3.7795521166117396e-06 | -3.7795521166117396e-06 | -3.7795521166117396e-06 | `0xb67da436` | `0xb67da436` | `0xb67da436` |
| +4 | 155198 | -6.8374556576600298e-06 | -6.8374556576600298e-06 | -6.8374556576600298e-06 | `0xb6e56d4c` | `0xb6e56d4c` | `0xb6e56d4c` |
| +5 | 155199 | -1.2704465007118415e-05 | -1.2704465007118415e-05 | -1.2704465007118415e-05 | `0xb7552543` | `0xb7552543` | `0xb7552543` |
| +6 | 155200 | -1.9752094885916449e-05 | -1.9752093066927046e-05 | -1.9752094885916449e-05 | `0xb7a5b14d` | `0xb7a5b14c` | `0xb7a5b14d` |
| +7 | 155201 | -2.7086885893368162e-05 | -2.7086885893368162e-05 | -2.7086885893368162e-05 | `0xb7e338a5` | `0xb7e338a5` | `0xb7e338a5` |
| +8 | 155202 | -3.6126933991909027e-05 | -3.6126933991909027e-05 | -3.6126933991909027e-05 | `0xb8178700` | `0xb8178700` | `0xb8178700` |

At the affected frame the input L/R values are 1.2879431778856087e-05/9.9750621302518994e-05 FS. The reference right output is 0.00011341967910993844 FS (`0x38eddbba`), exactly equal to new right. The minimum stereo input max(|L|,|R|) within this neighborhood is 9.4766808615531772e-05 FS. Thus the left output is near its zero crossing while the stereo input and right output remain active. All 17 right-channel words match, and the other 16 left words match. New Intel and native208 equal new ARM throughout the complete recording.

Separate literal-silence controls provide measured floor context:

| Rate | Reference channel samples | Minimum | Maximum | New ARM |
|---:|---:|---:|---:|---|
| 44100 | 233788 | -1.000000045813705e-18 | 1.000000045813705e-18 | literal positive zero |
| 48000 | 254458 | -1.000000045813705e-18 | 1.000000045813705e-18 | literal positive zero |
| 96000 | 508858 | -1.000000045813705e-18 | 1.000000045813705e-18 | literal positive zero |

Every reference silence word is either `0x219392ef` or `0xa19392ef` (±1.000000045813705e-18 FS). This is separate observed context; saved outputs do not establish whether that floor causes the isolated quiet-word difference. No floor correction, model change, new prediction, rerender or parameter change was made.

| Read-only dependency | SHA256 |
|---|---|
| `input-96000/quiet_periodic_multitone.wav` | `0ab5255973c41d5ee45933e0cb8577d464a4732180eb9ef5f568393625cfe303` |
| `renders/reference/main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav` | `68ce45d363c0a216190bc08d0f0db70c5f92667bb1cfac43660fd0bbefa3de51` |
| `renders/old-arm64/main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav` | `a5ca6ab7eef03f4289a16c9257bc16d173c0bb0bc15fc1861063ac5b72f5db35` |
| `renders/new-arm64/main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav` | `760c337c5f56c4df4684d9f7d8fea3bf2dae6c59c44c4facb6316b77d495a048` |
| `renders/new-x86_64/main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav` | `760c337c5f56c4df4684d9f7d8fea3bf2dae6c59c44c4facb6316b77d495a048` |
| `renders/native208/main-96000-b128/F0_C0_G0/quiet_periodic_multitone.wav` | `24936db197720c2e227e3678d2b8ec4168ac1861cec360470f2c2426117132f2` |
| `renders/reference/main-44100-b128/F0_C0_G0/digital_silence.wav` | `f6374bf02fa4eadefc41991ebb6fce79f44592032119b5587cdf05242503730b` |
| `renders/new-arm64/main-44100-b128/F0_C0_G0/digital_silence.wav` | `d6c60397562d260c2d62f51e2b119f3cde85804ff27f4b6150adea36f0f9c41a` |
| `renders/reference/main-48000-b128/F0_C0_G0/digital_silence.wav` | `0e34bc67a16a51f6637968d472003e1d13ccb695266530c77531db34a794ed0e` |
| `renders/new-arm64/main-48000-b128/F0_C0_G0/digital_silence.wav` | `97ce5de9867a75011a0f37dcdc4e7f1e82e81c09ede59894eb1183742251605e` |
| `renders/reference/main-96000-b128/F0_C0_G0/digital_silence.wav` | `277df2b064dd0106f7c84b422e03af0eeb5561abf6e786ffd5d5edd82c70504a` |
| `renders/new-arm64/main-96000-b128/F0_C0_G0/digital_silence.wav` | `e2abe8a78af20882927102a22a4d732154c2bc840d46049d23285204537a4d12` |

This note was derived exclusively from the frozen saved WAVs. Source, plans, flags, predictors and raw scoring remain unchanged.
