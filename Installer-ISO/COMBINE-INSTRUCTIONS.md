# Combine Installer ISO parts

Developed by ::Balram.Com.Np:: | An OS for all Nepali

Download all 3 parts (.part00 .part01 .part02) into this folder, then join:

## Mac / Linux
```
cd ~/Desktop/Claude/2026-12-29/NovaOS/Installer-ISO
cat NovaOS-2027-Installer-amd64.iso.part* > NovaOS-2027-Installer-amd64.iso
shasum -a 256 NovaOS-2027-Installer-amd64.iso
```
Expected SHA256: `d26ad9925825dbd7cdb735f6cf560d257e32e1d1e1848cbd3edd1d7b8e83c64d`

## Windows (PowerShell)
```
copy /b NovaOS-2027-Installer-amd64.iso.part00+NovaOS-2027-Installer-amd64.iso.part01+NovaOS-2027-Installer-amd64.iso.part02 NovaOS-2027-Installer-amd64.iso
certutil -hashfile NovaOS-2027-Installer-amd64.iso SHA256
```

## Use
- VM: Debian 64-bit, 2+ CPU, 4 GB RAM, 25 GB disk, EFI on.
- USB: 8 GB+ USB, writing ERASES the USB. Backup first.
- Live user: nova / live. Backup before install.
