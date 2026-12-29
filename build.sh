#!/bin/bash
# NovaOS 2027 Prototype ISO builder (host side, run as root)
# Manual debootstrap + live-boot + squashfs + GRUB hybrid ISO (BIOS + UEFI).
set -eu
umask 022
BASE="${NOVAOS_BASE:-$(cd "$(dirname "$0")" && pwd)}"
CHROOT="$BASE/chroot"
IMAGE="$BASE/image"
OUT="${NOVAOS_OUT:-$BASE/out}"
mkdir -p "$BASE" "$IMAGE/live" "$IMAGE/boot/grub" "$IMAGE/EFI/BOOT" "$OUT"

cleanup_mounts(){
  for m in dev/pts dev/null dev/zero dev/full dev/random dev/urandom dev/tty proc sys run; do
    mountpoint -q "$CHROOT/$m" 2>/dev/null && umount -l "$CHROOT/$m" || true
  done
  mountpoint -q "$CHROOT/mnt/image" 2>/dev/null && umount -l "$CHROOT/mnt/image" || true
}
trap cleanup_mounts EXIT

if [ ! -f "$BASE/.debootstrap-done" ]; then
  echo "== debootstrap trixie =="
  debootstrap --arch=amd64 --variant=minbase \
    --components=main,contrib \
    --include=ca-certificates,debian-archive-keyring \
    --no-check-gpg \
    trixie "$CHROOT" https://deb.debian.org/debian
  touch "$BASE/.debootstrap-done"
fi

# Overlay files (NovaOS scripts, desktop config, docs)
cp -a "$BASE/files/." "$CHROOT/"
cp "$BASE/configure-chroot.sh" "$CHROOT/tmp/configure-chroot.sh"
cp "$BASE/packages.txt" "$CHROOT/tmp/packages.txt"
cp "$BASE/novaos-pinning" "$CHROOT/tmp/novaos-pinning"
chmod +x "$CHROOT"/usr/local/bin/nova-* "$CHROOT/tmp/configure-chroot.sh"

mount --bind /proc "$CHROOT/proc"
mount --bind /sys "$CHROOT/sys"
# /dev cannot be bind-mounted in this container; bind device files individually
mkdir -p "$CHROOT/dev/pts" "$CHROOT/dev/shm"
for d in null zero full random urandom tty; do
  touch "$CHROOT/dev/$d"
  mountpoint -q "$CHROOT/dev/$d" || mount --bind "/dev/$d" "$CHROOT/dev/$d" || true
done
mount -t devpts devpts "$CHROOT/dev/pts" -o gid=5,mode=620 || true
mount -t tmpfs tmpfs "$CHROOT/run" || true
cp /etc/resolv.conf "$CHROOT/etc/resolv.conf" || true

if [ ! -f "$BASE/.download-done" ]; then
  echo "== host-side package download (apt in chroot cannot use egress proxy) =="
  mkdir -p /tmp/apt-debian/lists/partial "$CHROOT/var/cache/apt/archives/partial"
  cp "$CHROOT/usr/share/keyrings/debian-archive-keyring.gpg" /tmp/debian-archive-keyring.gpg
  cat > /tmp/debian.list <<'EOF2'
deb [signed-by=/tmp/debian-archive-keyring.gpg] http://deb.debian.org/debian trixie main contrib
deb [signed-by=/tmp/debian-archive-keyring.gpg] http://deb.debian.org/debian trixie-updates main contrib
deb [signed-by=/tmp/debian-archive-keyring.gpg] http://deb.debian.org/debian trixie-backports main contrib
deb [signed-by=/tmp/debian-archive-keyring.gpg] http://deb.debian.org/debian-security trixie-security main contrib
EOF2
  APTOPTS="-o Dir::Etc::sourcelist=/tmp/debian.list -o Dir::Etc::sourceparts=- -o Dir::State::lists=/tmp/apt-debian/lists -o Dir::State::status=$CHROOT/var/lib/dpkg/status -o Dir::Cache::archives=$CHROOT/var/cache/apt/archives -o Dir::Etc::preferences=$BASE/novaos-pinning -o APT::Architecture=amd64 -o Acquire::Queue-Mode=access -o Acquire::Retries=8"
  # shellcheck disable=SC2086
  apt-get $APTOPTS update
  # shellcheck disable=SC2086
  apt-get $APTOPTS install --download-only --no-install-recommends -y $(cat "$BASE/packages.txt") 2>&1 | tail -30
  # copy package lists into chroot for offline apt
  mkdir -p "$CHROOT/var/lib/apt/lists"
  cp /tmp/apt-debian/lists/*_Packages /tmp/apt-debian/lists/*_InRelease "$CHROOT/var/lib/apt/lists/" 2>/dev/null || true
  touch "$BASE/.download-done"
fi

if [ ! -f "$BASE/.configure-done" ]; then
  echo "== configure chroot (package install) =="
  chroot "$CHROOT" /bin/bash /tmp/configure-chroot.sh 2>&1 | tee "$BASE/configure.log"
  touch "$BASE/.configure-done"
fi

echo "== kernel/initrd =="
ls "$CHROOT"/boot/vmlinuz-* "$CHROOT"/boot/initrd.img-*
# newest (backports) kernel = default, stable 6.12 = fallback
NEWK=$(ls "$CHROOT"/boot/vmlinuz-* | sort -V | tail -1)
OLDK=$(ls "$CHROOT"/boot/vmlinuz-* | sort -V | head -1)
cp "$NEWK" "$IMAGE/live/vmlinuz"
cp "$CHROOT/boot/initrd.img-$(basename "$NEWK" | sed s/vmlinuz-//)" "$IMAGE/live/initrd.img"
if [ "$OLDK" != "$NEWK" ]; then
  cp "$OLDK" "$IMAGE/live/vmlinuz-stable"
  cp "$CHROOT/boot/initrd.img-$(basename "$OLDK" | sed s/vmlinuz-//)" "$IMAGE/live/initrd-stable.img"
fi
echo "default kernel: $NEWK fallback: $OLDK"
ls -lh "$IMAGE/live/"
cp "$CHROOT/usr/share/doc/novaos/package-manifest.txt" "$BASE/package-manifest.txt" || true
cp "$CHROOT/tmp/novaos-missing-packages.txt" "$BASE/missing-packages.txt" 2>/dev/null || true
cp "$CHROOT/tmp/novaos-calamares-files.txt" "$BASE/calamares-files.txt" 2>/dev/null || true

echo "== squashfs (via chroot tools) =="
mkdir -p "$CHROOT/mnt/image"
mount --bind "$IMAGE" "$CHROOT/mnt/image"
rm -f "$IMAGE/live/filesystem.squashfs"
chroot "$CHROOT" mksquashfs / /mnt/image/live/filesystem.squashfs \
  -comp zstd -Xcompression-level 15 -b 1M -noappend \
  -p 'dev d 755 0 0' -p 'proc d 555 0 0' -p 'sys d 555 0 0' \
  -p 'run d 755 0 0' -p 'tmp d 1777 0 0' -p 'mnt d 755 0 0' \
  -e proc sys dev run tmp mnt var/cache/apt/archives var/lib/apt/lists \
  2>&1 | tail -20
ls -lh "$IMAGE/live/filesystem.squashfs"

echo "== bootloaders + ISOs (Installer + Live, same squashfs) =="
bash "$BASE/make-iso.sh" installer
bash "$BASE/make-iso.sh" live
echo "BUILD DONE"
ls -lh "$OUT"/NovaOS-2027-*.iso*
