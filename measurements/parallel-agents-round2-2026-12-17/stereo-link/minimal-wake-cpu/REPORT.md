# Minimal long-idle wake backport: bounded raw ABI CPU screen

**PASS** in this native ARM Mac raw-plugin screen. All1120candidate actual SDK `processReplacing` calls meet their actualframes/rate deadline. All20rate/block/phase maximum-cost comparisons retain at least half H0 observed headroom. No candidate source, graph, rule or timing allowance changed after measurement. No hardware, universal deadline or product-readiness claim follows.

## Frozen source and actual ABI

H0 is current main raw206 SHA256 `9c72481e63c43d46464f505d1c66c8c77d53a969e8f23e757bda0c4c999a6812`; H1 is the minimal accepted-V20 long-idle wake backport SHA256 `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`. Sources are copied privately without arithmetic edits. Both are compiled as SDK VST2 shared libraries with hidden symbols, exported `VSTPluginMain`, standard SDK dispatcher, and actual SDK `processReplacing`. The C++ harness loads those entries through `dlopen`, creates fresh effects and calls their real function pointers. It does not invoke a source-only helper or directly replace the wrapper call.

`PROTOCOL.json` and `FROZEN-BEFORE.json` pin the benchmark, script, candidate/base sources, helper, complete SDK headers and compiler metadata before compilation and timing. `BUILD.json` pins the exact strict CLT-O3 commands and built artifact hashes. All locked files are unchanged.

## Schedule and timing boundary

Five host rates44.1/48/96/192/384kHz × actual callback32/128frames × seven paired repetitions × two models produce140modelruns. Even repetitions runH0thenH1; odd repetitionsH1thenH0. The realtime-level hoststub returns actualrate/block/time, counts callbacks and reports VST2.4 support. Host callback invocations remain included inside the measured SDK call. Raw declared latency is0in every run.

Each fresh instance starts Output0dB,Gain0dB,Color0,Fatness0. Genuine positive-zero stereo input runs for `ceil(1.25*rate/block)` complete callbacks without resetting state. Fatness then changes to100%; one additional zero callback precedes the first hot callback. The first hot callback and15subsequent fixed active callbacks are measured, retaining every observation. Stereo431Hz/719Hz input values are prepared outside the timed interval.

A steady clock brackets only `effect->processReplacing(effect,inputs,outputs,actualFrames)`. Construction, prefix processing, allocation, input generation, output copying/finiteness/hash checks and file I/O are untimed. No timer-overhead subtraction or signal-delay allowance is used. Every timed callback keeps its model/rate/actualframecount/repetition/phase/duration/hostcallcount/outputoffset. All timed output samples are retained as planarFloat32 blocks. Prefix output is checked finite and hashed but not retained as PCM.

## Complete observed maxima

The following maxima combine first-wake and all15active calls; phase-specific20-row summaries and all2240observations remain in `RESULTS.json` and `CAPTURES.json`. Every baseline and candidate callback meets its deadline. These are bounded observations under current Mac scheduling, with no discarded outlier.

| Rate | Frames | H0 max µs | H1 max µs | Deadline µs |
| --- | ---: | ---: | ---: | ---: |
|44100|32|20.292|7.208|725.624|
|44100|128|115.458|157.750|2902.494|
|48000|32|18.833|113.916|666.667|
|48000|128|16.708|9.500|2666.667|
|96000|32|2.166|5.125|333.333|
|96000|128|8.833|10.042|1333.333|
|192000|32|2.083|2.666|166.667|
|192000|128|19.584|23.416|666.667|
|384000|32|2.250|2.958|83.333|
|384000|128|8.167|8.750|333.333|

H1active maximum utilization is17.0874% of its deadline (48kHz,32frames). The candidate can be slower than H0on particular observations; the frozen gate compares deadlines and retained headroom rather than requiring every nanosecond to improve. Both allcandidate-deadline and all20half-H0-headroom gates pass.

## Audit, reproduction and limits

`audit.py` independently reloads all2240durations and20summary conditions, all140timed-output hashes and every frozen source/dependency hash. All pass; `NUMERIC-RECHECK.json` preserves the receipt. `timed-output.f32` retains every measured output word, indexed by `output_word_offset` and2×actualframes. It is a nativeFloat32 planar block stream, not an interleaved WAV. All outputs are finite.

Use `/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python run.py build` to rebuild the frozen private libraries/harness; `run.py run` intentionally refuses to overwrite existing captures. Repeating timing requires a separately copied/frozen output folder. `benchmark.cpp` contains the complete hoststub and callback boundary.

This screen concerns the raw SDK ABI only. It supplies no wrapper oversampling timing, Cortex/MPC scheduling, physical hardware latency, reference similarity score or exhaustive realtime guarantee. New inputs/CPU observations are not unseen sonic validation. No model adjustment, timing retry, source mutation, installation, deployment or device operation occurred.
