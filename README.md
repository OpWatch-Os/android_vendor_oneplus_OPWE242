# OnePlus Watch 3 43 mm (`OPWE242`) — Hybrid Vendor Tree

Hybrid proprietary vendor tree for the experimental **OpWatch-Os Android 17 / ARM32 (`armeabi-v7a`, `zygote32`)** bringup on **OnePlus Watch 3 43 mm (`OPWE242`, Qualcomm `monaco` / SW5100)**.

## Contents

- **`OPWE242-vendor.mk`** — 796 `PRODUCT_COPY_FILES` rules deduplicated against AOSP 17 Soong-built vendor targets; automatically inherited by `device/oneplus/OPWE242/device.mk`.
- **`proprietary/vendor/`** (~198 MiB, 1,315 files):
  - **Qualcomm `monaco` SoC & AIDL HAL base (from OnePlus Watch 4 `OPWWE261_11_A.115`, Android 16 / SDK 36 / `202504`):**
    - `lib/` — 32-bit `ELF32` Adreno EGL/GLES (`lib/egl/`), Vulkan (`lib/hw/vulkan.adreno.so`), `mapper.qti.so`, and QTI display/audio/BT/Wi-Fi/NFC/KeyMint/sensor/power HAL libraries.
    - `bin/hw/` & `bin/` — 37 Android 16 `monaco` AIDL HAL services and vendor daemons.
    - `etc/vintf/` — `manifest_monaco.xml` (`version="9.0"`, `target-level="202504"`) and HAL fragment manifests (registered via `DEVICE_MANIFEST_FILE` in `device/oneplus/OPWE242/BoardConfig.mk`).
    - `etc/init/` & `etc/seccomp_policy/` — QTI HAL service definitions and seccomp policies.
  - **Board-specific overrides (from OnePlus Watch 3 43 mm `OPWE242_11_A.165`):**
    - `etc/fstab.qcom` — OPWE242 non-A/B partition layout.
    - `etc/sensors/`, `etc/acdbdata/`, `etc/mixer_paths*`, `etc/audio_policy*` — OPWE242 sensor and audio configs.
    - `etc/init/hw/init.qcom.rc`, `init.target.rc`, `init.oplus.hal.rc`, `init.mcuupdater.rc`.
- **`docs/hybrid-vendor-layout.md`** — detailed breakdown of the hybrid layout and exclusions.
- **`requirements.json` & `tools/inspect_vendor_tree.py`** — public inventory descriptor and offline ELF/hash inspection tool.

## Excluded from this repository

- Raw partition images (`*.img`), Watch 4 RTOS `vendor/firmware/` blobs (~726 MiB), precompiled SELinux policies, `build.prop`, and device-unique data/serials.

## Notes

- All observed `monaco` userspace graphics/HAL binaries on both Watch 3 (`A.165`, Android 14) and Watch 4 (`A.115`, Android 16) are **32-bit `ELF32` ARM** (`armeabi-v7a`, `zygote32`).
- This is an experimental bringup vendor tree validated against the AOSP 17 Soong/Kati build graph (`opwatch_OPWE242-aosp_current-userdebug`); hardware boot and kernel 6.6 / 5.15 KGSL compatibility are not yet verified.
