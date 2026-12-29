#!/usr/bin/env python3
"""Build NovaOS Nepali dictionary SQLite DB from kaikki.org Wiktionary JSONL.

Source: https://kaikki.org/dictionary/Nepali/kaikki.org-dictionary-Nepali.jsonl
Wiktionary content is CC BY-SA / GFDL (see LICENSE-NOTICE.txt). No
copyrighted/proprietary dictionary data is used.
Usage: build-dictionary.py [input.jsonl] [output.sqlite]
       build-dictionary.py --download [output.sqlite]
Developed by ::Balram.Com.Np:: - An OS for all Nepali
"""
import json, os, sqlite3, sys, unicodedata, urllib.request

URL = "https://kaikki.org/dictionary/Nepali/kaikki.org-dictionary-Nepali.jsonl"
HERE = os.path.dirname(os.path.abspath(__file__))


def ascii_fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def words_of(items):
    out = []
    for it in items or []:
        if isinstance(it, dict) and it.get("word"):
            out.append(it["word"])
        elif isinstance(it, str):
            out.append(it)
    return out


def main():
    args = [a for a in sys.argv[1:]]
    download = "--download" in args
    args = [a for a in args if a != "--download"]
    src = args[0] if args and not download else "/tmp/kaikki-nepali.jsonl"
    dst = (args[1] if len(args) > 1 else args[0] if download and args
           else os.path.join(HERE, "nepali-dictionary.sqlite"))
    if download:
        print("Downloading", URL)
        urllib.request.urlretrieve(URL, src)
    if os.path.exists(dst):
        os.remove(dst)
    db = sqlite3.connect(dst)
    db.executescript("""
    CREATE TABLE entries(id INTEGER PRIMARY KEY, word TEXT NOT NULL,
      roman TEXT, roman_ascii TEXT, pos TEXT, ipa TEXT, glosses TEXT,
      synonyms TEXT, antonyms TEXT, examples TEXT, etymology TEXT);
    CREATE INDEX idx_word ON entries(word);
    CREATE INDEX idx_roman ON entries(roman_ascii);
    CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT);
    """)
    n = 0
    with open(src, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            word = d.get("word", "").strip()
            if not word:
                continue
            roman = ""
            for f in d.get("forms", []):
                if "romanization" in (f.get("tags") or []):
                    roman = f.get("form", "")
                    break
            ipa = "; ".join(s["ipa"] for s in d.get("sounds", []) if s.get("ipa"))
            glosses, syn, ant, ex = [], words_of(d.get("synonyms")), \
                words_of(d.get("antonyms")), []
            for s in d.get("senses", []):
                glosses += [g for g in (s.get("glosses") or []) if g]
                syn += words_of(s.get("synonyms"))
                ant += words_of(s.get("antonyms"))
                for e in s.get("examples", []) or []:
                    if e.get("text"):
                        ex.append(e["text"] + ((" — " + e["translation"])
                                   if e.get("translation") else ""))
            db.execute("INSERT INTO entries(word,roman,roman_ascii,pos,ipa,"
                       "glosses,synonyms,antonyms,examples,etymology) "
                       "VALUES(?,?,?,?,?,?,?,?,?,?)",
                       (word, roman, ascii_fold(roman), d.get("pos", ""), ipa,
                        json.dumps(glosses, ensure_ascii=False),
                        json.dumps(sorted(set(syn)), ensure_ascii=False),
                        json.dumps(sorted(set(ant)), ensure_ascii=False),
                        json.dumps(ex[:5], ensure_ascii=False),
                        (d.get("etymology_text") or "")[:500]))
            n += 1
    db.executemany("INSERT INTO meta VALUES(?,?)", [
        ("source", URL), ("license", "Wiktionary CC BY-SA / GFDL"),
        ("entries", str(n))])
    db.commit()
    db.execute("VACUUM")
    db.close()
    print(f"Built {dst}: {n} entries, {os.path.getsize(dst)} bytes")


if __name__ == "__main__":
    main()
