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

iPadOS 17 running directly on a first-generation Switch: HAC-001, unpatched, a Tegra X1 (T210) on the Icosa board. The
kernel is Apple's XNU built from Apple's published source, with drivers for the Switch's hardware. Everything else
comes from the iPadOS IPSW, which the build downloads from Apple. You boot it from hekate, the same way people boot
Android or Linux.

It's a port of Bruno St John's [ios-on-switch-lmao](https://github.com/brunostjohn/ios-on-switch-lmao), which runs on
the Switch OLED (T210B01). The two consoles share the CPU cores, the GPU and the RAM size, but not the power parts,
the clock tables or the screen, so the v1 build is picked at build time with `--config=icosa`.
[ERISTA.md](ERISTA.md) has what differs, the test console's hardware and the plan.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Status

It boots to the Home Screen. The first boot was on 30 November 2026, iPadOS 17.7.11.

| Works | Not yet |
|---|---|
| Home Screen and apps | Sleep |
| Touch, power and volume buttons | Memory clock: stays at hekate's 800 MHz (1600 MHz is in progress) |
| Brightness | Shut Down hangs on a black screen: hold POWER |
| Charging and battery level | USB devices plugged into the Switch (drives, keyboards): untested |
| GPU (Metal), at 614.4 MHz | Video decode: untested |
| CPU up to 1785 MHz | |
| Wi-Fi and Bluetooth | |
| Audio (the speaker sounds treble-heavy) | |
| Rotation | |
| USB to a Mac | |

The CPU boost sometimes freezes a boot. If it does, add `switch-no-dfll` to the boot arguments to stay at hekate's
CPU clock. [ERISTA.md](ERISTA.md) has the details of each part.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Installing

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
   -v switch-no-sleep switch-no-nvdec
   ```

4. In hekate, run `install-ios.bin` from Payloads, pick the image and the `userdata` partition, and press VOL+. It ends
   in RCM, so inject hekate again.
5. Boot the **iOS** entry from Launch. The first boot spends a few extra minutes under the Apple logo.

The build fetches only the parts of the IPSW it needs, so there's nothing to download by hand.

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
