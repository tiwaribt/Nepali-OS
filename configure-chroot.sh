#!/bin/bash
# Runs INSIDE the Debian trixie chroot. Builds NovaOS 2027 Prototype system.
set -u
umask 022
export DEBIAN_FRONTEND=noninteractive
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
log(){ echo "[novaos] $*"; }

# --- APT sources: official Debian only. main + contrib (winetricks).
# No non-free / non-free-firmware by default (open-source default).
mkdir -p /etc/apt/sources.list.d
cat > /etc/apt/sources.list.d/debian.sources <<'EOF'
Types: deb
URIs: http://deb.debian.org/debian
Suites: trixie trixie-updates trixie-backports
Components: main contrib
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg

Types: deb
URIs: http://deb.debian.org/debian-security
Suites: trixie-security
Components: main contrib
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
EOF
rm -f /etc/apt/sources.list
cat > /etc/apt/apt.conf.d/99novaos-build <<'EOF2'
Acquire::Queue-Mode "access";
Acquire::http::Pipeline-Depth "0";
Acquire::Retries "8";
Acquire::http::Timeout "60";
Acquire::https::Timeout "60";
EOF2
# package lists copied from host; apt update needs network (works on real PC)

# Packages were downloaded on the host into /var/cache/apt/archives
# (apt in chroot cannot reach the egress proxy). Install offline.
cp /tmp/novaos-pinning /etc/apt/preferences.d/novaos-pinning 2>/dev/null || true
PKGS=$(cat /tmp/packages.txt)
dpkg --force-confold --force-confdef --configure -a || true
log "installing $(echo $PKGS | wc -w) top-level packages offline"
# shellcheck disable=SC2086
if ! apt-get install -y --no-install-recommends --no-download -o Dpkg::Options::=--force-confold -o Dpkg::Options::=--force-confdef $PKGS; then
  log "bulk install failed, retrying one-by-one offline"
  for pkg in $PKGS; do
    apt-get install -y --no-install-recommends --no-download -o Dpkg::Options::=--force-confold -o Dpkg::Options::=--force-confdef "$pkg" || echo "FAILED: $pkg" >> /tmp/novaos-missing-packages.txt
  done
fi
dpkg --configure -a || true

# --- Identity ---
echo novaos > /etc/hostname
cat > /etc/hosts <<'EOF'
127.0.0.1 localhost
127.0.1.1 novaos
::1 localhost ip6-localhost ip6-loopback
EOF
cat > /etc/os-release <<'EOF'
PRETTY_NAME="NovaOS 2027 Prototype (Debian 13 based)"
NAME="NovaOS 2027 Prototype"
VERSION_ID="0.1"
VERSION="0.1 Prototype"
ID=novaos
ID_LIKE=debian
VARIANT="An OS for all Nepali"
VARIANT_ID=nepal
HOME_URL="https://balram.com.np/"
DOCUMENTATION_URL="https://www.debian.org/doc/"
SUPPORT_URL="https://www.debian.org/support"
BUG_REPORT_URL="https://bugs.debian.org/"
LOGO=nova-logo
EOF
cat > /etc/novaos-release <<'EOF'
NOVAOS_NAME="NovaOS 2027 Prototype"
NOVAOS_TAGLINE="An OS for all Nepali"
NOVAOS_TAGLINE_NE="सबै नेपालीका लागि OS"
NOVAOS_DEVELOPED_BY="::Balram.Com.Np::"
NOVAOS_BASE="Debian 13 (trixie)"
EOF
cat > /etc/motd <<'EOF'
NovaOS 2027 Prototype - An OS for all Nepali
Developed by ::Balram.Com.Np::
Nepal-first, AI-native, open-source (Debian 13 based). Type: nova-about
EOF
cat > /etc/issue <<'EOF'
NovaOS 2027 Prototype - An OS for all Nepali
Developed by ::Balram.Com.Np::  (\n) (\l)

EOF
cat > /etc/locale.gen <<'EOF4'
en_US.UTF-8 UTF-8
ne_NP.UTF-8 UTF-8
en_GB.UTF-8 UTF-8
EOF4
locale-gen || true
echo 'LANG=en_US.UTF-8' > /etc/default/locale
ln -sf /usr/share/zoneinfo/Asia/Kathmandu /etc/localtime
echo Asia/Kathmandu > /etc/timezone

# --- Live user (created at boot by live-config; NOT in squashfs) ---
mkdir -p /etc/live/config.conf.d
cat > /etc/live/config.conf.d/novaos.conf <<'EOF'
LIVE_USER_DEFAULT_GROUPS="audio cdrom dip floppy video plugdev netdev powerdev scanner bluetooth fuse kvm libvirt sudo"
EOF

# --- SDDM autologin for live session (prototype only) ---
mkdir -p /etc/sddm.conf.d
cat > /etc/sddm.conf.d/novaos.conf <<'EOF'
[Autologin]
User=nova
Session=lxqt.desktop
Relogin=false

[General]
DisplayServer=x11
HaltCommand=/usr/bin/systemctl poweroff
RebootCommand=/usr/bin/systemctl reboot

[Theme]
Current=debian-elarun
CursorTheme=breeze_cursors
Font=Inter,10,-1,5,50,0,0,0,0,0
EOF

# --- Security defaults ---
ufw default deny incoming || true
ufw default allow outgoing || true
ufw --force enable || true
cat > /etc/sysctl.d/99-novaos-hardening.conf <<'EOF'
kernel.dmesg_restrict=1
kernel.yama.ptrace_scope=1
kernel.unprivileged_bpf_disabled=1
net.ipv4.conf.all.rp_filter=1
net.ipv4.conf.default.rp_filter=1
net.ipv4.tcp_syncookies=1
fs.protected_hardlinks=1
fs.protected_symlinks=1
EOF
cat > /etc/apt/apt.conf.d/20auto-upgrades <<'EOF'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
EOF
cat > /etc/apt/apt.conf.d/52novaos-unattended <<'EOF'
Unattended-Upgrade::Origins-Pattern {
        "origin=Debian,codename=${distro_codename}-security,label=Debian-Security";
};
Unattended-Upgrade::Remove-Unused-Dependencies "true";
EOF
# Firefox privacy policy (telemetry off)
mkdir -p /usr/lib/firefox-esr/distribution /etc/firefox-esr
cat > /usr/lib/firefox-esr/distribution/policies.json <<'EOF'
{"policies":{"DisableTelemetry":true,"DisableFirefoxStudies":true,"DisablePocket":true,"DontCheckDefaultBrowser":true,"OverrideFirstRunPage":"","OverridePostUpdatePage":""}}
EOF
# zram for low-RAM
cat > /etc/default/zramswap <<'EOF'
ALGO=zstd
PERCENT=50
EOF

# --- Services ---
systemctl enable NetworkManager sddm ufw apparmor unattended-upgrades bluetooth 2>/dev/null || true
systemctl enable cups.socket 2>/dev/null || true
systemctl disable cups.service libvirtd.service waydroid-container.service 2>/dev/null || true
# Web/mail/database servers: preinstalled but OFF by default (localhost-first,
# firewall deny-incoming). Start via Nova Web Stack panel when needed.
systemctl disable apache2 nginx caddy lighttpd mariadb postgresql redis-server \
  postfix dovecot rspamd opendkim php8.4-fpm tomcat10 2>/dev/null || true
systemctl enable libvirtd.socket 2>/dev/null || true
systemctl set-default graphical.target || true

# --- Calamares branding: NovaOS names, keep Debian module sequence ---
if [ -f /etc/calamares/branding/debian/branding.desc ]; then
  sed -i 's/Debian GNU\/Linux/NovaOS 2027 Prototype/g; s/Debian/NovaOS/g' /etc/calamares/branding/debian/branding.desc || true
  sed -i \
    -e 's|^    productName:.*|    productName:         NovaOS 2027 Prototype|' \
    -e 's|^    shortProductName:.*|    shortProductName:    NovaOS|' \
    -e 's|^    version:.*|    version:             2027 Prototype|' \
    -e 's|^    shortVersion:.*|    shortVersion:        2027|' \
    -e 's|^    versionedName:.*|    versionedName:       NovaOS 2027 Prototype - An OS for all Nepali|' \
    -e 's|^    shortVersionedName:.*|    shortVersionedName:  NovaOS 2027|' \
    -e 's|^    productUrl:.*|    productUrl:          https://balram.com.np/|' \
    /etc/calamares/branding/debian/branding.desc || true
fi
# Installer slideshow welcome text (branding only; module sequence untouched)
if [ -f /etc/calamares/branding/debian/show.qml ]; then
  sed -i 's|Welcome to Debian GNU/Linux.|Welcome to NovaOS 2027 Prototype - An OS for all Nepali.<br/>Developed by ::Balram.Com.Np::|' \
    /etc/calamares/branding/debian/show.qml || true
fi
ls -R /etc/calamares 2>/dev/null | head -80 > /tmp/novaos-calamares-files.txt || true
cat /etc/calamares/settings.conf 2>/dev/null >> /tmp/novaos-calamares-files.txt || true
cat /etc/calamares/modules/unpackfs.conf 2>/dev/null >> /tmp/novaos-calamares-files.txt || true

# --- Desktop database / icons ---
gtk-update-icon-cache -f /usr/share/icons/hicolor 2>/dev/null || true
update-desktop-database /usr/share/applications 2>/dev/null || true
chmod +x /usr/local/bin/nova-* 2>/dev/null || true
# Desktop README shortcut content
cp /usr/share/doc/novaos/COMPATIBILITY.txt /etc/skel/Desktop/README-Compatibility.txt 2>/dev/null || true

# --- Initramfs: broad storage/network/VM modules ---
mkdir -p /etc/initramfs-tools
sed -i 's/^MODULES=.*/MODULES=most/' /etc/initramfs-tools/initramfs.conf 2>/dev/null || echo 'MODULES=most' >> /etc/initramfs-tools/initramfs.conf
grep -q '^COMPRESS=' /etc/initramfs-tools/initramfs.conf && sed -i 's/^COMPRESS=.*/COMPRESS=zstd/' /etc/initramfs-tools/initramfs.conf || echo 'COMPRESS=zstd' >> /etc/initramfs-tools/initramfs.conf
# Power defaults: balanced profile, lid suspend
mkdir -p /etc/systemd/logind.conf.d
cat > /etc/systemd/logind.conf.d/novaos-power.conf <<'EOF3'
[Login]
HandleLidSwitch=suspend
HandleLidSwitchExternalPower=suspend
IdleAction=lock
IdleActionSec=10min
EOF3
systemctl enable power-profiles-daemon thermald acpid bolt switcheroo-control iio-sensor-proxy 2>/dev/null || true
systemctl enable open-vm-tools qemu-guest-agent spice-vdagent 2>/dev/null || true
# --- Initramfs with live-boot ---
update-initramfs -u -k all || update-initramfs -u

# --- Cleanup ---
apt-get clean
rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*.deb /tmp/* /var/log/*.log 2>/dev/null || true
mkdir -p /tmp && chmod 1777 /tmp
# Live image needs a valid machine-id for dbus/logind; Calamares regenerates on install
cat /proc/sys/kernel/random/uuid | tr -d '-' > /etc/machine-id
chmod 444 /etc/machine-id
ln -sf /etc/machine-id /var/lib/dbus/machine-id
sed -i '/^Type=/a Hidden=true' /usr/share/applications/calamares-install-debian.desktop 2>/dev/null || true
chmod 755 /etc /usr
groupadd --system power 2>/dev/null || true
chmod -R a+rX /usr/share /usr/local /etc/skel /etc/xdg /etc/calamares 2>/dev/null || true
dpkg-query -W -f='${Package} ${Version}\n' | sort > /usr/share/doc/novaos/package-manifest.txt
log "configure done. packages: $(wc -l < /usr/share/doc/novaos/package-manifest.txt)"
