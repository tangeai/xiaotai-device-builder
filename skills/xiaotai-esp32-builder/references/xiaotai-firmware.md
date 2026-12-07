# ESP32 in the XiaoTai firmware checkout

The paths below are relative to `tangeai/xiaotai`. The examples were checked at
`b7ded74902cba660f9178838ffcee358a974cce2`. Use the manifest, code and board
guide from the revision being built.

## Board and SDK selection

Read `AGENTS.md`, `ARCHITECTURE.md` and the selected board guide. Run
`python3 tools/build.py --list-boards` and `python3 tools/build.py --validate`.
Preview with `python3 tools/build.py --board <id> --variant <variant> --dry-run`.
Match the manifest's Hardware IR against the PCB, fitted peripherals and, for
P4, the silicon revision. The M5Stack CoreS3-Lite variant is `ili9342c` at this
baseline. Use the variant's interaction and layout profiles for UI and keys.

Activate with `. tools/activate_esp_idf.sh`, verify `idf.py --version` against
the manifest, and repeat the preview command without `--dry-run` to build (add
`--release` for online release candidates). The two S3 projects and Waveshare
P4 use ESP-IDF 6.1.1 here. The standalone Device Kit keeps its separate 5.5.4
toolchain and TiRTC packages. Read each target's
`platforms/esp-idf/third_party/tirtc/*/manifest/build-info.env` before testing
peer transport compatibility: the checkout's ESP32-S3 and ESP32-P4 packages are
TiRTC-Nano `v2.6.3 mini` (`tgtrp-only`, `SCTP`/`SSL`/`DTLS` disabled, bundled
Mbed TLS 3.2.1; the S3 archive is built on ESP-IDF 6.0.3 while the app builds
on 6.1.1).

On Waveshare P4, compare the chip revision, effective sdkconfig, SDK manifest
and linked archive. PCB V1.0 and chip revision are independent. At this
baseline enabling `CONFIG_ESP32P4_SELECTS_REV_LESS_V3` requires
`rev-lt3-idf6.1.1`. The other branch requires a configured minimum revision
of 3.1 or higher and `rev-ge3-idf6.1.1`. Update the Hardware IR's SDK path
and archive digest together with sdkconfig when changing profiles.
See `components/tirtc_sdk/CMakeLists.txt` in the native P4 project and the
matching TiRTC package below `platforms/esp-idf/third_party/tirtc/`. Record the
archive SHA-256 and check the effective config after changing SDK profiles.
(Source: firmware change `e678486`.)

The pre-v3 and v3.x P4 builds need separate bootloaders and application images.
Read the silicon revision from esptool or boot output and inspect the image's
revision range before flashing. This checkout's default Waveshare project
uses the pre-v3 path for its v1.3 board. The newer TiRTC path has a v3.1
minimum, so treat v3.0 as outside this project's supported range. A suitable
newer SDK archive must pass the native build checks. Verify PCB and
peripheral configuration and run HIL for the selected revision before
claiming firmware support. The move from v1.3 to v3.2 changes the memory
layout and repurposes package pin 54 from NC to VDD_HP.
[Espressif P4 revision change notice](https://documentation.espressif.com/en/pcn202600801.pdf)

## S3 controls and ESP32-C3 scope

LCKFB S3 and M5Stack CoreS3-Lite share `touch-full/compact` product behavior.
Reuse product intents and the view model. Match GPIO, touch coordinates,
power sequencing, codecs and peripheral devices to the selected board.
LCKFB uses GPIO0 as the active-low AI key and a PCA9557 expander. CoreS3-Lite
uses GPIO0 for audio MCLK, uses AXP2101/AW9523B for board control, and sends
product intents through touch. Its power/reset controls retain their hardware
functions. See both guides under `docs/boards/` and
[product controls](product-controls.md) before adding a shared mapping.

ESP-IDF supports ESP32-C3 as a separate target. At this baseline XiaoTai has
neither a C3 board manifest nor a C3 TiRTC package. For a standalone C3 audio
port, obtain a matching C3 archive before integration and measure internal
heap, codec and duplex/AEC feasibility on the chosen board. For C3 as a P4
Wi-Fi coprocessor, ESP-Hosted documents SPI/QSPI configurations. Waveshare's
current build uses C6 with SDIO, so a C3 change requires a matching transport,
wiring and both ends' firmware, with fresh network and media validation.
[ESP32-C3 datasheet](https://documentation.espressif.com/ESP32-C3_Datasheet_en.pdf) ·
[ESP-Hosted MCU transport setup](https://github.com/espressif/esp-hosted-mcu/blob/main/docs/getting-started-mcu.md)

## Directional media and AI playback

Read `docs/product/MEDIA_CONTRACT.md` and the pinned server protocol. Verify
the serialized `POST /v1/device/profile` payload and actual subscriptions.
Stream and device-call directional codec fields use arrays. WeChat VoIP uses
strings. The two S3 boards send MJPEG on WeChat video stream 1 and report
`screen_width=320`, `screen_height=240`, `down_video_mt=none`,
`aspect_ratio=1.3333333333`, `object_fit=contain`, and board-specific
`camera_rotation` (`lckfb-esp32s3`: 270°; `m5stack-cores3-lite`: H5 180°, VoIP
90°). P4 sends H.264 on stream/VoIP and MJPEG on device calls, and receives
MJPEG on device calls and WeChat VoIP (`screen_width=640`, `screen_height=480`,
`camera_rotation=180`, `down_video_rotation=0`, `aspect_ratio=0.75`,
`object_fit=contain`, `video_res_mode=fit_screen`, with local 90° clockwise
rotation of WeChat downlink MJPEG independent of uplink `camera_rotation`). For
both incoming and outgoing WeChat signaling, only `wx_room_type=video` enables
the available video directions. Voice, missing and unknown values select audio.
Check both directions of A-law audio on stream 0. The two S3 boards support
audio-only device calls. When validating device calls, confirm local
subscriptions to the peer and remote subscription gating of each send path
independently. Save first-packet and teardown evidence.
(Sources: `43c4307`, `1659a51`, `90de8ed`.)

For missing syllables or compressed pauses, inspect
`platforms/common/include/xiaotai_audio_buffer.h` and
`xiaotai_audio_pause.h` alongside the ESP playout adapter. AI playback uses a
bounded ordered queue and adapts startup to actual packet duration. A full
queue of short packets or a short-answer end signal must release startup
waiting. Real-time talk uses a separate policy that evicts the oldest pending
item under pressure while preserving worker-owned data. Local monotonic time
drives deadlines and underrun decisions. The sender's media clock places
bounded silence within the current round and stream. The ESP decoder path at
this revision uses silence for gaps. Keep stale generations out and verify
actual PCM output before attributing missing speech to reception or buffering.
(Source: `3db4796`.)

Use `tools/tests/test_media_queue_policy.py` and `test_esp_ai_playout.py`
for playout. For calls, use `tools/tests/test_s3_audio_calls.py`,
`test_device_call_subscriptions.py` in the same directory, and the P4 native
project's `tools/test_voip_profile.py`. Follow the checkout's test workflow and
run `bash tools/check.sh` for behavior changes. Shared media changes require
affected native builds, including Beken when the policy changes there.
Verify actual call directions, first audio/video frames, weak-network
recovery and mode-specific AEC on hardware. Use `docs/development/SERIAL_COMMANDS.md` for version, status, and commands
applicable to the selected board. Check `docs/development/pitfalls.md` before
changing unbind, MQTT readiness, wake-ack audio admission, or room signaling:
NVS unbind erase (`runtime_config_clear_tirtc()`) must run on an internal-RAM
stack task rather than a PSRAM stack (`test_unbind_flash_stack.py`), MQTT
online requires SUBACK on both command and notification subscriptions
(`test_esp_signal_recovery.py`), and wake-ack preroll admission is token-gated
(`test_wake_ack_overlap.py`, `test_wake_audio_boundary.py`).

## Firmware delivery and OTA

Read `docs/development/release-policy.md` before building or delivering a
candidate. Use `python3 tools/package_validation_firmware.py --board <id> --variant <variant>`
after the native build. Deliver from `output/validation/<version>-candidate/<board-id>/`
with the package manifest, source and build identity, and artifact digests.
Record the application BIN and ELF identities for boot/HIL correlation. Note
that `package_validation_firmware.py` leaves `source_commit` empty for ESP
packages and records the current HEAD separately as `packaging_source_commit`
(`test_esp_package_identity.py`), because binary identity does not prove source
commit provenance. The public complete image is the merged BIN, assembled from the selected native
build's `flasher_args.json` at base `0x0`, including P4 OTA initialization data.
That complete USB image overwrites NVS in the intervening ranges. Plan to
configure Wi-Fi and bind again after flashing it.
An OTA update uses the application BIN for that board and variant. For a legacy
partition layout, follow the board's USB migration guide first.

On ESP OTA changes, verify offer routing by board model, chip and firmware
family. The family is shared across boards at this baseline. The offer must
advance the product version, or the build number within the same version.
The current OTA request has no P4 silicon revision field. Before serving
both P4 branches, verify how the deployment distinguishes and routes the
revision-specific images to devices with the same board and chip model.
Verify the downloaded app descriptor's project, version and build along with
length, digest and idle admission. Check writes to the inactive
application slot, confirmation after the new firmware's profile is accepted,
and rollback when confirmation fails. On P4, OTA flash writes also exercise
cache-safe DSI/CSI interrupts and internal placement of the camera GDMA
transfer setup. Check `tools/tests/test_esp_ota_layout.py`,
`test_esp_ota_worker.py` and `test_p4_ota_display.py`. Confirm on hardware that
display and camera recover during and after an update, and compare the booted
version/build to the candidate. For MQTT `ota_check`, replay deferred checks
while busy and the separate reconnect interval with
`tools/tests/test_ota_check_interval.py`. Report a build awaiting hardware
validation as `BUILD_VERIFIED_HIL_PENDING`.
(Sources: `e678486`, `68980b2`, `d584dd7`, `1067172`.)
