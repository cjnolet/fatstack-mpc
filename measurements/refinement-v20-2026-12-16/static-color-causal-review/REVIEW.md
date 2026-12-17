# Static Color causal review

Source and already-admitted completed-report inspection only. No candidate, new experiment packet, numerical model, PCM reduction, build, plugin load, reference measurement, Git or device action was performed. H2/Gain-prefix Q outputs were not opened. Root owns any subsequent design, freeze and execution.

## Established owned-source facts

The admitted `static-carrier-trace/comparison/COMPARISONS.json` reports all ten matched-history pairs equal across the full 16,549-row common window, with source-zero premises true. `RECEIPT-render.json` reports all twenty ON and twenty OFF complete-cache checks, all twenty ON/OFF audio equalities and instrumentation controls passing. These reports establish the accepted implementation's behavior; they do not expose reference internals or establish equality of RIGHT filter memories.

Canonical `plugins/Fatstack/src/Fatstack.cpp` SHA-256 `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b` resets per-channel memories and Color endpoints at lines 274–285, updates shared Color smoothers at 315–316, calculates absolute target endpoints and indexed interpolation at 322–328, and assigns the same coefficients to each channel at 373–378. The shared maximum detector follows Color at 393–395. A change of homogeneous zero-preserving LEFT filter state coordinates alone cannot introduce history separation with these equal controls, coefficients, input and zero initial state. This is a limited owned-Color argument, not a whole-plugin or private-reference exclusion.

Closed V19 `static-history-diagnostic-jsonfix/analysis/DIAGNOSTICS.json` is explicit about channels: quarter-Gain local background-history contrast peaks at `1.161692452269472e-20` LEFT and `7.273392199635964e-8` RIGHT. The LEFT zero-probe onset is approximately `9.3e-18`; the LEFT positive-full matched-zero response-history contrast peaks at `2.383092612201288e-10`. The large stereo background maximum must not be described as LEFT forcing. These are stored facts from one acquisition per history, not proof of a particular coefficient, state, forcing or lifecycle mechanism.

## Same-value parameter delivery

The proposed Color no-op is **not suppressed by equality checking in the inspected host/JUCE path**:

1. `desktop/OfflineRender.cpp:88–119` resolves each parameter and unconditionally calls `setValueNotifyingHost(static_cast<float>(normalized))` at line 116. Events are applied before the next process call at 320–332; an event manifest by itself is not runtime delivery instrumentation.
2. JUCE `juce_AudioProcessorParameter.cpp:59–62` unconditionally calls `setValue(newValue)` and then sends listener messages.
3. `juce_VST3PluginFormatImpl.h:2019–2023` implements the hosted VST3 setter by unconditionally setting `cachedParamValues` and pushing the edit-controller update.
4. `juce_VST3Common.h:1596–1598` sets the Float cache and its changed flag. `juce_FlagCache.h:161–164` exchanges the value and sets the flag without testing old/new equality. Flag setting uses `fetch_or`; `ifSet` consumes the flag. Equality checking in `setValueWithoutUpdatingProcessor` at Impl.h:2029–2032 is a different, processor-to-host synchronization path.
5. `juce_VST3PluginFormatImpl.h:2480–2499` supplies `inputParameterChanges`, clears old queues, consumes the cache flag, appends the value at sample offset zero, and calls `processor->process(data)`. `ParameterChanges::set` at 1944–1949 calls `HostToClientParamQueue::append` at 1756 onward. The queue exposes the stored Float as a VST3 parameter value through `getPoint` at 1727 onward.

Repeated setters of one ID between process calls coalesce into one flagged final Float; this is not suppression of a sole same-value setter. A single additional Color setter at the existing Gain-event boundary yields a Color queue point without introducing an extra callback split. Distinct Gain and Color IDs are independent. Controller dispatch calls public `setParamNormalized` directly on the message thread (Impl.h:133–141), or later from its cache (153–156). The proprietary controller/processor may itself ignore an unchanged value; that is precisely an unknown, not evidence that the host failed to deliver it.

This is a source-path conclusion. No new executable-to-source provenance check or runtime queue instrumentation was performed; a future acquisition must bind its actual host executable and JUCE source/toolchain before relying on this path.

## Bounded next discriminator, not an execution plan

One causal hypothesis worth testing is that a Color parameter notification refreshes hidden settled coefficient/control state. Accepted209 calculates absolute targets without a Color setter branch; the admitted static protocol has a Gain no-op and no Color event.

A minimal future public-API comparison would retain that entire protocol, original Gain event, input and frame schedule and add exactly one Color `0.25f` setter at the already-existing frame 168000 boundary (936000 in the silent-prefix run). Fixed quarter-Gain cold/silent histories with zero/positive-full/negative-full probes and fresh A/B acquisitions would separate event-sensitive behavior from unchanged processing. The unchanged comparison and repeatability checks must pass before interpreting a post-event difference; all raw failures remain failures. No candidate or target-precision choice follows merely from this test.

If the Color event changes only subsequent reference behavior, an event-sensitive public response has been established and its effects can be isolated further. If it has no effect, reject this particular same-value-notification hypothesis. That null does not rule out different-value events, activity-dependent updates, other coefficient histories, private RIGHT memories or linked downstream state. The existing failed V3/V4/V6 Float compositions remain closed; this review provides no basis for reopening them.

The separately considered RIGHT-polarity test has narrower value: a sign-sensitive change could identify a cross-channel audio-history path, but sign invariance would still leave magnitude-based dynamics and control history unresolved. It is not selected here as a replacement precision experiment.

All inspected source/report paths and their exact byte hashes are recorded in `SOURCE-PINS.json`. No subsequent experiment is authorized by this review.
