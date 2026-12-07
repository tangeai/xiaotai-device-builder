# BK7258 in the XiaoTai firmware checkout

The paths below are relative to `tangeai/xiaotai`. The examples were checked at
`main` (`b7ded74902cba660f9178838ffcee358a974cce2`) plus the BK7258 VoIP profile
updates (`00460c9`, `7a8adb5`). Read the selected revision's `AGENTS.md`,
`ARCHITECTURE.md`, board guide and Hardware IR or probe.

## Board identity and native build

Run `python3 tools/build.py --list-boards` and `python3 tools/build.py --validate`.
Preview `python3 tools/build.py --board <id> --variant <variant> --dry-run`.
Both BK7258 boards use the pinned AVDK `release/v3.1.1.10` with project patches.
Repeat without `--dry-run` for the selected native build, adding `--release` for
online release candidates (the default build profile is `development`). Read its
board guide for release flags and record the actual SDK commit, TiRTC archive
digest, board ID, build profile and AP/CP partition map. Retain application
ownership on the AP and check both native build caches against the selected SDK.
Read `platforms/beken/third_party/tirtc/manifest/build-info.env` before testing
peer compatibility. The baseline TiRTC Nano 2.6.3 Mini is TGTRP-only with
SCTP, SSL and DTLS disabled. Validate the configured TiRTC/WHIP peer transport
separately from SDK WebClient HTTPS and its certificate policy.

Consult `docs/development/pitfalls.md` before changing concurrency, room
signaling or touch/PTT input. On BK7258, C11 close-handoff atomics in
`platforms/beken/runtime/src/xiaotai_tirtc.c` must remain in
`.sram_spinlock_section` to satisfy the Cortex-M33 exclusive-monitor memory
region constraint, and PTT release delivery must not rely on a bounded control
queue alone (`test_bk_ptt_release_delivery.py`, `test_bk_touch_release_poll.py`).

| Board | Source baseline | Evidence to check |
|---|---|---|
| `lckfb-bk7258` | `touch-full/compact`, ST7789V2, FT6336, GC0308. Audio device calls and room support. | The manifest and current guide describe touch. The linked historical `probe-report.hardware.json` records touch as unsupported for its sampled configuration. Reconcile PCB/BOM and a new probe for touch-dependent work. |
| `mgkfb-bk7258` | `eyes-key/compact`, dual GC9D01, GC2145, S1/S2/S3 keys. WeChat calls, no touch, device calls or room support. | Use `docs/boards/mgkfb-bk7258/hardware-ir.json` and the fitted hardware. Physical PSRAM capacity remains unresolved at this baseline. |

Choose the interaction profile from the variant. For quick WeChat calling,
preserve the current interaction contract in
`docs/product/PRODUCT_INTERACTION_PROFILES.md` and verify selection of the
first WeChat contact in platform order, skipping device contacts. Use
`docs/development/SERIAL_COMMANDS.md` for portable intent and status commands
and `BK7258_SERIAL_COMMANDS.md` in the same directory for BK-specific commands
and AP console syntax. Follow the board guide for calibration and identity
preservation.

## Media and diagnostics

Use `docs/product/MEDIA_CONTRACT.md` and the pinned server protocol for the
current directional profile. Both BK boards report H.264 WeChat uplink on
stream 1, `down_video_mt=none`, legacy `screen_width=1` and `screen_height=1`
for uplink-only video compatibility, plus `aspect_ratio=4/3` (`1.3333333333`)
and `object_fit=contain` (`XIAOTAI_VOIP_CONTAIN=1`). Keep board- and
scene-specific `camera_rotation` aligned with the native AP `CMakeLists.txt`
(`lckfb-bk7258`: H5 `90`, VoIP `0`; `mgkfb-bk7258`: H5 `0`, VoIP `90`).
Both directions of 8 kHz A-law audio use stream 0. On incoming and outgoing
WeChat signaling, only `wx_room_type=video` enables the camera after call
activation. Voice, missing and unknown values select audio. Check the exact
profile serialization in `xiaotai_platform_client.c`. MGKFB sends an empty
`profiles.call` object to clear previously reported device-call support.
For LCKFB device calls, verify both parties' audio subscriptions and
generation-gated receive/cleanup. (Sources: `43c4307`, `1659a51`, `90de8ed`,
`00460c9`, `7a8adb5`.)

The documented AI path sends 16 kHz A-law and plays 16 kHz Opus with the actual
DAC PCM used as the AEC reference. The documented LCKFB 8 kHz call paths run
AGC, with AEC/NS pending board-specific validation. Keep duplex transport and
AEC acceptance as separate evidence, and apply mandatory AEC gates where the
requested port requires them.

For missing speech or shortened pauses, trace `xiaotai_audio.c` alongside the
shared `xiaotai_audio_buffer.h` and `xiaotai_audio_pause.h` under
`platforms/common/include/`. Playback deadlines use local monotonic time.
Sender timestamps position bounded silence within the current round and
stream. BK's native Opus PLC/FEC may cover short inferred gaps within its
documented budget. Test that one gap is compensated at most once, stale audio
stays isolated, and an end event or full queue of short packets releases
startup waiting. Capture actual writes and `pause-ms`/`plc-ms` summaries before
attributing missing words to the network. (Source: `3db4796`.)

Run `tools/tests/test_media_queue_policy.py`, `test_bk_audio_timing.py`,
`test_bk_call_ringtone.py` and `test_mgkfb_board.py` in the same directory
when relevant, plus the native board's `tools/test_contract.py`. Use
`bash tools/check.sh` for behavior changes and build each affected board.
Verify requested call directions, camera and power ownership, AEC on the
requested acoustic modes and repeated session cleanup on the target. Recheck
internal SRAM minimum and largest free block under concurrent media load.

## Artifact delivery and OTA

Read `docs/development/release-policy.md` and `BK7258_OTA_LAYOUT.md` in the
same directory. Use `python3 tools/package_validation_firmware.py --board <id> --variant <variant>`
after building, with `--beken-build-profile release` when packaging release
outputs. Deliver from `output/validation/<version>-candidate/<board-id>/`.
Use the board's `all-app.bin` for USB recovery or first flash and the native
SDK `app_pack.rbl` (CP + AP) for OTA. Bind separate digests to the full image
and the OTA payload, and reconcile the booted version/build and board ID.

Both current layouts use a staging partition and one executable AP/CP pair.
Upgrade older partition tables with the board-specific USB full image first.
Read the actual partition CSV and `platforms/beken/tools/build_identity.py`;
the baseline capacity check is `5 × RBL bytes ≤ 4 × staging bytes`. Check
offer routing by board model, chip and firmware family. The family is shared
across boards at this baseline. Verify the offer advances the product version,
or the build number within the same version. Check staged readback and digest,
idle admission and the final commit of a valid RBL header. For deployment,
note that the pinned SDK WebClient TLS (`tls_connect.h`) disables CA
verification by default; verify the metadata source and the RBL's board
identity independently of the returned digest. Keep the board's USB recovery
image for failed boot. In-place
install has no previous application slot to fall back to. Power-loss recovery
during CP/AP replacement requires board-specific evidence.

Run the applicable `tools/tests/test_bk_ota_{layout,artifact,worker}.py`
checks and `test_ota_check_interval.py` from the same directory. MQTT
`ota_check` waits for an online, bound, idle device and uses a different trigger
from the reconnect interval. BK upgrade status clears on reboot, so confirm
the running firmware identity on the serial console. Use
`BUILD_VERIFIED_HIL_PENDING` until the exact image has hardware evidence.
(Sources: `e678486`, `68980b2`, `d584dd7`, `1067172`.)
