# Vulkan driver

Put a Mesa Turnip driver (`libvulkan_freedreno.so` or the Turnip `.zip` archive) in this folder. `porter_gui.py`
accepts either `.so` or `.zip` directly and packs the driver into your APK (the legacy `./setup.sh` script expects an
extracted `libvulkan_freedreno.so`). The app loads this driver through adrenotools instead of the device's system driver
and falls back to the system driver if loading fails.

Tested on Galaxy S25 (`SM-S931N`) — and reported on AYN Odin 3 in the original repository — with **Mesa Turnip
v27.0.0-20261114-r4, the A8xx build**, from [The412Banner/Banners-Turnip](https://github.com/The412Banner/Banners-Turnip/releases/tag/v27.0.0-20261114-r4).
That build is for Snapdragon 8 Elite GPUs (Adreno 830 and its family). For another Adreno GPU, use the Turnip build made
for your GPU family (untested).

With no driver file here, the app uses the device's stock Vulkan driver. That is largely untested with this game, and
one of the shader fixes (discards kept as helper pixels) relies on a driver feature the stock driver may not expose.

Everything in this folder except this README (`.so`, `.zip`, `meta.json`) is ignored by Git: drivers are never
redistributed here.
