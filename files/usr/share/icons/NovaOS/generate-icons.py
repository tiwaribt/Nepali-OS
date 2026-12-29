#!/usr/bin/env python3
"""NovaOS 2027 icon theme generator (Python stdlib only).

Original artwork: rounded-squircle tiles with soft gradients and simple
geometric glyphs, Nepal crimson (#c8102e) / blue (#003893) accents.
Style is inspired by modern squircle/Fluent design language in general;
no Apple or Microsoft icon artwork is copied. GPL-3.0-or-later.
Run: python3 generate-icons.py [theme-dir]   (default: script's directory)
"""
import os, sys

W = 'fill="none" stroke="#ffffff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
F = 'fill="#ffffff"'
INK = 'stroke="#334155" stroke-width="6" stroke-linecap="round"'

def page(inner):
    return (f'<path d="M42 26h30l16 16v60H42z" {F}/>'
            f'<path d="M72 26v16h16" fill="#cbd5e1"/>{inner}')

G = {
 "folder": f'<path d="M24 40h32l9 11h39v45H24z" {F} opacity=".92"/><path d="M24 60h80v36H24z" {F} opacity=".72"/>',
 "globe": f'<circle cx="64" cy="64" r="32" {W}/><ellipse cx="64" cy="64" rx="15" ry="32" {W}/><path d="M32 64h64M38 45h52M38 83h52" {W}/>',
 "mail": f'<rect x="26" y="40" width="76" height="50" rx="8" {F}/><path d="M30 46l34 26 34-26" fill="none" stroke="#334155" stroke-width="6" stroke-linecap="round"/>',
 "calendar": f'<rect x="30" y="34" width="68" height="62" rx="9" {F}/><path d="M30 52h68" stroke="#c8102e" stroke-width="10"/><path d="M46 28v14M82 28v14" {W}/>' +
             "".join(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#334155"/>' for y in (66,80) for x in (46,64,82)),
 "image": f'<rect x="28" y="34" width="72" height="60" rx="9" {F}/><circle cx="48" cy="52" r="7" fill="#f59e0b"/><path d="M32 90l22-24 14 14 10-10 18 20z" fill="#0e7490"/>',
 "music": f'<path d="M52 88V42l36-8v42" {W}/><ellipse cx="44" cy="90" rx="11" ry="8" {F}/><ellipse cx="80" cy="78" rx="11" ry="8" {F}/>',
 "play": f'<circle cx="64" cy="64" r="33" {W}/><path d="M54 47l26 17-26 17z" {F}/>',
 "writer": page(f'<path d="M52 56h28M52 68h28M52 80h18" fill="none" {INK}/>'),
 "calc": page(f'<path d="M52 54h28M52 68h28M52 82h28M61 48v40M71 48v40" fill="none" stroke="#15803d" stroke-width="5"/>'),
 "impress": page(f'<rect x="50" y="52" width="8" height="26" fill="#ea580c"/><rect x="62" y="62" width="8" height="16" fill="#f59e0b"/><rect x="74" y="44" width="8" height="34" fill="#c8102e"/>'),
 "pdf": page('<text x="65" y="84" font-family="sans-serif" font-size="19" font-weight="bold" fill="#c8102e" text-anchor="middle">PDF</text>'),
 "archive": f'<path d="M32 44h64l-6 52H38z" {F} opacity=".95"/><path d="M28 44h72" {W}/><path d="M56 44v14h16V44" fill="#334155" opacity=".55"/>',
 "store": f'<path d="M38 48h52l-5 48H43z" {F}/><path d="M50 48a14 14 0 0 1 28 0" {W}/><circle cx="64" cy="72" r="7" fill="#c8102e"/>',
 "gear": "".join(f'<rect x="59" y="26" width="10" height="18" rx="4" {F} transform="rotate({a} 64 64)"/>' for a in range(0,360,45))
         + f'<circle cx="64" cy="64" r="21" {F}/><circle cx="64" cy="64" r="9" fill="#475569"/>',
 "terminal": f'<rect x="26" y="36" width="76" height="56" rx="9" fill="#111827"/><path d="M40 52l14 12-14 12M60 78h22" {W}/>',
 "shield": f'<path d="M64 26l30 11v24c0 22-13 34-30 41-17-7-30-19-30-41V37z" {F}/><path d="M50 64l10 10 19-21" fill="none" stroke="#15803d" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>',
 "chip": f'<rect x="42" y="42" width="44" height="44" rx="8" {F}/><rect x="56" y="56" width="16" height="16" fill="#334155"/>' +
         "".join(f'<path d="M{x} 30v12M{x} 86v12M30 {x}h12M86 {x}h12" {W}/>' for x in (52,64,76)),
 "layers": f'<path d="M64 30l36 18-36 18-36-18z" {F}/><path d="M30 66l34 17 34-17M30 82l34 17 34-17" {W}/>',
 "download": f'<path d="M64 28v44M44 54l20 20 20-20" {W}/><path d="M30 92h68" {W}/>',
 "nepal": f'<path d="M42 24v80" {W}/><path d="M42 28l44 16H42l48 22H42z" fill="#c8102e" stroke="#ffffff" stroke-width="4" stroke-linejoin="round"/><circle cx="56" cy="40" r="5" {F}/><circle cx="60" cy="62" r="6" {F}/>',
 "spark": f'<path d="M64 24l9 31 31 9-31 9-9 31-9-31-31-9 31-9z" {F}/><circle cx="94" cy="34" r="6" {F}/>',
 "ai": f'<path d="M64 22l8 24 24 8-24 8-8 24-8-24-24-8 24-8z" {F}/><text x="64" y="104" font-family="sans-serif" font-size="20" font-weight="bold" fill="#ffffff" text-anchor="middle">AI</text>',
 "book": f'<path d="M64 40c-8-7-20-9-30-6v56c10-3 22-1 30 6 8-7 20-9 30-6V34c-10-3-22-1-30 6z" {F}/><path d="M64 40v56" stroke="#334155" stroke-width="5"/>',
 "dict": f'<path d="M64 40c-8-7-20-9-30-6v56c10-3 22-1 30 6 8-7 20-9 30-6V34c-10-3-22-1-30 6z" {F}/><text x="64" y="76" font-family="sans-serif" font-size="24" font-weight="bold" fill="#003893" text-anchor="middle">Aa</text>',
 "keyboard": f'<rect x="24" y="42" width="80" height="46" rx="9" {F}/>' +
             "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#334155"/>' for y in (56,70) for x in (38,52,66,80,92)) +
             '<rect x="46" y="79" width="36" height="5" rx="2.5" fill="#c8102e"/>',
 "wrench": f'<path d="M82 30a18 18 0 1 0 14 24L58 92a10 10 0 0 1-14-14l38-38A18 18 0 0 0 82 30z" {F}/>',
 "cad": f'<circle cx="64" cy="58" r="28" {W}/><path d="M64 58L44 98M64 58l22 38M36 98h58" {W}/><circle cx="64" cy="58" r="5" {F}/>',
 "pin": f'<path d="M64 102S34 76 34 52a30 30 0 0 1 60 0c0 24-30 50-30 50z" {F}/><circle cx="64" cy="52" r="12" fill="#0e7490"/>',
 "bars": f'<path d="M34 96h64" {W}/><rect x="40" y="66" width="12" height="28" rx="3" {F}/><rect x="58" y="52" width="12" height="42" rx="3" {F}/><rect x="76" y="38" width="12" height="56" rx="3" fill="#fbbf24"/><path d="M38 58l24-14 22-12" {W}/>',
 "pen": f'<path d="M64 24l22 52-22 26-22-26z" {F}/><circle cx="64" cy="66" r="7" fill="#334155"/><path d="M64 73v20" stroke="#334155" stroke-width="5"/>',
 "scissors": f'<circle cx="42" cy="88" r="11" {W}/><circle cx="42" cy="40" r="11" {W}/><path d="M50 82L94 34M50 46l44 48" {W}/>',
 "palette": f'<path d="M64 28a36 36 0 1 0 22 64c-8 0-8-10 0-13a13 13 0 0 0-3-25c-6-2-12-6-12-13 0-7-3-13-7-13z" {F}/>'
            '<circle cx="46" cy="50" r="7" fill="#c8102e"/><circle cx="68" cy="42" r="7" fill="#003893"/><circle cx="44" cy="74" r="7" fill="#16a34a"/><circle cx="66" cy="66" r="7" fill="#f59e0b"/>',
 "remote": f'<rect x="28" y="38" width="72" height="46" rx="8" {F}/><path d="M52 98h24M64 84v14" {W}/><path d="M44 62a20 14 0 0 1 40 0" fill="none" stroke="#c8102e" stroke-width="7" stroke-linecap="round"/><circle cx="64" cy="62" r="6" fill="#003893"/>',
 "install": f'<circle cx="64" cy="60" r="32" {F}/><circle cx="64" cy="60" r="11" fill="#334155"/><path d="M64 96v10M48 100l16 8 16-8" {W}/>',
 "trash": f'<path d="M38 44h52l-5 54H43z" {F}/><path d="M30 44h68M52 44v-9h24v9" {W}/><path d="M54 58v28M74 58v28" stroke="#64748b" stroke-width="6" stroke-linecap="round"/>',
 "search": f'<circle cx="56" cy="56" r="26" {W}/><path d="M76 76l22 22" {W}/>',
 "home": f'<path d="M28 62L64 30l36 32" {W}/><path d="M38 56v40h52V56" {F}/><rect x="56" y="72" width="16" height="24" fill="#c8102e"/>',
 "logo": f'<path d="M34 96V34l60 62V34" fill="none" stroke="#ffffff" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/><circle cx="94" cy="30" r="8" fill="#fbbf24"/>',
 "text": page(f'<path d="M52 54h26M52 67h26M52 80h16" fill="none" {INK}/>'),
 "widgets": f'<rect x="30" y="30" width="30" height="30" rx="8" {F}/><rect x="68" y="30" width="30" height="30" rx="15" {F} opacity=".8"/><rect x="30" y="68" width="30" height="30" rx="15" {F} opacity=".8"/><rect x="68" y="68" width="30" height="30" rx="8" fill="#fbbf24"/>',
 "about": f'<circle cx="64" cy="64" r="34" {W}/><circle cx="64" cy="46" r="6" {F}/><path d="M64 60v26" {W}/>',
}
def mime(label, color):
    return page(f'<rect x="42" y="70" width="46" height="20" fill="{color}"/>'
                f'<text x="65" y="85" font-family="sans-serif" font-size="13" font-weight="bold" fill="#ffffff" text-anchor="middle">{label}</text>')

# name -> (context, colour1, colour2, glyph); aliases share the artwork
ICONS = {}
def add(names, ctx, c1, c2, glyph):
    for n in names: ICONS[n] = (ctx, c1, c2, glyph)

add(["nova-files","system-file-manager","pcmanfm-qt","org.kde.dolphin","file-manager"], "apps", "#38bdf8", "#003893", "folder")
add(["firefox-esr","firefox","web-browser","internet-web-browser","nova-browser"], "apps", "#fb923c", "#c8102e", "globe")
add(["thunderbird","mail-client","internet-mail","nova-mail"], "apps", "#60a5fa", "#1d4ed8", "mail")
add(["calendar","office-calendar","x-office-calendar","org.gnome.Calendar"], "apps", "#f87171", "#c8102e", "calendar")
add(["nova-photos","image-viewer","accessories-image-viewer","org.kde.gwenview","eog"], "apps", "#fbbf24", "#db2777", "image")
add(["nova-music","multimedia-audio-player","audio-player"], "apps", "#e879f9", "#7c3aed", "music")
add(["vlc","multimedia-player","video-player","nova-video"], "apps", "#fb923c", "#b45309", "play")
add(["libreoffice-writer","x-office-document"], "apps", "#60a5fa", "#1e40af", "writer")
add(["libreoffice-calc","x-office-spreadsheet"], "apps", "#4ade80", "#15803d", "calc")
add(["libreoffice-impress","x-office-presentation"], "apps", "#fda4af", "#c2410c", "impress")
add(["nova-pdf-studio","org.kde.okular","pdf-viewer"], "apps", "#f87171", "#991b1b", "pdf")
add(["ark","archive-manager","file-roller"], "apps", "#fbbf24", "#92400e", "archive")
add(["nova-app-store","nova-store","software-store","system-software-install","nova-get-more-apps","software-properties"], "apps", "#38bdf8", "#0369a1", "store")
add(["lxqt-config","preferences-system","system-settings","nova-control","preferences-desktop"], "apps", "#94a3b8", "#334155", "gear")
add(["qterminal","utilities-terminal","terminal","org.lxde.qterminal"], "apps", "#475569", "#0f172a", "terminal")
add(["nova-security"], "apps", "#34d399", "#065f46", "shield")
add(["nova-driver"], "apps", "#22d3ee", "#155e75", "chip")
add(["nova-compat","nova-compat-center"], "apps", "#a78bfa", "#5b21b6", "layers")
add(["nova-installer-app","nova-install-app"], "apps", "#4ade80", "#166534", "download")
add(["nova-nepal","nova-nepal-hub"], "apps", "#f87171", "#003893", "nepal")
add(["nova-ai"], "apps", "#a78bfa", "#db2777", "ai")
add(["nova-nepali-ai","nova-nepali-ai-studio"], "apps", "#f472b6", "#003893", "spark")
add(["nova-dictionary"], "apps", "#fbbf24", "#b45309", "dict")
add(["nova-nepali-tools"], "apps", "#f87171", "#7f1d1d", "keyboard")
add(["nova-cad"], "apps", "#38bdf8", "#0c4a6e", "cad")
add(["nova-gis"], "apps", "#2dd4bf", "#115e59", "pin")
add(["nova-engineering"], "apps", "#facc15", "#a16207", "wrench")
add(["nova-business"], "apps", "#4ade80", "#14532d", "bars")
add(["nova-designer"], "apps", "#e879f9", "#86198f", "pen")
add(["nova-craft"], "apps", "#fb923c", "#9a3412", "scissors")
add(["nova-artcraft"], "apps", "#f472b6", "#7c3aed", "palette")
add(["nova-remote-support"], "apps", "#60a5fa", "#172554", "remote")
add(["nova-install-novaos","nova-installer"], "apps", "#c8102e", "#003893", "install")
add(["nova-logo","nova-start","start-here"], "apps", "#2563eb", "#c8102e", "logo")
add(["nova-search","system-search","edit-find"], "apps", "#38bdf8", "#1e3a8a", "search")
add(["text-editor","accessories-text-editor","gedit"], "apps", "#cbd5e1", "#64748b", "text")
add(["nova-widgets"], "apps", "#818cf8", "#312e81", "widgets")
add(["nova-about","help-about"], "apps", "#38bdf8", "#003893", "about")
add(["nova-office-installer"], "apps", "#93c5fd", "#1e40af", "writer")
# places
add(["folder","folder-open","inode-directory"], "places", "#7dd3fc", "#0369a1", "folder")
add(["user-home","go-home"], "places", "#60a5fa", "#003893", "home")
add(["user-trash","user-trash-full","trash","trash-empty","trash-full"], "places", "#cbd5e1", "#475569", "trash")
for n, g in [("user-desktop","widgets"),("user-documents","writer"),("user-download","download"),
             ("user-pictures","image"),("user-music","music"),("user-videos","play")]:
    add([n], "places", "#93c5fd", "#1d4ed8", g)
# mimetypes
MIMES = [
 ("application-pdf","PDF","#c8102e","#f87171","#991b1b"),
 ("application-vnd.openxmlformats-officedocument.wordprocessingml.document","DOCX","#1d4ed8","#60a5fa","#1e3a8a"),
 ("application-msword","DOC","#1d4ed8","#60a5fa","#1e3a8a"),
 ("application-vnd.openxmlformats-officedocument.spreadsheetml.sheet","XLSX","#15803d","#4ade80","#14532d"),
 ("application-vnd.ms-excel","XLS","#15803d","#4ade80","#14532d"),
 ("application-vnd.openxmlformats-officedocument.presentationml.presentation","PPTX","#c2410c","#fb923c","#7c2d12"),
 ("application-vnd.ms-powerpoint","PPT","#c2410c","#fb923c","#7c2d12"),
 ("application-zip","ZIP","#92400e","#fbbf24","#78350f"),
 ("application-x-7z-compressed","7Z","#78350f","#f59e0b","#451a03"),
 ("application-x-msdownload","EXE","#334155","#94a3b8","#0f172a"),
 ("application-x-executable","APP","#334155","#94a3b8","#0f172a"),
 ("application-vnd.android.package-archive","APK","#16a34a","#86efac","#14532d"),
 ("application-x-apple-diskimage","DMG","#64748b","#cbd5e1","#334155"),
 ("application-x-gguf","GGUF","#7c3aed","#c084fc","#4c1d95"),
 ("model-x-gguf","GGUF","#7c3aed","#c084fc","#4c1d95"),
]
for name, label, band, c1, c2 in MIMES:
    ICONS[name] = ("mimetypes", c1, c2, ("mime", label, band))
for name, g, c1, c2 in [("image-x-generic","image","#fbbf24","#db2777"),
                        ("audio-x-generic","music","#e879f9","#7c3aed"),
                        ("video-x-generic","play","#fb923c","#b45309"),
                        ("text-x-generic","text","#cbd5e1","#64748b")]:
    ICONS[name] = ("mimetypes", c1, c2, g)

def svg(c1, c2, glyph):
    inner = mime(glyph[1], glyph[2]) if isinstance(glyph, tuple) else G[glyph]
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">\n'
            '<!-- NovaOS 2027 original icon, GPL-3.0-or-later, Developed by ::Balram.Com.Np:: -->\n'
            f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>\n'
            '<rect x="6" y="6" width="116" height="116" rx="30" fill="url(#g)"/>\n'
            '<rect x="6" y="6" width="116" height="58" rx="30" fill="#ffffff" opacity="0.14"/>\n'
            '<rect x="6" y="6" width="116" height="116" rx="30" fill="none" stroke="#ffffff" stroke-opacity="0.35" stroke-width="2"/>\n'
            f'{inner}\n</svg>\n')

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    for name, (ctx, c1, c2, glyph) in sorted(ICONS.items()):
        d = os.path.join(root, "scalable", ctx)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name + ".svg"), "w", encoding="utf-8") as fh:
            fh.write(svg(c1, c2, glyph))
    print(f"wrote {len(ICONS)} icons under {root}/scalable")

if __name__ == "__main__":
    main()
