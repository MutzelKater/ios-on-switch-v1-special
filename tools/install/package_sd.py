#!/usr/bin/env python3
"""Make a copy-ready ZIP from //:image's out/sd folder.

    bazel run //tools/install:package_sd -- --image IOS17 --ios-label "iPadOS 17.7.11"

The ZIP contains only the files //:image_to_card would put on the FAT partition, plus
first-boot arguments and a Japanese install note. It does not write to a disk.
"""

from __future__ import annotations

import argparse
import os
import sys
import zipfile
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(os.path.abspath(__file__)).parents[2]))

from tools.install import folder


INSTALL_NOTE = """ios-on-switch-v1-special / Switch V1 (Icosa)
===============================================

このZIPは、Switch V1 (HAC-001 / Erista / Icosa) 用のSDカードコピー用ファイルです。
ZIPそのものではなく、ZIPの中身をSDカードのFAT32/exFATパーティション直下へ展開してください。

導入前の確認
------------
- 対象は未対策Switch V1 (HAC-001) です。OLEDや対策済みV1には使わないでください。
- hekateからRCM起動できることを確認してください。
- SDカードの全データをPCなどへバックアップしてください。
- hekateのパーティション変更はカード全体を消去します。バックアップなしで実行しないでください。
- インストーラーで選択した userdata パーティションはiPadOS用に書き換えられます。
  既存Androidなどのデータがある場合は消えます。対象を間違えないでください。
- 必要なiOSパーティションの最小容量は、同梱イメージのmanifestに記録されています。
  容量不足のカードには導入できません。

コピーとインストール
--------------------
1. hekateのパーティション構成が、プロジェクトのREADMEにある条件を満たしていることを確認します。
   GPTの作成条件としてAndroid領域が必要です。パーティション変更前に必ずバックアップしてください。
2. ZIPの中身をSDカードのFAT32/exFATパーティション直下へ展開します。
   switchroot/ と bootloader/ がSDカード直下に来るようにしてください。
3. Switchをhekateで起動し、Payloadsから bootloader/payloads/install-ios.bin を実行します。
4. 画面に表示された対象イメージを選び、iPadOS用として確保した userdata パーティションだけを選択します。
   選択内容をよく確認してから、hekateインストーラーの確認操作を行ってください。
5. インストーラー終了後はRCM状態になります。hekateを再注入し、Launchから iOS エントリーを選びます。

初回起動の注意
--------------
- 初回起動には数分かかることがあります。
- 初期bootargsは保守的な設定です。Wi-Fi、スリープ、動画デコードなど未完成の機能は無効化しています。
- 起動しない場合は、電源長押しで何度も強制終了せず、ログの取得方法をREADMEで確認してください。
- このポートは開発中で、すべての機能や全個体での動作が保証されているわけではありません。

詳細: https://github.com/yanyantukebo1224/ios-on-switch-v1-special
"""

DEFAULT_BOOTARGS = "-v switch-no-sleep switch-no-nvdec switch-no-wlan\n"


def package(source: Path, output: Path, image_name: str, ios_label: str) -> int:
    source = source.resolve()
    output = output.resolve()
    images = folder.images(source)
    image = images.get(image_name)
    if image is None:
        available = ", ".join(sorted(name for name, value in images.items() if value is not None)) or "(none)"
        raise ValueError(f"{source} has no readable {image_name} image; available: {available}")

    files = folder.files(source)
    required = {
        folder.PAYLOAD,
        "bootloader/ini/ios.ini",
        "bootloader/res/icon_ios_hue.bmp",
    }
    missing = sorted(path for path in required if path not in files)
    if missing:
        raise ValueError("image folder is incomplete; missing: " + ", ".join(missing))

    image_parts = [path for path in files if path.startswith(folder.SII_DIR + "/" + image_name + ".SII.")]
    if not image_parts or folder.SII_DIR + "/" + image_name + ".SII.001" not in image_parts:
        raise ValueError(f"{image_name} has no complete .SII part set")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.unlink(missing_ok=True)
    bootargs_path = "switchroot/ios/bootargs.txt"
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as archive:
        for relative in files:
            archive.write(source / relative, arcname=relative)
        archive.writestr(bootargs_path, DEFAULT_BOOTARGS)
        archive.writestr("INSTALL_日本語.txt", INSTALL_NOTE)
    minimum_gib = image.minimum_bytes / (1 << 30)
    print(f"Created: {output}")
    print(f"Image: {image_name} ({ios_label})")
    print(f"Minimum iOS partition: {minimum_gib:.2f} GiB")
    print(f"Files: {len(files) + 2}")
    print("No disk was modified.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("out/sd"), help="the folder made by //:image")
    parser.add_argument("--output", type=Path, default=Path("out/switch-ios-v1-sd.zip"))
    parser.add_argument("--image", required=True, help="image name from the folder, e.g. IOS17 or IOS27")
    parser.add_argument("--ios-label", required=True, help='display label, e.g. "iPadOS 17.7.11"')
    args = parser.parse_args(argv)
    try:
        return package(args.source, args.output, args.image, args.ios_label)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"FAILED: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
