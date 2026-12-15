# OpenMPC release preparation

The user approved MIT licensing on December 15, 2026. This source branch is based on tested skin commit 8ba65f2 (0.2.11), retaining canonical raw DSP 0.2.5. No DSP, parameter, skin or runtime-binary changes are made for registration. Root LICENSE applies to original FATSTACK code; existing third-party notices remain intact.

The packaging tools are pinned to open-mpc/mpc-vst-plugins commit cdcc2008527e307fb631ccd0b0bfd1a38f68f7c9, which was current main for these checks. The original tested SDK ZIP SHA-256 is a310f17fbddf945b4e8fc3ec01a02a2a3eed783eed1abbaa23dc9003e7b846fc. It was unpacked into a release staging folder, with only plugin license/URL metadata and Content/LICENSE.txt added. sdk_release.py produces the per-CPU manifests/installers; sdk_zip.py produces the universal manual-install archive. RELEASE-CHECKS.json records archive hashes, checks and proof that binaries, all skin files, UID and Knob FX mappings are retained.

To package a staged SDK folder, from the root of a current OpenMPC tool checkout:

    python3 -B tools/sdk_release.py /path/to/staged/"Corey Nolet - VST - FATSTACK" --version 0.2.11 --id fatstack --repo cjnolet/fatstack-mpc --license MIT --requires "MPC OS 3.10.1 or later" -o /path/to/dist
    python3 -B tools/sdk_zip.py /path/to/dist/FATSTACK-0.2.11-mpc-sdk.zip /path/to/dist/FATSTACK-0.2.11-mpc-armv7.zip /path/to/dist/FATSTACK-0.2.11-mpc-aarch64.zip
    python3 -B tools/catalog_check.py /path/to/dist/FATSTACK-0.2.11-mpc-armv7.zip --catalog --expect-id fatstack --expect-repo cjnolet/fatstack-mpc --require-portable

Run the last check for aarch64 too. Both packages pass with five disclosed filmstrip-height warnings; see the saved check logs. The universal folder also passes the Akai SDK validator with zero errors/warnings. No hardware command is part of registration. The new 0.2.11 behavior still needs device feedback, so the initial release is a prerelease and claims no Verified status or CPU benchmark.
