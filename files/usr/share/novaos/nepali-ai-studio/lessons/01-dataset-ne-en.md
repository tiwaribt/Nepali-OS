# पाठ १: डाटासेट / Lesson 1: Dataset
Developed by ::Balram.Com.Np::

## Format (JSONL, one example per line)
{"instruction": "नेपालको राजधानी कुन हो?", "input": "", "output": "काठमाडौं हो।"}

- instruction = प्रश्न/कार्य, input = थप सन्दर्भ (optional), output = राम्रो उत्तर
- txt/md/pdf/docx/csv/json/jsonl import हुन्छ; सफाइ, dedupe, train/val split automatic
- Devanagari र Roman Nepali दुवै चल्छ; एउटै शैलीमा धेरै उदाहरण दिनुहोस्

## राम्रो vs नराम्रो डाटा / Good vs bad data
- राम्रो: सही, स्पष्ट, आफ्नै/लाइसेन्स भएको, विविध प्रश्न
- नराम्रो: गलत उत्तर, copy-paste textbook (copyright), व्यक्तिगत जानकारी,
  एउटै उदाहरण सयौं पटक, उत्तरमा "मलाई थाहा छैन" मात्र
- सुरुमा १००-१,००० राम्रा उदाहरण; गुणस्तर > संख्या
