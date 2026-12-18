# Fatstack 1.0 release preparation

Candidate built from main 43b23c1a with current Gain mapping and Gain–Fatness–Color order. Plugin/manufacturer: Fatstack / FreqHeads; MIT; stable UID CnFs and all 17 MPC parameter IDs. New instances and all seven factory programs select 1× oversampling. Saved explicit settings remain intact.

OpenMPC PR [#1678](https://github.com/open-mpc/mpc-vst-plugins/pull/1678) was merged. Its review requested `punch` and smaller filmstrips. Catalog preparation adds `punch`; generator and TUI now use 65 frames, keeping the largest image at 15860 pixels without shrinking the page or touch targets. Both CPU archives must pass the current upstream checker with zero warnings. FreqHeads is the user-approved brand; original MIT and third-party notices remain included.

The exact candidate passed the user's MPC XL (Gen2) / OS 3.11.0.12 checks on December 18, 2026. The repository's tested.json now records that version-specific result for OpenMPC. No Gen1 verification or universal reference-match claim is implied. Public release/tag and catalog publication remain pending.

Hardware check: load a new instance and confirm 1×; try all seven presets and confirm 1× each; play drums/bass and move all controls; test Oversampling selection/reselection and Mix popup; verify Q-Links, bypass, meters and idle recovery; save/reload a project, including a deliberately selected 2× mode; check stability and usable CPU. Record the result and exact package SHA-256 in the local installation receipt before updating verification status.

## Local validation and installation

Both ARM archives pass current OpenMPC `catalog_check.py --catalog --require-portable` with zero warnings; the updated registry passes. Core synchronization, sanitizer parity/features/Auto Gain/clipping, native and sanitizer preset/meter/idle/popup hosts and the SDK meter-aware host pass. The matched strict-compiler comparison preserves all 11,624,580 tested audio samples against main. One initial cross-compiler exact-audio comparison failed; matched-compiler native/sanitized comparisons passed. This does not establish bitwise identity between compilers.

The exact SDK archive was installed on MPC XL / OS 3.11.0.12 after a verified backup of 0.2.21. All 39 read-back file hashes match. The user explicitly saved the project and authorized an app restart; the SDK reports the app running again. Installation/restart are verified; the user subsequently confirmed that all requested hardware checks passed. Gen2 verification is recorded; Gen1 remains unverified. Private device paths and connection details are retained only in local installation evidence.

See VALIDATION.json and SHA256SUMS for package/source fingerprints. The catalog branch adds `punch` and pins its screenshot to the proposed 1.0 tag; publish that tag before submitting the catalog update. No public release, tag or catalog PR has been published by this preparation; the Gen2 verification record is prepared locally.

Hardware confirmation: the user answered “All checks passed on my MPC XL” after the exact 1.0.0 installation and authorized restart. This covers UI fit, new-instance 1×, audio/controls, presets, both popups, Q-Links and project save/reload. It is a user-reported functional test, not a measured CPU benchmark or certification of every Gen2 model.
