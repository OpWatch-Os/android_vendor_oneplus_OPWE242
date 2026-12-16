# OPWE242 Hybrid Vendor Layout (Watch 4 AIDL HALs + Watch 3 5.15 GPU & Board)

This vendor tree combines:

1. **Qualcomm `monaco` (SW5100) Android 16 (`202504` AIDL) HAL services from OnePlus Watch 4 (`OPWWE261_11_A.115`):**
   - `proprietary/vendor/bin/hw/` & `bin/` — 37 Android 16 `monaco` AIDL HAL services and vendor daemons
   - `proprietary/vendor/lib/` — QTI display composer/allocator, audio, BT, Wi-Fi, NFC, KeyMint, sensor and power libraries
   - `proprietary/vendor/etc/vintf/` — `manifest_monaco.xml` (`version="9.0"`, `target-level="202504"`) and HAL fragment manifests
   - `proprietary/vendor/etc/init/` & `seccomp_policy/` — QTI HAL service definitions

2. **Watch 3 43 mm (`OPWE242_11_A.165`, kernel `5.15.185`) GPU & board-specific overrides:**
   - **Adreno / KGSL 5.15 user-mode GPU stack (20 ELF32 libraries):** `libgsl.so`, `egl/libEGL_adreno.so`, `egl/libGLESv1_CM_adreno.so`, `egl/libGLESv2_adreno.so`, `egl/eglSubDriverAndroid.so`, `hw/vulkan.adreno.so`, `libadreno_utils.so`, `libllvm-glnext.so`, `libllvm-qcom.so`, `libllvm-qgl.so`, `libCB.so`, `libkcl.so`, `libOpenCL.so`, `libgpudataproducer.so`, `libq3dtools_*` — aligned to OPWE242's `5.15.185` `/dev/kgsl-3d0` kernel ABI to avoid 6.6 KGSL ioctl mismatches.
   - `proprietary/vendor/etc/fstab.qcom` — OPWE242 non-A/B partition layout
   - `proprietary/vendor/etc/sensors/` — OPWE242 sensor configurations
   - `proprietary/vendor/etc/acdbdata/`, `mixer_paths*`, `audio_policy*` — OPWE242 audio tuning
   - `proprietary/vendor/etc/init/hw/init.qcom.rc`, `init.target.rc`, `init.oplus.hal.rc`, `init.mcuupdater.rc`
