from pathlib import Path
import copy, hashlib, json

R=Path('/Users/cnolet/.codex/worktrees/fatstack-scalar-028/FATSTACK')
BASE=Path('/Users/cnolet/Documents/New project 2/FATSTACK-build/fatstack-mpc')
V9=BASE/'measurements/refinement-v9-2026-12-15'
def write(rel,text):
    p=R/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(text.strip()+'\n')

write('README.md', '''
# Fatstack

Make your leads bigger, your bass hit harder, and your drums demand attention. Fatstack adds body, punch, and attitude to put your sound front and center.

Fatstack by FreqHeads adds weight, warmth and punch through stereo saturation and peak compression. Shape tone with Gain, Fatness and Color, blend with Mix, and manage level with Auto Gain, Output and stereo peak meters. Original code is MIT licensed; third-party notices are retained.

## Local raw 0.2.9 and MPC 0.2.21

Gain now spans −36 to +36 dB, matching the measured Sausage Fattener range. A shared float inverse preserves representable Gain targets through the desktop parameter interface. The MPC version incorporates the approved Gain–Fatness–Color layout and Q-Links, forwards normalized Gain directly, and repairs recognized old-range saved Gain values before refreshing controls. Permanent plugin identities and parameter IDs/order are retained.

The fresh Gain study passes all nine declared encoding gates: all 42 held windows match the reference bit for bit, and 41/42 complete recordings remain within 1e−6 FS. The remaining 44.1 kHz/+36 dB startup case and broader Color/dynamics differences remain. Complete recordings include silence, startup and tails; none of these 42 recordings is wholly bitwise identical. This is progress toward the reference, not whole-plugin sonic identity.

The local MPC package retains 17 parameters, default 4x oversampling, Auto Gain Off, Mix 100%, 32-frame latency and Output-preserving factory programs. Native/ARM builds, validator, integration and dedicated saved-state checks pass. The generic SDK host's four volatile-meter comparisons still fail, as on unchanged UI20; the established meter-aware host passes all persistent controls. No 0.2.21 device installation or binary release was performed here.

![Fatstack interface](mpc-skin/skin-preview.png)

This offline preview uses illustrative settings, including Auto Gain On; new instances default to Off. It is not a hardware capture.

- [MPC controls and local status](mpc-skin/README.md)
- [User guide](docs/USER_GUIDE.md)
- [Build instructions](docs/BUILD.md)
- [Core sharing](mpc-skin/CORE-SHARING.md)
- [Reference matching policy](docs/REFERENCE-MATCHING-POLICY.md)
- [Gain correction and retained validation limits](measurements/refinement-v9-2026-12-15/README.md)

Old saved dB values are retained within measured float quantization; normalized automation uses the expanded range and must be reviewed. For raw reference comparisons use the macOS raw plugin. The enhanced MPC path adds oversampling, Mix, Auto Gain, Output and latency; its internal core-parity checks use 1x, Auto Gain Off, Mix 100% and Output 0 dB.
''')

write('docs/BUILD.md', '''
# Building raw 0.2.9 and local MPC 0.2.21

The root `plugins/Fatstack` and `desktop` directories contain raw 0.2.9 and its Gain-precision adapter. The MPC project is `mpc-skin/plugins/Fatstack`, version 0.2.21. Build and package the latter for MPC hardware. See [desktop instructions](../desktop/README.md) for the universal macOS VST3.

```sh
python3 mpc-skin/sync_core.py --check
python3 mpc-skin/tests/run_core_checks.py --sdk "$MPC_SDK" --output ../core-checks
python3 "$MPC_SDK/tools/build.py" mpc-skin/plugins/Fatstack
python3 "$MPC_SDK/tools/validate.py" mpc-skin/plugins/Fatstack
```

The generator also copies the shared FloatGainMapping header and hashes it in CORE-SYNC.json. The raw processor is changed only in Gain range/version relative to raw 0.2.8; the desktop adapter avoids loss of decoded float Gain targets. The MPC wrapper forwards normalized Gain and locally observes recognized legacy MPCP v2 Gain records. The shared SDK is unchanged.

Native/ARM32/ARM64 builds and validator pass with zero errors/warnings. Core parity, features, Auto Gain, clipping, legacy state, presets, meters and native/sanitized popup checks pass. The unmodified generic SDK host fails four volatile-meter state equalities, also reproduced on UI20; the existing meter-aware host checks all seven persistent controls successfully. Retain this failure and the independent negative controls.

The [UI21 report](../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md) retains commands, source locks, native/sanitized hosts and dedicated Gain-state checks. These tests include actual UI20 states and an unfused-mapping supplement. Legacy binaries remain independent state/negative controls, not current-core audio oracles. Build outputs, licensed reference binaries and raw WAVs stay local; tracked manifests retain their hashes. Frozen reports can contain absolute staging paths.

The verified local SDK archive is `fatstack-0.2.21-mpc.zip`, SHA256 `5914e1447ed1f32d1872678c65f731e8c2c84ab0b376821e05d68532226b5eee`. Its 39 members match the validated build and package-only documentation. The archive is local, not a binary release. The SDK folder name is `FreqHeads - VST - Fatstack`; MPC OS 3.10.1+ and Enable Enhancements/External Plugin Support are required. No installation, restart or catalog publication is part of this checkpoint.
''')

p=R/'desktop/README.md'
s=p.read_text()
old='To install, copy `Fatstack.vst3` into `~/Library/Audio/Plug-Ins/VST3/`, then rescan plugins in your DAW. The build does not install automatically.'
new='''Raw 0.2.9 corrects Gain from −24…+24 to −36…+36 dB. FloatGainMapping supplies a stateless inverse of the explicit float FMA mapping so JUCE's plain/normalized conversion preserves representable Gain targets. Exhaustive parameter-only testing covers all 1,065,353,217 normalized float words in [0,1]. All 41 tested new saved Gain values recall exactly through five actual VST3 reloads; old208→new values differ by at most 1.90735e−6 dB. Existing normalized automation rescales with the expanded range, even when saved plain state migrates successfully.

The [fresh Gain confirmation](../measurements/refinement-v9-2026-12-15/gain-inverse-confirmation/REPORT.md) passes all nine frozen encoding gates, with 42/42 exact held windows and 41/42 complete recordings within 1e−6 FS. The 44.1 kHz/+36 dB startup failure and broad Color/dynamics errors remain. Apple Silicon, Intel and native predictions match bit for bit over 56,624,372 sample values per role in that cohort. Reused actual automation checks retain the four hot-reference failures and confirm no regression; they are not new independent validation.

The signed universal local 0.2.9 bundle was copied byte for byte from the validated H2 artifact and verified again with strict codesign. No installation was performed. To install after deciding to use this local candidate, copy `Fatstack.vst3` into `~/Library/Audio/Plug-Ins/VST3/`, then rescan plugins in your DAW. The build does not install automatically.'''
assert old in s
p.write_text(s.replace(old,new))

write('mpc-skin/README.md', '''
# Fatstack 0.2.21 — local integration

Fatstack is a stereo saturation and peak-compression effect by FreqHeads. This local build combines raw DSP 0.2.9 with the approved Gain–Fatness–Color layout and the current popup lifecycle. The main controls run Gain left, Fatness middle, Color right; screen Q-Links 13–16 follow Gain/Fatness/Color/Output. Gain spans −36…+36 dB. Native/ARM builds and local integration checks pass. This build has not been installed or published.

Oversampling opens a labeled 1x/2x/4x/8x popup. Selecting any row closes it, including the current choice. MIX opens a horizontal slider and closes about 400 ms after edits stop. Tap outside either popup to cancel. There are no X controls. Popup timing and refresh operate without host idle callbacks or audio processing.

All 17 parameter IDs/order and the CnFs UID are retained. Defaults remain 4x oversampling, Auto Gain Off and Mix 100%. Output is −24…+12 dB; meters span −60…+6 dBFS; latency is 32 frames. Factory programs preserve the live Output trim; saved chunks restore their own values. Popup state is transient and closes on reset, preset or chunk load. The worker pauses/joins around restore and joins before effect destruction.

New-range v2 Gain states retain their normalized words in the tested cohort. Recognized old-range v2 Gain records restore their saved dB through a local bounded observer; v1 retains its plain-value route. Native/sanitized old-state errors remain below 2e−5 dB. This is bounded float compatibility, not sample-identical old-project recall. External normalized automation rescales with the wider range. Other state loading remains with the unchanged SDK.

The 0.2.18 interface was confirmed on MPC XL / OS 3.11.0.12. Exact 0.2.21 layout/audio, CPU and Gen1 behavior remain untested on hardware. Raw Gain accuracy is separately measured; the enhanced wrapper intentionally adds oversampling, aligned Mix, Auto Gain and Output trim. Its internal parity path uses 1x, Auto Gain Off, Mix 100%, Output 0 dB and accounts for the 32-frame delay. Default 4x is not the raw reference-comparison configuration.

The preview uses illustrative control values, including Auto Gain On; actual defaults remain Off. See [the user guide](../docs/USER_GUIDE.md), [source integration](INTEGRATION.md), [core sharing](CORE-SHARING.md), [build instructions](../docs/BUILD.md) and [UI21 evidence](../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md). The expected installation folder remains `FreqHeads - VST - Fatstack`. This checkpoint performs no device deployment or publication.
''')

write('mpc-skin/CORE-SHARING.md', '''
# Shared raw 0.2.9 core for local MPC 0.2.21

Canonical source is `../plugins/Fatstack/src/Fatstack.cpp`, SHA256 `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`. Relative to accepted raw0.2.8 it changes Gain range to −36…+36 dB and version only. The separately validated H2 desktop adapter preserves float Gain targets with FloatGainMapping; its source is not the range-only adapter contained in the historical UI21 assembly.

`sync_core.py` materializes the self-contained `plugins/Fatstack/src/FatstackCore.h`, math helper, FloatGainMapping, third-party notices and `CORE-SYNC.json`. Processor adaptations remain the class/constructor rename to FatstackCore, suppression of the raw entry point and internal rate cap from 384 kHz to 3.072 MHz for 8x oversampling. FloatGainMapping is copied byte for byte, SHA256 `04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c`. No per-setting table, fitted audio gain or sample correction is added.

The wrapper exposes 17 stable parameters, defaults to 4x, reports 32-frame latency and adds oversampling, Auto Gain, aligned Mix, Output and peak meters. It forwards normalized Gain during reset and processing. A local bounded observer repairs recognized old-range MPCP v2 Gain values before UI refresh; global SDK loading remains unchanged.

These features change audio relative to the raw four-control processor. Internal parity uses 1x, Auto Gain Off, Mix 100%, Output 0 dB and accounts for the known 32-frame delay. Full raw reference accuracy scores remain unaligned and retain startup/tails. Neither internal parity nor the raw Gain cohort establishes whole-plugin sonic identity.

Two contained diagnostic controls in the UI21 evidence use this generated raw209 header: pre-popup-new-core for popup audio checks and meter-wake-current-new-core for recovery negative controls. Historical binaries remain separate state/negative controls. Native/ARM builds and local integration checks pass; no installed artifact is changed. See [the source integration report](../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md).
''')

write('mpc-skin/INTEGRATION.md', '''
# Local 0.2.21 source integration

This checkpoint combines validated raw0.2.9/H2 Gain encoding with current UI20 and the approved UI-only layout donor `07839e23e3720a9cfef8b4f24d22d90377c93a11`. The donor's nine files were applied minimally; no old UI19 wrapper/core replaced the current source. Main controls are Gain/Fatness/Color left to right, Q-Links 13–16 are Gain/Fatness/Color/Output, and the −5 dB preview uses the new 72 dB span. Caption tiles are moved exactly; all other 28 runtime PNGs match UI20.

Raw processor SHA256 is `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`. The root H2 desktop adapter SHA256 is `6cf6cec2f32e39aac59e4e125699416a0bbf02c18512730a2cf57688b92ad5c0`; FloatGainMapping is `04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c`. All promoted runtime/test bytes match the tested candidates. Live documentation is updated separately; frozen reports retain their original wording and failures.

The wrapper retains 17 IDs/order, CnFs identity, 4x default, Auto Gain Off, Mix 100%, Output-preserving programs, 32-frame latency, idle recovery, clipping and popup worker. Gain is −36…+36 dB and forwards normalized values to the core. A bounded local MPCP v2 observer repairs only recognized old-range Gain records after successful SDK loading and before UI refresh. V1 keeps its plain route; malformed data keeps existing SDK behavior. New v2 states retain sampled normalized words exactly; old-state dB compatibility is measured float accuracy. Existing normalized automation rescales.

Native/ARM32/ARM64 builds and validator (zero errors/warnings), core parity (2,293,095 samples, max0), features, Auto Gain, clipping, presets, legacy states, meter recovery and popup checks pass. Native/sanitized dedicated Gain-state runs each pass 101,238 primary and 3,788 unfused-supplement checks. The generic SDK host's four volatile-meter state equalities fail on both this candidate and unchanged UI20; the established meter-aware host passes all seven persistent controls. No failed result is replaced.

The verified SDK ZIP is `fatstack-0.2.21-mpc.zip`, SHA256 `5914e1447ed1f32d1872678c65f731e8c2c84ab0b376821e05d68532226b5eee`, with all39 members checked. The exact package remains local. UI0.2.18 hardware feedback is historical and does not validate UI21. No device installation/restart, binary release or catalog publication was performed.

Evidence: [UI21 report](../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md), [frozen source/evidence manifest](../measurements/refinement-v9-2026-12-15/gain-ui21/CHECKPOINT-MANIFEST.json), [Gain confirmation](../measurements/refinement-v9-2026-12-15/gain-inverse-confirmation/REPORT.md), and [current metadata](INTEGRATION.json). Earlier UI20 evidence and all historical metadata are retained.
''')

write('mpc-skin/CANDIDATE-UI21.md', '''
# Local 0.2.21 candidate

The tested candidate is now reconciled into this source checkpoint. See [INTEGRATION.md](INTEGRATION.md) for current validation, state compatibility and deployment status. The original prebuild candidate note is retained unchanged in the [frozen UI21 source snapshot](../measurements/refinement-v9-2026-12-15/gain-ui21/project/mpc-skin/CANDIDATE-UI21.md).

Main controls are Gain/Fatness/Color, Gain spans −36…+36 dB, all17 IDs/order remain stable, and the shared raw209 core/helper match the tested candidates. Native/ARM builds and local integration/state checks pass. This build has not been installed, restarted or published and is not claimed sonically identical to the reference.
''')

p=R/'docs/USER_GUIDE.md';s=p.read_text()
s=s.replace('| Gain | Adjusts the wet processing path\'s gain response, from -24 to +24 dB. |', '| Gain | Drives the wet processing path, from −36 to +36 dB. This changes how later compression and limiting respond; Output controls the final mixed level. |')
s=s.replace('while local 0.2.20 combines that interface with raw 0.2.8 and passes local integration validation and awaits separate hardware testing.', 'while local 0.2.21 combines the Gain–Fatness–Color layout with raw 0.2.9 and passes local integration validation; its hardware behavior remains untested.')
s += '''
## Gain layout and compatibility

The main knobs are Gain on the left, Fatness in the middle and Color on the right. Screen Q-Links 13–16 follow Gain/Fatness/Color/Output; parameter IDs/order and Program Mode mappings remain unchanged. Gain previously spanned −24…+24 dB. Saved dB values migrate within the tested float tolerance, while external normalized automation covers the new −36…+36 dB span and should be reviewed. Factory programs start Gain at 0 dB and preserve the current Output trim.

Reference comparisons use the raw macOS plugin. The enhanced MPC path adds processing features; its internal core-parity configuration is 1x oversampling, Auto Gain Off, Mix 100% and Output 0 dB, accounting for its fixed latency. Default4x intentionally differs from that configuration. Matching is incomplete: remaining startup, Color and dynamics errors are recorded in the [Gain validation report](../measurements/refinement-v9-2026-12-15/README.md).
'''
p.write_text(s)

p=R/'docs/REFERENCE-MATCHING-POLICY.md';s=p.read_text()
needle='The other chat owns MPC UI, catalog publication and device feedback.'
assert needle in s
s=s.replace(needle, 'The raw0.2.9 Gain correction passes its fresh encoding gates; 42/42 held windows are bitwise exact, while only41/42 complete recordings pass1e−6FS and none is wholly bitwise identical. The remaining startup case and broad Color/dynamics errors remain open. These finite Gain results do not establish whole-plugin identity.\n\n'+needle)
p.write_text(s)

p=R/'mpc-skin/INTEGRATION.json';m=json.loads(p.read_text())
old=copy.deepcopy(m['current_local_integration'])
assert old['version']=='0.2.20'
m.setdefault('historical_local_integrations',[]).append(old)
package=V9/'gain-ui21/packages/fatstack-0.2.21-mpc.zip'
m['current_local_integration']={
 'version':'0.2.21','root_dsp_version':'0.2.9',
 'root_dsp_baseline_commit':old['root_dsp_commit'],
 'root_dsp_sha256':'094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b',
 'generated_core_sha256':'58c9c0de17c722fe618760b23cd22659c9cba7861740140efb6a82873e0e81f9',
 'gain_helper_sha256':'04ab6e7f012c8677919fbc17dac1b23def030954ed98313dda9c5cd18d37a54c',
 'desktop_adapter_sha256':'6cf6cec2f32e39aac59e4e125699416a0bbf02c18512730a2cf57688b92ad5c0',
 'wrapper_source_baseline_git_tip':'1c395691d314054e343bd14843034448789d2838',
 'layout_donor_commit':'07839e23e3720a9cfef8b4f24d22d90377c93a11',
 'wrapper_change':'version221; Gain−36..+36; normalized Gain forwarding; bounded recognized old-range MPCPv2 Gain repair before UI refresh',
 'wrapper_parameter_count':17,'skin_png_count':29,'main_knob_order':['Gain','Fatness','Color'],
 'screen_qlinks_13_to_16':['Gain','Fatness','Color','Output'],'other28_runtime_pngs_byte_identical_UI20':True,
 'defaults':{'oversampling':'4x','auto_gain':'Off','mix_percent':100},'latency_frames':32,
 'gain_range_db':[-36,36],'output_range_db':[-24,12],'meter_range_dbfs':[-60,6],
 'factory_programs_preserve_output':True,
 'reference_core_parity_configuration':{'oversampling':'1x','auto_gain':'Off','mix_percent':100,'output_db':0,'internal_only_delay_accounting_frames':32},
 'local_candidate_evidence':'../measurements/refinement-v9-2026-12-15/gain-ui21/REPORT.md',
 'source_evidence_manifest_sha256':'61ff6add611e33985ea41032922a5d60d48e5ceb893999b05364e19920d02b02',
 'package_filename':package.name,'package_sha256':hashlib.sha256(package.read_bytes()).hexdigest(),
 'package_bytes':package.stat().st_size,'package_members_byte_verified':39,
 'native_arm32_arm64_builds':'PASS','sdk_validator':{'errors':0,'warnings':0},
 'native_and_sanitized_integration_hosts':'PASS; historical and independent negative controls retained',
 'generic_sdk_host':'FAIL four volatile-meter state equalities, reproduced unchanged UI20; meter-aware persistent-control host PASS',
 'canonical_parity_samples':2293095,'canonical_parity_max_error':0,
 'dedicated_gain_state_checks_per_native_and_sanitized_run':101238,
 'unfused_gain_supplement_checks_per_run':3788,
 'old_state_plain_db_error_gate':2e-5,
 'normalized_automation_compatibility':'Rescales with expanded Gain range; review old automation.',
 'raw_reference_gain_confirmation':{'conditions':42,'held_windows_bitwise_exact':42,'complete_within_1e_minus6_FS':41,'complete_bitwise_exact':0,'all9_encoding_gates_pass':True,'whole_plugin_identity_established':False},
 'device_operations_performed':False,'release_or_catalog_publication_performed':False,
 'hardware_status':'Exact0.2.21 untested on hardware. Earlier UI0.2.18 interface confirmation remains historical.',
 'preview_status':'Offline illustrative settings include AutoGainOn; actual defaultOff.'}
p.write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
print('Updated 10 live documentation/metadata files; frozen candidates untouched.')
