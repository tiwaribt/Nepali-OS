#!/bin/bash
# Assemble hybrid BIOS+UEFI ISO using tools inside the Debian chroot.
set -eu
BASE="${NOVAOS_BASE:-$(cd "$(dirname "$0")" && pwd)}"
CHROOT="$BASE/chroot"
IMAGE="$BASE/image"
OUT="${NOVAOS_OUT:-$BASE/out}"
VARIANT="${1:-${NOVAOS_VARIANT:-live}}"
case "$VARIANT" in
  installer) ISO_NAME="NovaOS-2027-Installer-amd64.iso" ;;
  live) ISO_NAME="NovaOS-2027-Live-amd64.iso" ;;
  *) ISO_NAME="NovaOS-2027-Prototype-amd64.iso" ;;
esac
ISO="$OUT/$ISO_NAME"
mkdir -p "$IMAGE/boot/grub" "$IMAGE/EFI/BOOT" "$IMAGE/EFI/debian" "$OUT"

# --- GRUB menu (both ISOs show: Developed by ::Balram.Com.Np::) ---
TRY_ENTRY='menuentry "Try NovaOS Live - An OS for all Nepali - Developed by ::Balram.Com.Np::" {
    linux /live/vmlinuz boot=live components username=nova hostname=novaos locales=en_US.UTF-8 keyboard-layouts=us apparmor=1 security=apparmor
    initrd /live/initrd.img
}'
INSTALL_ENTRY='menuentry "Install NovaOS 2027 - Developed by ::Balram.Com.Np::" {
    linux /live/vmlinuz boot=live components username=nova hostname=novaos locales=en_US.UTF-8 keyboard-layouts=us apparmor=1 security=apparmor nova-install=1
    initrd /live/initrd.img
}'
{
  echo 'set timeout=10'
  echo 'set default=0'
  echo 'insmod part_gpt'
  echo 'insmod part_msdos'
  echo 'insmod iso9660'
  echo 'search --label NOVAOS2027 --set=root'
  if [ "$VARIANT" = "installer" ]; then
    printf '%s\n%s\n' "$INSTALL_ENTRY" "$TRY_ENTRY"
  else
    printf '%s\n%s\n' "$TRY_ENTRY" "$INSTALL_ENTRY"
  fi
  cat <<'GRUBEOF'
menuentry "Try NovaOS (stable 6.12 kernel fallback)" {
    linux /live/vmlinuz-stable boot=live components username=nova hostname=novaos locales=en_US.UTF-8 keyboard-layouts=us apparmor=1 security=apparmor
    initrd /live/initrd-stable.img
}
menuentry "Try NovaOS (safe graphics)" {
    linux /live/vmlinuz boot=live components username=nova hostname=novaos locales=en_US.UTF-8 nomodeset apparmor=1 security=apparmor
    initrd /live/initrd.img
}
menuentry "About NovaOS - Developed by ::Balram.Com.Np::" {
    echo "NovaOS 2027 Prototype - An OS for all Nepali"
    echo "Developed by ::Balram.Com.Np::"
    echo "Nepal-first, AI-native, open-source (Debian 13 based)."
    echo "Returning to boot menu in 5 seconds..."
    sleep 5
}
menuentry "Boot from next volume / exit" {
    exit
}
GRUBEOF
} > "$IMAGE/boot/grub/grub.cfg"
# EFI stub config (signed GRUB looks in EFI/debian and EFI/BOOT)
cat > "$IMAGE/EFI/debian/grub.cfg" <<'EOF'
search --label NOVAOS2027 --set=root
set prefix=($root)/boot/grub
configfile $prefix/grub.cfg
EOF
cp "$IMAGE/EFI/debian/grub.cfg" "$IMAGE/EFI/BOOT/grub.cfg"

# Bind image into chroot for tool access
mkdir -p "$CHROOT/mnt/image"
mountpoint -q "$CHROOT/mnt/image" || mount --bind "$IMAGE" "$CHROOT/mnt/image"
mountpoint -q "$CHROOT/proc" || mount --bind /proc "$CHROOT/proc"
for d in null zero full random urandom tty; do touch "$CHROOT/dev/$d"; mountpoint -q "$CHROOT/dev/$d" || mount --bind "/dev/$d" "$CHROOT/dev/$d" || true; done

# --- BIOS GRUB core ---
cat > "$CHROOT/tmp/grub-embed.cfg" <<'EOF'
search --label NOVAOS2027 --set=root
set prefix=($root)/boot/grub
configfile $prefix/grub.cfg
EOF
chroot "$CHROOT" grub-mkimage -O i386-pc -o /tmp/bios-core.img -p /boot/grub \
  -c /tmp/grub-embed.cfg \
  biosdisk iso9660 part_gpt part_msdos search search_label configfile normal \
  linux echo ls cat test boot chain reboot halt font gfxterm all_video
chroot "$CHROOT" sh -c 'cat /usr/lib/grub/i386-pc/cdboot.img /tmp/bios-core.img > /mnt/image/boot/grub/bios.img'
cp "$CHROOT/usr/lib/grub/i386-pc/boot_hybrid.img" "$IMAGE/boot/grub/boot_hybrid.img" 2>/dev/null || \
  cp "$CHROOT/usr/lib/grub/i386-pc/boot.img" "$IMAGE/boot/grub/boot_hybrid.img"

# --- UEFI: signed shim + signed GRUB (Secure Boot) ---
SHIM=$(ls "$CHROOT"/usr/lib/shim/shimx64.efi.signed 2>/dev/null || ls "$CHROOT"/usr/lib/shim/shimx64.efi 2>/dev/null)
GRUBEFI=$(ls "$CHROOT"/usr/lib/grub/x86_64-efi-signed/grubx64.efi.signed 2>/dev/null || ls "$CHROOT"/usr/lib/grub/x86_64-efi/grubx64.efi 2>/dev/null)
MM=$(ls "$CHROOT"/usr/lib/shim/mmx64.efi.signed 2>/dev/null || ls "$CHROOT"/usr/lib/shim/mmx64.efi 2>/dev/null || true)
echo "shim=$SHIM grubefi=$GRUBEFI mm=$MM"
cp "$SHIM" "$IMAGE/EFI/BOOT/BOOTX64.EFI"
cp "$GRUBEFI" "$IMAGE/EFI/BOOT/grubx64.efi"
[ -n "$MM" ] && cp "$MM" "$IMAGE/EFI/BOOT/mmx64.efi" || true
cp "$IMAGE/EFI/BOOT/BOOTX64.EFI" "$IMAGE/EFI/debian/shimx64.efi" 2>/dev/null || true
cp "$IMAGE/EFI/BOOT/grubx64.efi" "$IMAGE/EFI/debian/grubx64.efi" 2>/dev/null || true

# ESP FAT image containing EFI/BOOT + EFI/debian
rm -f "$IMAGE/boot/grub/efi.img"
chroot "$CHROOT" sh -c '
  dd if=/dev/zero of=/mnt/image/boot/grub/efi.img bs=1M count=16 status=none
  mkfs.vfat /mnt/image/boot/grub/efi.img >/dev/null
  mmd -i /mnt/image/boot/grub/efi.img ::/EFI ::/EFI/BOOT ::/EFI/debian
  mcopy -i /mnt/image/boot/grub/efi.img /mnt/image/EFI/BOOT/BOOTX64.EFI ::/EFI/BOOT/
  mcopy -i /mnt/image/boot/grub/efi.img /mnt/image/EFI/BOOT/grubx64.efi ::/EFI/BOOT/
  mcopy -i /mnt/image/boot/grub/efi.img /mnt/image/EFI/BOOT/grub.cfg ::/EFI/BOOT/ || true
  mcopy -i /mnt/image/boot/grub/efi.img /mnt/image/EFI/debian/grub.cfg ::/EFI/debian/
  mcopy -i /mnt/image/boot/grub/efi.img /mnt/image/EFI/BOOT/mmx64.efi ::/EFI/BOOT/ || true
'

# --- xorriso hybrid ISO ---
mkdir -p "$CHROOT/mnt/out"
mountpoint -q "$CHROOT/mnt/out" || mount --bind "$OUT" "$CHROOT/mnt/out"
rm -f "$ISO"
chroot "$CHROOT" xorriso -as mkisofs \
  -iso-level 3 -full-iso9660-filenames -volid NOVAOS2027 \
  -eltorito-boot boot/grub/bios.img -no-emul-boot -boot-load-size 4 -boot-info-table \
  --eltorito-catalog boot/grub/boot.cat \
  --grub2-boot-info --grub2-mbr /mnt/image/boot/grub/boot_hybrid.img \
  -eltorito-alt-boot -e boot/grub/efi.img -no-emul-boot \
  -append_partition 2 0xef /mnt/image/boot/grub/efi.img \
  -appended_part_as_gpt \
  -o /mnt/out/$ISO_NAME /mnt/image
umount -l "$CHROOT/mnt/out" || true
cd "$OUT" && sha256sum "$ISO_NAME" > "$ISO_NAME.sha256"
ls -lh "$ISO" "$ISO.sha256"
cat "$ISO.sha256"
