#!/usr/bin/env python3
"""Nepali AI Studio hardware auto-detect (stdlib only, offline).
Developed by ::Balram.Com.Np:: - An OS for all Nepali."""
import os, shutil, subprocess

def ram_gb():
    try:
        for line in open("/proc/meminfo"):
            if line.startswith("MemTotal:"):
                return int(line.split()[1]) / 1048576
    except OSError:
        pass
    return 0

def gpu():
    if shutil.which("nvidia-smi"):
        try:
            out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=name,memory.total",
                 "--format=csv,noheader"], text=True, timeout=10)
            return out.strip().splitlines()
        except Exception:
            pass
    return []

def main():
    ram, cpus = ram_gb(), os.cpu_count() or 1
    disk = shutil.disk_usage(os.path.expanduser("~")).free / 1e9
    gpus = gpu()
    print("नेपाली AI Studio - Hardware check / हार्डवेयर जाँच")
    print("Developed by ::Balram.Com.Np::")
    print(f"RAM: {ram:.1f} GB | CPU cores: {cpus} | Free disk (home): {disk:.0f} GB")
    print("GPU:", "; ".join(gpus) if gpus else "none detected (CPU training)")
    if gpus and ram >= 16:
        preset = "Medium 7-8B QLoRA (GPU) - config-medium-7-8b-qlora.yaml"
    elif ram >= 16:
        preset = "Small 1-3B LoRA (CPU slow / GPU fast) - config-small-1-3b-lora.yaml"
    elif ram >= 8:
        preset = "Small 1B LoRA or Tiny CPU demo - config-tiny-cpu.yaml"
    else:
        preset = "Tiny CPU demo only (0.5B, short training) - config-tiny-cpu.yaml"
    print("Recommended preset / सिफारिस:", preset)
    print("Honest note: big model from scratch = huge data + many GPUs.")
    print("Student path: fine-tune (LoRA/QLoRA) an open base model -> GGUF.")
    if disk < 20:
        print("WARNING: <20 GB free disk. Models/checkpoints need space.")

if __name__ == "__main__":
    main()
