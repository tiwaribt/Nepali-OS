#!/usr/bin/env python3
"""Download optional proprietary firmware .debs from official Debian pool,
verifying SHA256 against the signed-archive Packages index (via HTTPS)."""
import gzip, hashlib, pathlib, urllib.request, sys
BASE=pathlib.Path(__file__).resolve().parent/"image"/"driver-pack"
BASE.mkdir(parents=True, exist_ok=True)
WANT={"firmware-iwlwifi","firmware-realtek","firmware-brcm80211","firmware-atheros",
"firmware-amd-graphics","firmware-intel-graphics","firmware-intel-sound",
"firmware-sof-signed","firmware-misc-nonfree","firmware-linux-nonfree",
"intel-microcode","amd64-microcode","firmware-intel-misc","firmware-mediatek",
"firmware-qcom-soc","firmware-samsung","firmware-cavium","firmware-netronome",
"firmware-bnx2x","firmware-bnx2","firmware-qlogic","firmware-myricom"}
found={}
for comp in ["non-free-firmware","non-free"]:
    url=f"https://deb.debian.org/debian/dists/trixie/{comp}/binary-amd64/Packages.gz"
    print("index",url)
    data=gzip.decompress(urllib.request.urlopen(url,timeout=60).read()).decode()
    for stanza in data.split("\n\n"):
        fields={}
        for line in stanza.splitlines():
            if ": " in line and not line.startswith(" "):
                k,v=line.split(": ",1); fields[k]=v
        if fields.get("Package") in WANT and fields["Package"] not in found:
            found[fields["Package"]]=fields
print("found",sorted(found))
missing=sorted(WANT-set(found)); print("missing",missing)
manifest=[]
for name,f in sorted(found.items()):
    url="https://deb.debian.org/debian/"+f["Filename"]
    dest=BASE/pathlib.Path(f["Filename"]).name
    if not dest.exists() or hashlib.sha256(dest.read_bytes()).hexdigest()!=f["SHA256"]:
        print("download",name,f["Version"],int(f["Size"])//1024,"KiB")
        urllib.request.urlretrieve(url,dest)
    h=hashlib.sha256(dest.read_bytes()).hexdigest()
    assert h==f["SHA256"], f"SHA256 mismatch {name}"
    manifest.append(f"{h}  {dest.name}  # {name} {f['Version']}")
(BASE/"SHA256SUMS.txt").write_text("\n".join(manifest)+"\n")
(BASE/"README-DRIVER-PACK.txt").write_text(
"OPTIONAL PROPRIETARY FIRMWARE - NOT OPEN-SOURCE\n"
"================================================\n"
"These Debian non-free-firmware packages are NOT installed by default.\n"
"NovaOS default system is open-source (Debian main/contrib).\n"
"Install only if your Wi-Fi/GPU/audio hardware does not work without them:\n"
"  nova-driver-center --install-offline-pack\n"
"or: sudo apt install /run/live/medium/driver-pack/*.deb  (live mode)\n"
"Checksums: SHA256SUMS.txt (verified against Debian archive index at build).\n"
"Licenses: see each package's copyright file after install; firmware is\n"
"redistributed under its vendor license via Debian non-free-firmware.\n")
print("total MiB", sum(p.stat().st_size for p in BASE.glob('*.deb'))//1048576)
