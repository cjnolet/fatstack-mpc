# Remaining discriminator

Preserve these observations without adding a conditional production lookup.
First activation and reactivation require different initialization/history
explanations; an ordinary idle gap does not universally reset the down endpoint.

1. Change Color only after a prior-active path has already completed the idle
   timeout, with a time-matched never-active and continuous control. The current
   step occurs during silence before the expected timeout; it deliberately
   distinguishes gap duration from first activation but does not test that late
   step condition.
2. If testing parameter-event resets further, distinguish an unchanged request
   from a guaranteed changed-value excursion and return. Duplicate event
   filtering limits the negative same-value result. Freeze a small hypothesis
   before new audio; do not turn this into another target grid.
3. Keep no-op host-event splits and C0 controls. C0 itself shows a reactivation
   phase effect above1e-6 without a changed first feedthrough value, while active
   continuous-noise output is invariant across these phases.
4. Any proposed law must explain cold/static/up/down, both gap durations and
   continuous backgrounds together, with stable updates and multiple rates.
   Lock before a new seed. There is no supported v6 Color production change yet.
