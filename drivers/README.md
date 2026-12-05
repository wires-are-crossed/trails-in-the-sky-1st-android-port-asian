# Vulkan driver

Put the **latest Mesa Turnip driver** (`libvulkan_freedreno.so` or the Turnip `.zip` archive) built for your Adreno GPU
family in this folder. `porter_gui.py` accepts either `.so` or `.zip` directly and packs the driver into your APK (the
legacy `./setup.sh` script expects an extracted `libvulkan_freedreno.so`). The app loads this driver through adrenotools
instead of the device's system driver and falls back to the system driver if loading fails.

As a reference example, this port was tested on Galaxy S25 (`SM-S931N`) — and reported on AYN Odin 3 in the original
repository — with **Mesa Turnip v27.0.0-20261114-r4 (A8xx)** for Snapdragon 8 Elite (Adreno 830) from
[The412Banner/Banners-Turnip](https://github.com/The412Banner/Banners-Turnip/releases/tag/v27.0.0-20261114-r4).
For best compatibility, use the latest Turnip release targeting your GPU family.

With no driver file here, the app uses the device's stock Vulkan driver. That is largely untested with this game, and
one of the shader fixes (discards kept as helper pixels) relies on a driver feature the stock driver may not expose.

Everything in this folder except this README (`.so`, `.zip`, `meta.json`) is ignored by Git: drivers are never
redistributed here.
