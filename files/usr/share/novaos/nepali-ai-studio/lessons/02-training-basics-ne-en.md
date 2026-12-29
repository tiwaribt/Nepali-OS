# पाठ २: तालिमका आधार / Lesson 2: Training basics
Developed by ::Balram.Com.Np::

- **Base model**: पहिल्यै तालिम पाएको मोडेल; हामी LoRA ले सानो भाग मात्र सिकाउँछौं
- **Epoch**: पूरै डाटा एक पटक हेर्ने; विद्यार्थीका लागि २-३ epoch सामान्य
- **Learning rate**: कति छिटो सिक्ने; धेरै भए बिग्रन्छ, कम भए सिक्दैन (preset प्रयोग गर्नुहोस्)
- **Batch size**: एक पटकमा हेर्ने उदाहरण; RAM/VRAM अनुसार preset ले मिलाउँछ
- **LoRA/QLoRA**: कम RAM/VRAM मा fine-tune गर्ने तरिका; QLoRA = 4-bit + LoRA
- **Checkpoint/resume**: तालिम रोकिए पनि फेरि चलाउँदा त्यहीँबाट सुरु हुन्छ
- **Evaluation**: val.jsonl का प्रश्न सोधेर उत्तर जाँच्नुहोस्; गलत भए डाटा सुधार्नुहोस्
- Overfit: डाटा रट्ने तर नयाँ प्रश्नमा असफल हुने — epoch घटाउनुहोस्, डाटा बढाउनुहोस्
