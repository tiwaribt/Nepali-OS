#!/usr/bin/env python3
"""Merge LoRA adapter into base model for GGUF conversion.
Developed by ::Balram.Com.Np::. Requires setup venv (torch/peft/transformers)."""
import argparse, sys
from pathlib import Path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if not args.base:
        sys.exit("Base model unknown (training-summary.json missing). "
                 "Check project config.yaml base_model.")
    try:
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as e:
        sys.exit(f"Training stack missing ({e}). Run: nova-nepali-ai-studio setup")
    print(f"Merging {args.adapter} into {args.base} ...")
    base = AutoModelForCausalLM.from_pretrained(args.base, torch_dtype=torch.float16)
    model = PeftModel.from_pretrained(base, args.adapter)
    model = model.merge_and_unload()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(str(out), safe_serialization=True)
    AutoTokenizer.from_pretrained(args.adapter).save_pretrained(str(out))
    print(f"Merged model: {out}")

if __name__ == "__main__":
    main()
