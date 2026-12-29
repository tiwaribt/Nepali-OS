#!/bin/bash
set -u
cd ~/workspace/novaos-2027
CHROOT=$PWD/chroot
cleanup(){ for m in dev/pts dev/null dev/zero dev/full dev/random dev/urandom dev/tty proc sys run; do mountpoint -q "$CHROOT/$m" 2>/dev/null && umount -l "$CHROOT/$m" || true; done; }
trap cleanup EXIT
mount --bind /proc "$CHROOT/proc" 2>/dev/null || true
mount --bind /sys "$CHROOT/sys" 2>/dev/null || true
mkdir -p "$CHROOT/dev/pts" "$CHROOT/dev/shm"
for d in null zero full random urandom tty; do touch "$CHROOT/dev/$d"; mountpoint -q "$CHROOT/dev/$d" || mount --bind "/dev/$d" "$CHROOT/dev/$d" || true; done
mount -t devpts devpts "$CHROOT/dev/pts" -o gid=5,mode=620 2>/dev/null || true
mount -t tmpfs tmpfs "$CHROOT/run" 2>/dev/null || true
cat > "$CHROOT/tmp/newpkgs.txt" <<'EOF'
librecad openscad solvespace gdal-bin octave ngspice units gnucash krita scribus kdenlive freecad qgis grass remmina remmina-plugin-rdp remmina-plugin-vnc freerdp3-x11 tigervnc-viewer gnome-connections goldendict sqlite3 tesseract-ocr-nep espeak-ng onboard ibus ibus-m17n font-manager git-lfs gh pipx python3-pip python3-venv build-essential jupyterlab jupyter-notebook python3-ipykernel kubernetes-client kustomize kubectx podman nodejs npm php php-fpm composer golang default-jdk kotlin gradle adb fastboot mercurial subversion fossil gitg meld apache2 nginx caddy lighttpd mariadb-server postgresql redis-server adminer mkcert postfix dovecot-imapd dovecot-pop3d dovecot-sieve rspamd opendkim roundcube-core
EOF
cat > "$CHROOT/tmp/do-install.sh" <<'EOF2'
#!/bin/bash
export DEBIAN_FRONTEND=noninteractive
printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod +x /usr/sbin/policy-rc.d
dpkg --configure -a || true
PKGS=$(cat /tmp/newpkgs.txt)
if apt-get install -y --no-install-recommends --no-download -o Dpkg::Options::=--force-confold -o Dpkg::Options::=--force-confdef $PKGS; then
  echo INSTALL-ALL-OK
else
  echo INSTALL-BULK-FAILED-TRYING-INDIVIDUAL
  for pkg in $PKGS; do apt-get install -y --no-install-recommends --no-download -o Dpkg::Options::=--force-confold -o Dpkg::Options::=--force-confdef "$pkg" || echo "FAILED: $pkg" >> /tmp/novaos-missing2.txt; done
fi
rm -f /usr/sbin/policy-rc.d
for s in apache2 nginx caddy lighttpd mariadb postgresql redis-server postfix dovecot rspamd opendkim php8.4-fpm tomcat10; do systemctl disable "$s" 2>/dev/null || true; done
mkdir -p /usr/share/doc/novaos
dpkg-query -W -f='${Package} ${Version}\n' > /usr/share/doc/novaos/package-manifest.txt 2>/dev/null || true
echo INSTALL-DONE; wc -l /usr/share/doc/novaos/package-manifest.txt; cat /tmp/novaos-missing2.txt 2>/dev/null || echo no-missing-file
EOF2
chmod +x "$CHROOT/tmp/do-install.sh"
chroot "$CHROOT" /bin/bash /tmp/do-install.sh 2>&1 | tail -40
