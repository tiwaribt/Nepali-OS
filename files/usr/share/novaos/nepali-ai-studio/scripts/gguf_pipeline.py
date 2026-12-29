#!/usr/bin/env python3
"""One-click GGUF compilation: merge LoRA -> convert -> quantize -> validate.
Developed by ::Balram.Com.Np:: - An OS for all Nepali.
Uses official llama.cpp tools (install: nova-nepali-ai-studio install-llama).
Output: ~/NepaliAI/models/<project>/<name>-<quant>.gguf + model card +
Ollama Modelfile + SHA256SUMS.txt. --dry-run validates plan without tools."""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path

LLAMA_DIR = Path.home() / ".local/share/nova-nepali-ai/llama.cpp"

def run(cmd):
    print("+", " ".join(map(str, cmd)))
    subprocess.check_call([str(c) for c in cmd])

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--quant", default="Q4_K_M",
                    choices=["Q4_K_M", "Q5_K_M", "Q8_0", "F16"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    project, out = Path(args.project), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    adapter = project / "output" / "adapter"
    merged = project / "output" / "merged"
    summary = {}
    if (project / "training-summary.json").exists():
        summary = json.loads((project / "training-summary.json").read_text())
    print(f"GGUF pipeline: {args.name} -> {args.quant} -> {out}")
    print("Steps: merge LoRA -> convert_hf_to_gguf -> llama-quantize -> "
          "validate header -> SHA256 -> model card + Modelfile")
    if args.dry_run:
        print(f"[dry-run] adapter={adapter} exists={adapter.exists()}")
        print(f"[dry-run] llama.cpp={LLAMA_DIR} exists={LLAMA_DIR.exists()}")
        print("[dry-run] plan OK (no files written except output folder)")
        return
    convert = LLAMA_DIR / "convert_hf_to_gguf.py"
    quantize = LLAMA_DIR / "build/bin/llama-quantize"
    if not convert.exists() or not quantize.exists():
        sys.exit("llama.cpp tools not installed. One-click: "
                 "nova-nepali-ai-studio install-llama")
    # 1) Merge LoRA into base model (needs setup venv)
    if not merged.exists():
        if not adapter.exists():
            sys.exit(f"No LoRA adapter at {adapter}. Train first: "
                     f"nova-nepali-ai-studio train {args.name}")
        merge_py = Path(__file__).with_name("merge_lora.py")
        run([sys.executable, merge_py, "--adapter", adapter,
             "--base", summary.get("base_model", ""), "--out", merged])
    # 2) Convert merged HF model to GGUF F16
    f16 = out / f"{args.name}-f16.gguf"
    if not f16.exists():
        run([sys.executable, convert, merged, "--outfile", f16,
             "--outtype", "f16"])
    # 3) Quantize (F16 = keep as final)
    final = f16 if args.quant == "F16" else out / f"{args.name}-{args.quant}.gguf"
    if args.quant != "F16" and not final.exists():
        run([quantize, f16, final, args.quant])
    # 4) Validate GGUF header + size, checksum
    with open(final, "rb") as f:
        magic = f.read(4)
    if magic != b"GGUF":
        sys.exit(f"Validation FAILED: {final} is not a GGUF file (magic={magic!r})")
    digest = sha256(final)
    (out / "SHA256SUMS.txt").write_text(f"{digest}  {final.name}\n")
    print(f"GGUF OK: {final} ({final.stat().st_size/1e9:.2f} GB) sha256={digest}")
    # 5) Model card + Ollama Modelfile
    studio = Path("/usr/share/novaos/nepali-ai-studio")
    card_tpl = studio / "templates/model-card-template.md"
    card = card_tpl.read_text(encoding="utf-8") if card_tpl.exists() else "# {name}\n"
    (out / "README.md").write_text(card.format(
        name=args.name, base=summary.get("base_model", "see config.yaml"),
        quant=args.quant, sha256=digest), encoding="utf-8")
    (out / "Modelfile").write_text(
        f"FROM ./{final.name}\n"
        'SYSTEM "तपाईं नेपाली AI सहायक हुनुहुन्छ। You are a helpful Nepali AI assistant."\n'
        "PARAMETER temperature 0.7\n", encoding="utf-8")
    print(f"Model card: {out/'README.md'} | Ollama: cd {out} && "
          f"ollama create {args.name} -f Modelfile && ollama run {args.name}")
    print(f"Test: nova-nepali-ai-studio test {args.name}")

if __name__ == "__main__":
    main()
