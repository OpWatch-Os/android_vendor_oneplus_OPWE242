# OPWE242 Hybrid Vendor Layout (Watch 4 SoC + Watch 3 Board)

This vendor tree combines:

1. **Qualcomm `monaco` (SW5100) SoC userspace & HAL base from OnePlus Watch 4 (`OPWWE261_11_A.115`, Android 16 / SDK 36 / `202504` AIDL):**
   - `proprietary/vendor/lib/` — 32-bit `ELF32` Adreno EGL/GLES, Vulkan, QTI display/audio/BT/Wi-Fi/NFC/KeyMint/sensor/power libraries
   - `proprietary/vendor/bin/hw/` & `bin/` — Android 16 `monaco` AIDL HAL service binaries
   - `proprietary/vendor/etc/vintf/` — `manifest_monaco.xml` (`version="9.0"`, `target-level="202504"`) and HAL fragment manifests
   - `proprietary/vendor/etc/init/` & `seccomp_policy/` — QTI HAL service definitions

2. **Board-specific overrides from OnePlus Watch 3 43 mm (`OPWE242_11_A.165`):**
   - `proprietary/vendor/etc/fstab.qcom` — OPWE242 non-A/B partition layout
   - `proprietary/vendor/etc/sensors/` — OPWE242 sensor configurations
   - `proprietary/vendor/etc/acdbdata/`, `mixer_paths*`, `audio_policy*` — OPWE242 audio tuning
   - `proprietary/vendor/etc/init/hw/init.qcom.rc`, `init.target.rc`, `init.oplus.hal.rc`, `init.mcuupdater.rc`
   - `proprietary/vendor/gpu/`, `oplus/`, `dcp_firmware/`, `soccp_firmware/`

3. **Explicitly excluded from Git:**
   - Watch 4 726 MiB RTOS firmware blobs (`vendor/firmware`), raw partition images (`*.img`), precompiled SELinux policies, `build.prop`, and all device-unique metadata/serials.
