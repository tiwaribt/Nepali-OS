# NovaOS 2027 Installation Manual

Developed by ::Balram.Com.Np::

An OS for all Nepali / सबै नेपालीका लागि OS

Theme #336699. No Google needed.

## Which ISO?
- NovaOS-2027-Installer-amd64.iso: bootable installer, Install first.
- NovaOS-2027-Live-amd64.iso: full-featured Live ISO for USB/DVD/VM (exceeds 700MB CD), Try Live first.
Both BIOS+UEFI hybrid, same features, developer name in boot menu/desktop/About/installer.

## Before install
1. Backup all data. 2. Verify SHA256. 3. Write USB with balenaEtcher/Rufus (DD mode) or Ventoy. 4. Disable Fast Startup in Windows if dual-boot. 5. Keep charger plugged.

## Try Live
Boot USB, choose Try NovaOS Live, live user nova / password live (prototype only). Test Wi-Fi, sound, display, touchpad, printer. Nothing is installed.

## Install step-by-step
1. Boot Installer ISO, choose Install NovaOS 2027. 2. Calamares: language English/Nepali, timezone Asia/Kathmandu, keyboard Nepali Unicode/Romanized/English. 3. Partition: Erase disk (simplest) OR manual/dual-boot (advanced, backup first). Optional LUKS encryption: strong passphrase, save recovery key offline. 4. Create user: strong password, optional PIN/2FA/fingerprint after install. 5. Confirm summary, Install, wait, restart, remove USB. 6. First boot: Welcome, update, Driver Center, Security Center, backup.

## VirtualBox / VMware / QEMU
Create VM: Linux/Debian 64-bit, 4GB+ RAM (8GB recommended), 2+ CPU, 40GB+ disk, EFI enabled, attach ISO, boot. Install guest tools from Driver Center. Secure Boot enforcement, VMware, VirtualBox and real hardware were not fully tested for this prototype; test in VM/USB live first.

## Troubleshooting
Black screen: safe-graphics boot entry. Wi-Fi missing: Driver Center + offline firmware pack. Boot order: BIOS/UEFI boot menu key. Checksum mismatch: re-download.

Full details: NovaOS-2027-Full-Manual.md
