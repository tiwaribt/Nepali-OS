# पाठ ३: GGUF र प्रकाशन / Lesson 3: GGUF and publishing
Developed by ::Balram.Com.Np::

## One-click GGUF
`nova-nepali-ai-studio gguf my-tutor Q4_K_M`
Merge LoRA → convert (llama.cpp) → quantize → validate → SHA256 → model card.
- Q4_K_M: सानो, छिटो, default | Q5_K_M: अलि राम्रो गुणस्तर
- Q8_0: ठूलो, लगभग मूल गुणस्तर | F16: सबैभन्दा ठूलो
- Test: llama-cli वा Ollama (`ollama create my-tutor -f Modelfile`)

## Publish / प्रकाशन (GitHub / Hugging Face)
1. Base model license जाँच्नुहोस्; dataset license लेख्नुहोस्
2. Model card (README.md) पूरा गर्नुहोस्: प्रयोग, सीमा, डाटा स्रोत
3. ठूलो .gguf Git मा नराख्नुहोस् — Hugging Face / GitHub Release प्रयोग गर्नुहोस्
4. व्यक्तिगत/कपिराइट डाटा कहिल्यै publish नगर्नुहोस्

## Responsible AI / जिम्मेवार AI
AI गलत हुन सक्छ — महत्त्वपूर्ण कुरा जाँच्नुहोस्। परीक्षा चिटिङ, चिकित्सा,
कानुनी वा आर्थिक निर्णयका लागि भर नपर्नुहोस्।
