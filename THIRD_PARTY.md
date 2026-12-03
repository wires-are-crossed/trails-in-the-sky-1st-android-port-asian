# Third-party work

Except for the small text-only optional visual `.pchtxt` patch files under `mods/pchtxt/`, nothing below is stored in this repository. `setup.sh` / `porter_gui.py` fetches or uses it on your computer.

| What | Where from | License | How it is used |
|---|---|---|---|
| nx2android (with nxnative, its engine) | [shirai91/nx2android](https://github.com/shirai91/nx2android), based on `G0zsilva/nx2android@41cef539` (PRs `#403`, `#415`, `#411`, `#423`) with `patches/nx2android.patch` (also backporting PR `#568`, PR `#255`, and Commit `#674`) | MIT; the third-party code inside it keeps its own licenses | Does the whole port: extraction, rewriting, shader translation, the Android host, the APK |
| Mesa Turnip driver build | [The412Banner/Banners-Turnip](https://github.com/The412Banner/Banners-Turnip) | Mesa: MIT; the packaging repository: GPL-3.0 | You download it and put it in `drivers/`; it is packed into your APK |
| Android NDK, platform-tools | Google, downloaded by nx2android after you agree | Their own licenses | Building the host, installing over adb |
| .NET SDK | Microsoft, downloaded by nx2android after you agree | Its own license | Running the shader translator |
| bcdec | Inside nx2android (`nxnative/dm/third_party/bcdec`) | MIT / Unlicense | `tools/alpha_restore.c` decodes BC7 texture blocks with it |
| AMD FidelityFX Super Resolution 1 (FSR 1) | [GPUOpen-Effects/FidelityFX-FSR](https://github.com/GPUOpen-Effects/FidelityFX-FSR) (`ffx_a.h`, `ffx_fsr1.h`) | MIT (`Copyright (c) 2021 Advanced Micro Devices, Inc.`) | Applied via `patches/nx2android.patch` (`nxnative/dm/android/shaders/fsr/`) for optional live `RCAS` / `FSR 1` spatial upscaling in the pause menu |
| Built-in visual `.pchtxt` patches (`mods/pchtxt/`) | [@KeatonTheBot](https://linktr.ee/keatonthebot) via [Kenji-NX/switch-pchtxt-mods](https://github.com/Kenji-NX/switch-pchtxt-mods/tree/main/Trails%20in%20the%20Sky%201st%20Chapter/01002C9022770000) (USA `1.0.4–1.0.8`; Asia `1.0.6.1` offsets ported for this fork; Aspect Ratio camera offset also referenced from `@KeatonTheBot`'s Aspect Ratio mod) | Community IPS/pchtxt patch files (no game code) | Packaged automatically into `runtime_mods.tsv` for in-game toggling on the **Mods** tab (all OFF by default) |
| The game | Your own dump | © Nihon Falcom | Read from `put-game-files-here/`; never stored or shared |
| A fan translation (optional) | Yours to obtain | Its authors' | Read from `translation/`; never stored or shared |

The cause of the scenery flicker (a compute shader's shared memory above what an Adreno GPU has) was first named for
this game by the Eden emulator project, in its pull request 4587.

---

### AMD FidelityFX Super Resolution 1 (MIT License)

```text
Copyright (c) 2021 Advanced Micro Devices, Inc. All rights reserved.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.  IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```
