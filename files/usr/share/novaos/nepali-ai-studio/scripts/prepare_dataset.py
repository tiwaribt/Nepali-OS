#!/usr/bin/env python3
"""Import + clean student dataset -> train.jsonl / val.jsonl (stdlib only).
Formats: txt md pdf(via pdftotext) docx csv json jsonl.
Nepali Devanagari + Roman Nepali kept as-is (UTF-8). Dedupe + 90/10 split.
Only train on data you own or have a license for. No copyrighted textbooks
are bundled with NovaOS. Developed by ::Balram.Com.Np::"""
import argparse, csv, hashlib, json, random, re, shutil, subprocess, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

def read_text(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in (".txt", ".md"):
        return path.read_text(encoding="utf-8", errors="replace")
    if ext == ".pdf":
        if not shutil.which("pdftotext"):
            print(f"skip {path}: pdftotext not found"); return ""
        return subprocess.check_output(["pdftotext", "-layout", str(path), "-"],
                                       text=True, errors="replace")
    if ext == ".docx":
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml")
        root = ET.fromstring(xml)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paras = ["".join(t.text or "" for t in p.findall(".//w:t", ns))
                 for p in root.findall(".//w:p", ns)]
        return "\n\n".join(paras)
    return ""

def records_from(path: Path):
    ext = path.suffix.lower()
    if ext == ".jsonl":
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip():
                yield json.loads(line)
    elif ext == ".json":
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        yield from data if isinstance(data, list) else [data]
    elif ext == ".csv":
        with path.open(encoding="utf-8", errors="replace", newline="") as f:
            yield from csv.DictReader(f)
    else:
        text = read_text(path)
        for para in re.split(r"\n\s*\n", text):
            para = para.strip()
            if len(para) >= 40:
                yield {"instruction": "यस विषयमा नेपालीमा बुझाउनुहोस् / Explain this topic in Nepali.",
                       "input": "", "output": para}

def normalize(rec):
    if not isinstance(rec, dict):
        return None
    ins = rec.get("instruction") or rec.get("question") or rec.get("prompt") or ""
    inp = rec.get("input") or rec.get("context") or ""
    out = rec.get("output") or rec.get("answer") or rec.get("response") or rec.get("text") or ""
    ins, inp, out = (re.sub(r"\s+", " ", str(x)).strip() for x in (ins, inp, out))
    if not out or len(out) < 10:
        return None
    if not ins:
        ins = "नेपालीमा उत्तर दिनुहोस् / Answer in Nepali."
    return {"instruction": ins, "input": inp, "output": out}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("files", nargs="+")
    args = ap.parse_args()
    print("Privacy/copyright: only use data you own or are licensed to use.")
    print("Remove personal data (names, phone, citizenship no.) before training.")
    seen, rows = set(), []
    for name in args.files:
        p = Path(name).expanduser()
        paths = sorted(p.rglob("*")) if p.is_dir() else [p]
        for path in paths:
            if not path.is_file() or path.suffix.lower() not in (
                    ".txt", ".md", ".pdf", ".docx", ".csv", ".json", ".jsonl"):
                continue
            try:
                for rec in records_from(path):
                    row = normalize(rec)
                    if not row:
                        continue
                    key = hashlib.sha256(
                        (row["instruction"] + row["input"] + row["output"])
                        .encode()).hexdigest()
                    if key in seen:
                        continue
                    seen.add(key); rows.append(row)
            except Exception as e:
                print(f"skip {path}: {e}")
    if not rows:
        sys.exit("No usable records found. Check file formats/content.")
    random.Random(42).shuffle(rows)
    n_val = max(1, int(len(rows) * 0.1)) if len(rows) >= 10 else 0
    val, train = rows[:n_val], rows[n_val:]
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    for fname, data in [("train.jsonl", train), ("val.jsonl", val)]:
        with (out / fname).open("w", encoding="utf-8") as f:
            for r in data:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    deva = sum(1 for r in rows if re.search(r"[\u0900-\u097F]", r["output"]))
    print(f"Done: {len(train)} train + {len(val)} validation records -> {out}")
    print(f"Devanagari output in {deva}/{len(rows)} records "
          f"(rest may be Roman Nepali/English - both are OK).")
    print("Next: nova-nepali-ai-studio train <project>")

if __name__ == "__main__":
    main()
