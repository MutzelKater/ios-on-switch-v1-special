# 64 GB microSD card profile (Switch V1 / Icosa)

This guide targets a nominal 64 GB microSD card in an unpatched HAC-001 Switch V1.
It does not make a card image or format a physical card. The SD package is a set of
files for the card's existing FAT32/exFAT partition; Hekate's partition layout is a
separate operation.

## Capacity is not the package size

A card sold as 64 GB has about 59.6 GiB of raw capacity before partition and filesystem
overhead. The encrypted Actions artifact and the unencrypted copy-ready ZIP contain
boot files and the generated SII image parts. They are not a whole-card image and
must not be written with a raw disk imaging tool.

The installer validates the actual `userdata` partition against the minimum size
recorded in the generated image manifest. The repository's installer test fixture
uses a 32 GiB `userdata` partition and includes a negative test that makes it one
sector too small. This is a test target, not proof that every iPadOS build fits in
32 GiB: the generated image manifest is authoritative.

## 64 GB readiness checks

Before using a 64 GB card, confirm all of the following:

1. The card is a genuine 64 GB card and has no data you need to keep. Back up the
   entire card before changing its partition table.
2. Hekate creates the GPT layout expected by this project, including the FAT
   `hos_data` partition and an Android layout whose `userdata` partition is
   available for iPadOS. The installer refuses layouts that do not match.
3. The `userdata` partition is at least the image manifest's minimum byte count.
   Do not assume that selecting "32 GB Android" yields a 32 GiB `userdata`
   partition; inspect the actual partition sizes.
4. The FAT partition has enough free space for the package contents and any other
   Switch files you intend to keep.
5. The selected target in the installer is the iPadOS `userdata` partition only.
   Never select the FAT, Nintendo, or another operating-system partition.

If the image's minimum partition size plus the required Hekate/FAT partitions does
not fit, stop. Do not shrink the image, force the installer, or delete unrelated
partitions to make it fit.

## Build a copy-ready package

Use the repository's **Build encrypted Switch V1 SD package** Actions workflow and
select iPadOS 27.2. After a successful run, download both artifact files and verify
the encrypted ZIP against its SHA-256 file before decrypting it. Then extract the
decrypted ZIP contents to the root of the FAT32/exFAT partition. The ZIP itself is
not copied as a file.

The workflow artifact is encrypted and short-lived. Keep the password in the
repository Actions secret `SD_PACKAGE_PASSWORD`; never put it in a commit, issue,
workflow log, or chat.

## Current limitations

The project is still experimental. A successful package build does not establish
that Wi-Fi, sleep, shutdown, USB host mode, or every app works on the console.
Follow the current README boot arguments and status table. Do not enable optional
clock or voltage settings to try to make a 64 GB card fit: those settings concern
the SoC/DRAM and are unrelated to storage capacity.
