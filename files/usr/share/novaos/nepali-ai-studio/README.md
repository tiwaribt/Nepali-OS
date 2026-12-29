# नेपाली AI Studio — Nepali AI Training for Students

**An OS for all Nepali / सबै नेपालीका लागि OS**
**Developed by ::Balram.Com.Np::**

Preconfigured inside NovaOS: import your Nepali data → fine-tune an open
base model (LoRA/QLoRA) → **one-click compile to GGUF** → test chat →
publish with a model card. Nepali Devanagari + Roman Nepali + English.

## Quick start / छिटो सुरु
```bash
nova-nepali-ai-studio doctor                 # hardware + preset
nova-nepali-ai-studio setup                  # one-click stack (asks, downloads)
nova-nepali-ai-studio install-llama          # GGUF tools (asks, builds)
nova-nepali-ai-studio new my-tutor tutor     # project template
nova-nepali-ai-studio prepare my-tutor ~/Documents/notes.txt data.jsonl
nova-nepali-ai-studio train my-tutor         # LoRA fine-tune, checkpoints/resume
nova-nepali-ai-studio gguf my-tutor Q4_K_M   # merge→convert→quantize→validate
nova-nepali-ai-studio test my-tutor          # chat with your GGUF
```
Output: `~/NepaliAI/models/my-tutor/` (.gguf + README model card +
Ollama Modelfile + SHA256SUMS.txt).

## Honest limits / सत्य कुरा
- Training a **big model from scratch** needs TB-scale licensed data and
  many GPUs. The student path is fine-tuning open base models.
- No large model is bundled in the ISO; base models download on demand.
  Check each base model's license before training/publishing.
- Only train on data you own or are licensed to use. No copyrighted
  textbooks/datasets are bundled; remove personal data first.
- CPU training works for tiny/small presets but is slow; GPU recommended
  for 3B+, required in practice for 7-8B QLoRA.
