#!/usr/bin/env python3
"""Nepali AI Studio SFT LoRA/QLoRA training (preconfigured).
Developed by ::Balram.Com.Np:: - An OS for all Nepali.
Requires the one-click setup venv (torch/transformers/peft/trl/datasets).
Base model downloads on demand from Hugging Face; check its license first.
Resume: re-run with the same project; checkpoints in output/ are reused."""
import argparse, json, sys
from pathlib import Path

def load_config(path):
    try:
        import yaml
    except ImportError:
        sys.exit("PyYAML missing. Run: nova-nepali-ai-studio setup")
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    cfg = load_config(args.config)
    project = Path(args.project)
    train_file = project / "data" / "train.jsonl"
    if not train_file.exists():
        sys.exit(f"No dataset: {train_file}\nRun: nova-nepali-ai-studio prepare "
                 f"{project.name} YOUR_FILES...")
    try:
        import torch
        from datasets import load_dataset
        from peft import LoraConfig
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        from trl import SFTConfig, SFTTrainer
    except ImportError as e:
        sys.exit(f"Training stack missing ({e}). Run: nova-nepali-ai-studio setup")

    base = cfg["base_model"]
    print(f"Base model: {base}  (download on demand; license: check model card)")
    print(f"Preset: {cfg.get('preset')} | epochs={cfg['epochs']} lr={cfg['learning_rate']}")
    use_cuda = torch.cuda.is_available()
    print("Device:", torch.cuda.get_device_name(0) if use_cuda else "CPU (slow; tiny preset advised)")

    ds = load_dataset("json", data_files={
        "train": str(train_file),
        **({"validation": str(project / 'data' / 'val.jsonl')}
           if (project / "data" / "val.jsonl").exists() else {})})

    def fmt(row):
        text = f"### निर्देशन / Instruction:\n{row['instruction']}\n"
        if row.get("input"):
            text += f"### इनपुट / Input:\n{row['input']}\n"
        text += f"### उत्तर / Response:\n{row['output']}"
        return {"text": text}
    ds = ds.map(fmt)

    tok = AutoTokenizer.from_pretrained(base)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    kwargs = {}
    if cfg.get("quantize_4bit") and use_cuda:
        kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16)
    model = AutoModelForCausalLM.from_pretrained(
        base, torch_dtype=torch.bfloat16 if use_cuda else torch.float32, **kwargs)

    peft_cfg = LoraConfig(
        r=cfg.get("lora_r", 16), lora_alpha=cfg.get("lora_alpha", 32),
        lora_dropout=cfg.get("lora_dropout", 0.05), task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"])
    out = project / "output"
    sft = SFTConfig(
        output_dir=str(out), num_train_epochs=cfg["epochs"],
        per_device_train_batch_size=cfg.get("batch_size", 2),
        gradient_accumulation_steps=cfg.get("grad_accum", 8),
        learning_rate=cfg["learning_rate"], logging_steps=10,
        save_strategy="epoch", report_to=[],
        max_length=cfg.get("max_seq_len", 1024),
        use_cpu=not use_cuda, seed=42)
    trainer = SFTTrainer(model=model, args=sft, train_dataset=ds["train"],
                         eval_dataset=ds.get("validation"),
                         processing_class=tok, peft_config=peft_cfg)
    resume = any(out.glob("checkpoint-*")) if out.exists() else False
    trainer.train(resume_from_checkpoint=resume)
    adapter = out / "adapter"
    trainer.save_model(str(adapter)); tok.save_pretrained(str(adapter))
    (project / "training-summary.json").write_text(json.dumps(
        {"base_model": base, "adapter": str(adapter),
         "records": len(ds["train"])}, indent=2), encoding="utf-8")
    print(f"Done. LoRA adapter: {adapter}")
    print(f"Next one-click GGUF: nova-nepali-ai-studio gguf {project.name} Q4_K_M")

if __name__ == "__main__":
    main()
