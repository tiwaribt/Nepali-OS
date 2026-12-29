# NovaOS 2027 User Manual

Developed by ::Balram.Com.Np::

An OS for all Nepali / सबै नेपालीका लागि OS

# NovaOS 2027 Prototype — Full Manual / पूर्ण म्यानुअल

**An OS for all Nepali / सबै नेपालीका लागि OS**
**Developed by ::Balram.Com.Np::**

Nepal-first, AI-native, open-source prototype based on Debian 13 (amd64).
Mac-like layout + Windows-11-like Start/Dock fusion, original artwork/icons.
Not Windows/macOS; no Microsoft/Apple/Google/leaked code; no activation bypass.

---

## 1. Which ISO? / कुन ISO?
- **NovaOS-2027-Installer-amd64.iso** — boot menu *Install NovaOS* first.
  Choose this to install on a PC/VM disk.
- **NovaOS-2027-Live-amd64.iso** — boot menu *Try NovaOS Live* first.
  Full-featured live desktop, autologin, nothing installed. Same apps.
  Size exceeds a 700 MB CD — use USB/DVD/VM (8 GB+ USB).
Both show **Developed by ::Balram.Com.Np::** in boot menu, wallpaper,
welcome window, About, Start, Nepal Hub and installer.
Verify: `sha256sum -c NovaOS-2027-*.iso.sha256`

## 2. Test safely / सुरक्षित परीक्षण
VM first: Debian 64-bit, 2+ CPU, 4 GB RAM (2 GB min live), 25 GB disk, EFI.
- VMware: EFI (+Secure Boot if accepted), 3D on, NAT, ISO as CD/DVD.
  open-vm-tools preinstalled.
- VirtualBox: Enable EFI, VMSVGA 128 MB + 3D, NAT. Guest Additions:
  Devices → Insert Guest Additions CD.
- QEMU/KVM: virtio disk/net, OVMF for UEFI.
USB: balenaEtcher/Rufus (DD)/Ventoy, or
`sudo dd if=NovaOS-2027-Live-amd64.iso of=/dev/sdX bs=4M status=progress`
⚠ USB and install target disk are erased — back up first, double-check device.
Live login: user `nova`, password `live` (prototype only, autologin).
Install: desktop **Install NovaOS** → language/keyboard → erase disk
(optional LUKS, strong passphrase) or manual → user/password → reboot.
Persistence (Live): use a second USB partition labelled `persistence`
with `persistence.conf` containing `/ union`, boot with `persistence`
kernel parameter (live-boot), or simply install to disk/USB.

## 3. Desktop fusion guide / डेस्कटप
- Top bar: NovaOS menu, app/status, Nepal Hub, Nova AI, Wi-Fi, sound,
  battery, BS/AD date-time, Control Center, notifications.
- Bottom centered Dock/taskbar: Start, pinned/running apps (magnification,
  running dots), Trash. Traffic-light window buttons on the left.
- Start panel: search, pinned grid, recommended, user, power.
- Launchpad/Spotlight: app grid + unified search.
Shortcuts: `Super` Start · `Super+Space` Nova AI Intent/Spotlight ·
`Ctrl+Space` Nepali keyboard switch · `Alt+Tab` switch apps ·
`Super+Enter` terminal · `Super+D` show desktop · snap tiling keys
(see INTERFACE.txt). Light/dark wallpapers in backgrounds/novaos.
Accessibility: display scaling + large fonts in LXQt Settings,
high-contrast themes, keyboard-only navigation, onboard on-screen keyboard.

## 4. Nepal Hub / नेपाल हब
News headlines (RSS, links only), राशिफल, NEPSE, सुनचाँदी, NRB forex,
weather, BS/AD date, holidays, government services (official .gov.np
links only, no credentials stored), Nepali/Roman/English search,
morning briefing. Market/gold data shows source+date; no fake live
rates; not investment advice. Command: `nova-nepal-hub`

## 5. Nepali tools / नेपाली उपकरण
- **Dictionary** `nova-dictionary घर|house|ghar` — offline, Wiktionary
  (CC BY-SA/GFDL) data, word of the day, favorites/history.
- **Nepali Tools** `nova-nepali-tools` — BS↔AD converter/calendar,
  Roman↔Unicode, Preeti↔Unicode, digits, number-to-words, land units
  (ropani/aana, bigha/kattha), tola/gram, fiscal year, age calculator.
- **Keyboard**: fcitx5/ibus Nepali Traditional + Romanized layouts,
  `Ctrl+Space` switch, onboard on-screen keyboard, typing lessons.
- Fonts: Noto/Lohit Devanagari; spellcheck hunspell-ne; OCR tesseract-nep;
  TTS espeak-ng Nepali.

## 6. Nova AI + Nepali AI Studio
Nova AI: local-first Intent Bar/panel, learning OFF by default,
per-category opt-in, confirmation before system changes, audit log.
No model bundled; model manager guides by RAM; cloud only with your key.
**नेपाली AI Studio** (students): 
```bash
nova-nepali-ai-studio doctor
nova-nepali-ai-studio setup            # one-click stack (asks, downloads)
nova-nepali-ai-studio install-llama    # GGUF tools (official llama.cpp)
nova-nepali-ai-studio new my-tutor tutor
nova-nepali-ai-studio prepare my-tutor notes.txt data.jsonl
nova-nepali-ai-studio train my-tutor   # LoRA/QLoRA fine-tune
nova-nepali-ai-studio gguf my-tutor Q4_K_M  # merge→convert→quantize→validate
nova-nepali-ai-studio test my-tutor
```
Honest: big model from scratch needs huge data + many GPUs; student
path is fine-tuning open base models. Check base-model/data licenses.

## 7. Office, templates, designer/craft
LibreOffice Writer/Calc/Impress/Draw/Math, Nova PDF Studio (Okular,
PDF Arranger, Xournal++, OCR), Office Installer options, GIMP, Inkscape,
Krita, Scribus, Kdenlive, Audacity, VLC, 7-Zip/Ark, Firefox, Chromium.
**Nova Templates**: original Writer/Calc/Impress/Image templates
(CV, nibedan, sifaris, VAT invoice, payroll, NEPSE portfolio, pitch,
poster, infographics…) in `/usr/share/novaos/templates/library/`,
copy to ~/Templates. Web designer templates + Penpot pack (`nova-pack webdesign`).
**ArtCraft**: 18 Crafting Apps + Studio + Launcher catalog included;
binaries not bundled in this build (security check pending approval) —
official https://getartcraft.com (see ARTCRAFT.txt).

## 8. CAD / GIS / engineering / business
Preinstalled: FreeCAD, LibreCAD, OpenSCAD, SolveSpace, QGIS, GRASS,
GDAL, Octave, ngspice, units, GnuCash + Nepali VAT/business templates.
Packs: `nova-pack engineering` (KiCad, OpenFOAM, SAGA),
`nova-pack craft` (Blender, PrusaSlicer, Cura),
`nova-pack designer` (Darktable, Shotcut, LMMS, MuseScore).
DWG limited/proprietary — prefer DXF/STEP/STL. Nepal GIS: GIS-NEPAL.txt
(OSM Nepal ODbL, UTM 44N/45N, Everest datum caution).


## 8b. Nova ERP Nepal + CRM + AI / व्यवसाय
Offline local ERP for any Nepali business (kirana, wholesale, pharmacy,
restaurant, hotel, school, clinic, hardware, clothing, electronics,
agriculture, manufacturing, services, cooperative). #336699 clean UI.
```bash
nova-erp menu                 # web UI http://127.0.0.1:8765/
nova-erp init "My Shop" retail/kirana
nova-erp add-item RICE-25 "चामल 25kg" 1800 20 1500
nova-erp add-customer "Ram Bahadur" 9800000000
nova-erp add-lead "Sita Sharma" 9811111111 25000
nova-erp invoice 1 RICE-25:2,OIL-1:1 2000   # VAT 13%, stock deducts
nova-erp report               # sales/VAT/stock/dues/leads
nova-erp insights             # AI smart alerts (local rules)
nova-erp export items         # CSV export
```
Finance: chart of accounts, journal, ledger, VAT, dues, fiscal year BS/AD.
Stock: SKU/barcode, godown, reorder alert, expiry/batch fields.
Sales/POS: VAT invoice, discount, cash/eSewa/Khalti/bank record modes.
CRM: leads, pipeline stages, lead scoring, follow-ups, tickets, dues history.
Payroll/HR tables with SSF/CIT/EPF fields. Audit log. Local SQLite only;
backup = copy ~/.local/share/nova-erp/ (encrypt backup disk).
AI: built-in smart rules (low-stock, dues priority, lead score, duplicate,
sales summary) work offline now; model features (OCR bill entry, NL query,
forecast) via Nova AI/Nepali AI Studio model download, user confirms writes.
Roadmap: multi-user roles UI, print/PDF invoice designer, bank import.

## 9. Programming / web / Android / Swift
Preinstalled: Git+LFS+gh, Mercurial, SVN, Fossil, gitg, Meld, Python,
JupyterLab (localhost), Node/npm, PHP/Composer, Go, Java JDK, Kotlin,
Gradle, adb/fastboot, kubectl/kustomize/kubectx, Podman, build tools.
Packs: `nova-pack developer|android|swift|kubernetes`.
Android Studio/Flutter/Swift/Rust = heavy official downloads.
Xcode/SwiftUI/iOS simulator/App Store signing require a Mac — documented limit.
Templates: `/usr/share/novaos/templates/dev/` + `templates/web/`.

## 10. Web + mail servers / Nova Web Stack
MAMP/XAMPP equivalent, **OFF by default, localhost first**:
```bash
nova-web-stack status|start|nginx|caddy|db|stop
nova-web-stack new-site mysite     # ~/Sites, *.test, mkcert HTTPS
nova-web-stack mail|mail-start|mail-dns example.com.np
```
Apache/Nginx/Caddy/lighttpd, PHP-FPM, MariaDB, PostgreSQL, Redis,
Adminer, Postfix/Dovecot/Rspamd/OpenDKIM/Roundcube mail.
Public servers/mail need domain, static IP, PTR, open ports, TLS,
spam/abuse responsibility. Firewall deny-incoming until you open ports.
XAMPP official / DDEV / Lando: `nova-pack xampp|webdesign`.
MAMP/Laragon/WampServer are Mac/Windows only.

## 11. Remote support / रिमोट सहयोग
Preinstalled open-source: Remmina, FreeRDP, TigerVNC, GNOME Connections.
AnyDesk/TeamViewer are proprietary (personal use free, commercial paid),
not bundled; one-click official installers with warnings:
`nova-remote-support` — ⚠ never share ID/password with unknown callers;
bank/government never ask for remote access. Unattended access OFF, 2FA on.

## 12. Compatibility / अनुकूलता
Wine: many Windows .exe/.msi (not Store/UWP, drivers, anti-cheat).
Waydroid: many Android APKs, Wayland session (not banking/DRM/ARM-only).
Licensed Windows VM (Virt-Manager) for Microsoft Store/UWP/Office.
Mac DMG/GUI: experimental/documented only. Universal App Installer
routes .exe/.msi/.apk/.deb/.AppImage/.flatpakref/.dmg guidance.

## 13. Drivers / ड्राइभर
Driver Center detects hardware, maps to native Linux drivers/firmware,
fwupd/LVFS updates, modern-laptop check. Windows/Mac drivers cannot
install directly. Optional proprietary firmware pack on ISO
(`driver-pack/`, not installed by default) for Wi-Fi/GPU that need it.
VMware/VirtualBox guest tools included.

## 14. Security, privacy, updates, backup
UFW deny-incoming, AppArmor, no SSH server, unattended security updates,
Firefox telemetry off, no NovaOS telemetry, AI learning off, servers off,
LUKS install option, KeePassXC. Update: `sudo apt update && sudo apt upgrade`
or Discover. Backup: Timeshift (system) + copy ~/Documents, ~/NepaliAI,
~/Sites to external disk; test restore. Strong unique passwords; 2FA.

## 15. Troubleshooting / समस्या समाधान
- Black screen: boot *safe graphics* entry; try stable 6.12 kernel fallback.
- Wi-Fi/GPU missing: Driver Center → optional firmware pack, reboot.
- Secure Boot refusal: keep ON if accepted; disable only if firmware refuses.
- Slow live USB: use USB 3 port/drive, 4 GB+ RAM; install for speed.
- App won't run: check Compatibility Center route (Wine/Waydroid/VM/web).
- Sound/camera/fingerprint: Driver Center laptop check; model-dependent.
- Forgot password (installed): recovery via live USB + chroot `passwd`.

## 16. FAQ
- Is it Windows/macOS? No — original NovaOS on Debian, fusion-style UI.
- Free? Yes, open-source; optional proprietary apps need their licenses.
- All apps? No OS runs literally all; see compatibility routes + packs.
- Nepali everything? Nepal Hub, dictionary, tools, keyboard, date, AI.
- Source? Full GitHub-ready source ZIP with build scripts + licenses.

## 17. Feature checklist
✅ Preinstalled: desktop fusion, Nepal Hub, AI Studio, dictionary/tools,
office/templates, CAD/GIS/business/designer core, developer core,
web/mail servers (off), remote clients, Wine/Waydroid/VM tools.
📦 One-click packs: KiCad/OpenFOAM/Blender/3D-print, Android Studio,
Flutter, Swift, Rust, Kubernetes cluster, Penpot, XAMPP, data science.
⚠️ Optional proprietary: AnyDesk, TeamViewer, Chrome, ONLYOFFICE,
Windows/Office (your license).
📄 Limits: ArtCraft binaries pending approval; Mac/Xcode needs a Mac;
Store/UWP needs licensed Windows; prototype testing limits in README.

## 18. Licenses
NovaOS scripts/overlay/icons/templates: GPL-3.0-or-later.
Debian packages retain their licenses (/usr/share/doc/*/copyright).
Dictionary data CC BY-SA/GFDL (Wiktionary). Optional proprietary
firmware/apps separate, clearly labelled. ArtCraft Apache-2.0,
trademarks belong to their owners.

---
**Developed by ::Balram.Com.Np::** · An OS for all Nepali / सबै नेपालीका लागि OS
