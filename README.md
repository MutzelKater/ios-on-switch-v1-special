<!-- rumdl-disable MD033 MD041 -->
<a id="readme-top"></a>

<div align="center">
  <a href="https://github.com/justinthebergejr/ios-on-switch-v1">
    <img src=".github/logov1.svg" alt="ios-on-switch-v1 logo" width="96" height="96">
  </a>

  <h3 align="center">ios-on-switch-v1</h3>

  <p align="center">
    iPadOS natively on the original Nintendo Switch (V1).
    <br />
    <br />
    <a href="#status">Status</a>
    &middot;
    <a href="#installing">Installing</a>
    &middot;
    <a href="ERISTA.md">Port notes</a>
  </p>
</div>

<details>
  <summary>Table of Contents</summary>
  <ol>
    <li><a href="#about-the-project">About the project</a></li>
    <li><a href="#status">Status</a></li>
    <li><a href="#installing">Installing</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#credits">Credits</a></li>
  </ol>
</details>

## About the project

> [!CAUTION]
>
> - There is no warranty. If you break your console, that's on you.
> - This is a work in progress. The next phases change CPU, GPU and memory voltages, and a wrong value can damage the
>   SoC or the RAM.
> - There is no support for running or installing it.

<img src="assets/switch-v1.jpg" alt="A Switch v1 showing the iPadOS 17 Home Screen" width="480">

iPadOS 26.2 running directly on a first-generation Switch: HAC-001, unpatched, a Tegra X1 (T210) on the Icosa board. The
kernel is Apple's XNU built from Apple's published source, with drivers for the Switch's hardware. Everything else
comes from the iPadOS IPSW, which the build downloads from Apple. You boot it from hekate, the same way people boot
Android or Linux.

It's a port of Bruno St John's [ios-on-switch-lmao](https://github.com/brunostjohn/ios-on-switch-lmao), which runs on
the Switch OLED (T210B01). The two consoles share the CPU cores, the GPU and the RAM size, but not the power parts,
the clock tables or the screen, so the v1 build is picked at build time with `--config=icosa`.
[ERISTA.md](ERISTA.md) has what differs, the test console's hardware and the plan.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Status

It boots to the Home Screen and is usable, with gaps. The first boot was on 30 November 2026 with iPadOS 17.7.11; the
current test builds are iPadOS 27.2 (`--config=ios27`). This section is the state as of 3 December 2026, on one test
console.

### The console

| | |
|---|---|
| Model | HAC-001, first-generation Switch, unpatched (RCM through hekate) |
| SoC | NVIDIA Tegra X1, T210 ("Erista"), Icosa board |
| CPU | 4× Cortex-A57 (the A53 cluster is unused) |
| GPU | Maxwell GM20B (B1), 256 cores |
| RAM | 4 GB LPDDR4 (Samsung on the test console) |
| Screen | 6.2" 1280×720 LCD |
| Wi-Fi and Bluetooth | Broadcom BCM4356 combo module (Wi-Fi on PCIe, Bluetooth on UART) |
| Power | MAX77620 PMIC, MAX77621 CPU and GPU regulators, BQ24193 charger, BM92T36 USB-PD |
| Storage | the microSD card. The eMMC (Horizon) isn't touched |

### Software

- **Kernel:** Apple's XNU, built from Apple's published source, with drivers for the Switch's hardware.
- **Userland:** iPadOS itself, from Apple's IPSW, which the build downloads.
- **Jailbreak:** a rootless Sileo bootstrap with ElleKit is built in. Development builds add OpenSSH.
- **Boot:** hekate (L4T launch) → U-Boot → XNU. A cold boot takes about 3 minutes to reach the Home Screen; the first
  boot after an install takes a few minutes longer.

### Features

| Part | State | Notes |
|---|---|---|
| Home Screen, apps, Settings |  Works | Slow in places (see memory and GPU) |
| Touch |  Works | |
| Power and volume buttons |  Works | |
| Brightness |  Works | PWM0 backlight |
| Battery and charging |  Works | Level and charging state are reported |
| Rotation | ✅ Works | LSM6DS3H motion sensor, the v1's mount matrix |
| Bluetooth | ✅ Works | Pairs with AirPods and the like |
| Audio | ✅ Works | Speaker output. It sounds treble-heavy: the v1 has no EQ tuned for it yet |
| USB to a Mac | ✅ Works | Device mode. SuperSpeed needs the PCIe bring-up to have run, since the two share a PLL |
| GPU (Metal) | ✅ Works | 768 MHz at 968.75 mV, the rate L4T's table gives this chip at that voltage |
| CPU clock | ⚠️ Mostly | 1785 MHz on the DFLL. About one boot in several freezes when the DFLL drops out of closed loop. `switch-no-dfll` avoids it and leaves the CPU at hekate's 998 MHz |
| Wi-Fi | ⚠️ Unreliable | The PCIe controller now matches switchroot Linux register for register, and Wi-Fi has come up and connected. But on most cold boots the chip never answers its first configuration request: the boot stalls about 40 s, then panics. Boot with `switch-no-wlan` until this is fixed |
| Memory clock | ⚠️ 800 MHz | hekate leaves it at 800 MHz. Switching to 1600 MHz from the kernel corrupted memory, so it's off (opt-in `switch-emc-khz`). Linux runs this RAM at 1600 MHz, so it's a driver problem, not the hardware. This is the main cause of the lag on the lock screen and widgets |
| Shut Down | ❌ Hangs | The screen goes black and the console stays on. Hold POWER |
| Sleep | ❌ Off | Needs the panel's cold init and T210 warmboot. `switch-no-sleep` keeps the system awake |
| USB devices plugged into the Switch | ❌ Not working | Drives and keyboards (host mode) |
| Video decode | ❓ Untested | Off with `switch-no-nvdec` |
| Joy-Con, dock and TV out | ❓ Untested on the v1 | |

### Booting it

Recommended boot arguments for now (`switchroot/ios/bootargs.txt`):

```text
-v switch-no-sleep switch-no-nvdec switch-no-wlan
```

Add `switch-no-dfll` if a boot freezes with the CPU boost. If a boot panics, let it reset on its own: the next boot
saves the panic log to the Data volume. Holding POWER loses it.

### What's next

1. **Wi-Fi on a cold boot.** The controller side is settled; what's left is why the BCM4356 doesn't finish starting
   on our boots.
2. **Memory at 1600 MHz,** by porting L4T's T210 EMC driver. A register snapshot of Linux running at 1600 MHz on this
   console is the reference.
3. **The DFLL freeze,** so the CPU boost can stay on.
4. **Shut Down, then sleep.**
5. **USB host mode, the speaker EQ and video decode.**

[ERISTA.md](ERISTA.md) has the details of each part.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Installing

For a nominal 64 GB microSD card, see [the 64 GB card guide](docs/SD_CARD_64GB.md). The generated ZIP is capacity-agnostic; the installer checks the actual `userdata` partition against the image manifest.

You need an unpatched Switch v1 that boots hekate through RCM, a microSD card, and a Mac with Xcode 27.2, its Metal
Toolchain (`xcodebuild -downloadComponent MetalToolchain`) and [Bazelisk](https://github.com/bazelbuild/bazelisk).

1. In hekate, open Tools → Partition SD Card and give **Android** the space you want for iOS. The installer needs the
   GPT that hekate only writes when there's an Android partition. This wipes the card.
2. Build the image and copy it to the card (`diskutil list` shows its `diskN`):

   ```sh
   bazel run //:image --config=icosa
   bazel run //:image_to_card --config=icosa -- diskN --yes
   ```

3. Create `switchroot/ios/bootargs.txt` on the card's FAT partition with the first-boot arguments:

   ```text
   -v switch-no-sleep switch-no-nvdec switch-no-wlan
   ```

4. In hekate, run `install-ios.bin` from Payloads, pick the image and the `userdata` partition, and press VOL+. It ends
   in RCM, so inject hekate again.
5. Boot the **iOS** entry from Launch. The first boot spends a few extra minutes under the Apple logo.

The build fetches only the parts of the IPSW it needs, so there's nothing to download by hand.

### Make a copy-ready ZIP

After `//:image` succeeds, the generated folder can be packaged without writing to a physical disk:

```sh
bazel run //tools/install:package_sd -- --image IOS17 --ios-label "iPadOS 17.7.11"
```

For an iPadOS 27.2 image, use `--config=ios27` when building and pass `--image IOS27 --ios-label "iPadOS 27.2"`
when packaging. The ZIP contains the image parts, Hekate payload/menu files, first-boot arguments and a Japanese install
note. Extract its contents directly to the SD card's FAT32/exFAT partition; do not copy the ZIP itself. This packaging
step does not format or write to a disk.

The image itself contains files obtained from Apple's IPSW. Do not publish or redistribute the generated ZIP; keep it
for your own installation. The build still requires the pinned macOS/Xcode environment described above.

### Windows users: build the package in GitHub Actions

The repository includes a manual cloud-build workflow, so the local PC does not need Xcode. Before running it:

1. In **Settings → Secrets and variables → Actions**, add a repository secret named `SD_PACKAGE_PASSWORD`.
   Use a password of at least 20 characters. Do not post it in an issue or send it to anyone.
2. Open **Actions → Build encrypted Switch V1 SD package → Run workflow**.
3. Choose iPadOS 27.2 (the current test build) or iPadOS 17.7.11 (the version with the documented first Home Screen boot).
4. When the run succeeds, download both files from its encrypted artifact (retained for 3 days).
5. Verify the encrypted file against its SHA-256 file before decrypting. In PowerShell, use the actual downloaded
   filenames:
   ```powershell
   $enc = Get-ChildItem *.zip.enc | Select-Object -First 1
   $expected = (Get-Content "$($enc.Name).sha256" -Raw).Split()[0].ToLower()
   $actual = (Get-FileHash $enc.FullName -Algorithm SHA256).Hash.ToLower()
   if ($actual -ne $expected) { throw "SHA-256 mismatch" }
   ```
6. Decrypt the `.zip.enc` file on Windows with OpenSSL, using the same password:
   ```powershell
   $env:SD_PACKAGE_PASSWORD = "your-password"
   openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -in $enc.FullName -out .\\package.zip -pass env:SD_PACKAGE_PASSWORD
   Remove-Item Env:SD_PACKAGE_PASSWORD
   ```
7. Extract the ZIP contents to the SD card's FAT32/exFAT partition root.

Only the encrypted ZIP is uploaded as a GitHub Actions artifact; the unencrypted package is not published as a Release.
The workflow runs on the project's pinned macOS/Xcode runner and can take several hours. The first build may fail if
the runner image, cache or upstream IPSW fetch is unavailable.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Contributing

Pull requests are welcome. Anything that changes voltages or clock tables needs every value checked against its L4T
source, as [ERISTA.md](ERISTA.md) describes.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## License

The project's own code is licensed under GPL-2.0-only (see [LICENSE](LICENSE)). Upstream code keeps its own licence, as
[NOTICE](NOTICE) explains.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Credits

Built on [ios-on-switch-lmao](https://github.com/brunostjohn/ios-on-switch-lmao) by
[Bruno St John](https://github.com/brunostjohn), which did the hard part: XNU, the drivers and the install pipeline for
the Switch OLED.

Thanks also to these projects and the people behind them:

- [UniXNU](https://github.com/UniXNU/UniXNU) and [UniXNU-qemu](https://github.com/xVanTuring/UniXNU-qemu)
- [hekate](https://github.com/CTCaer/hekate) by CTCaer
- [switchroot](https://gitlab.com/switchroot), including
  [nx-firmware](https://gitlab.com/switchroot/android/nx-firmware) and the
  [L4T kernel](https://github.com/CTCaer/switch-l4t-kernel-4.9)
- [HakiOS](https://github.com/oosexgang/hakios-xnu-kernel)
- [IOS-26-Hot](https://github.com/nithinyadavamaraboina-online/IOS-26-Hot)
- [nullmoth](https://github.com/nullmoth/nvidia-macos-driver)
- [metal2vulkan](https://github.com/steelbrain/metal2vulkan) by steelbrain
- [Mesa](https://mesa3d.org) and its [NVK](https://docs.mesa3d.org/drivers/nvk.html) driver, and
  [nouveau](https://nouveau.freedesktop.org)
- [Linux](https://www.kernel.org) and NVIDIA's [L4T](https://developer.nvidia.com/embedded/jetson-linux)
- [libvpx](https://chromium.googlesource.com/webm/libvpx)
- [Berkeley SoftFloat](https://github.com/ucb-bar/berkeley-softfloat-3)
- André Eikmeyer's
  [brcmfmac AWDL series](https://lore.kernel.org/linux-wireless/?q=brcmfmac+AWDL)<!-- TODO(url): the series' cover letter on lore.kernel.org -->
  (LKML, 2026-11-04) and [KaiT2en](https://github.com/kaiT2en)'s t2-drop<!-- TODO(url): t2-drop's repository -->
- [Atmosphère](https://github.com/Atmosphere-NX/Atmosphere)
- [Bergamota](https://github.com/ry-diffusion/Bergamota)
- [ios-sweet](https://github.com/dipa-studio/ios-sweet)
- [switch-frame-tap](https://github.com/TomasUribe/switch-frame-tap) by TomasUribe
- [libdrm](https://gitlab.freedesktop.org/mesa/libdrm), [libjpeg-turbo](https://github.com/libjpeg-turbo/libjpeg-turbo),
  [FFmpeg](https://ffmpeg.org) and [LZ4](https://github.com/lz4/lz4)
- Infineon's [Wi-Fi Host Driver](https://github.com/Infineon/wifi-host-driver)
- Apple, for publishing [XNU's source](https://github.com/apple-oss-distributions/xnu)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

Apple, iOS, iPadOS and the Apple logo are trademarks of Apple Inc. Nintendo Switch is a trademark of Nintendo. This
project claims no ownership of them and intends no infringement.
