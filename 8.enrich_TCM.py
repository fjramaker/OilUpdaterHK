import json, time, openai
from pathlib import Path
from datetime import datetime

FILE = "encyclopedia.json"
API_KEY = Path("deepseek_api_key.txt").read_text(encoding="utf-8").strip()
client = openai.OpenAI(api_key=API_KEY, base_url="https://api.deepseek.com")

TCM_PROMPT = """You are an expert in Traditional Chinese Medicine (TCM) and essential oil pharmacognosy, with deep knowledge of classical Chinese herbal texts and modern aromatherapy TCM applications.

Your task is to generate a TCM profile for the essential oil named: [OIL_NAME]

Base your response on authoritative sources such as:
- Peter Holmes – Aromatica (Vol 1 & 2)
- Evelyn Robert (Jeffrey Yuen lineage) – Chinese Medicine Essential Oils
- 中国药典 (Chinese Pharmacopoeia)
- Classical TCM materia medica texts

STRICT OUTPUT RULES:
1. Output ONLY a valid JSON object. No prose, no markdown, no explanation.
2. atomicUse MUST use functional language only — never disease names.
   ✓ "supports comfortable digestion"   ✗ "treats IBS"
   ✓ "promotes restful sleep"           ✗ "cures insomnia"
   ✓ "eases seasonal respiratory discomfort"  ✗ "treats flu"
3. meridians MUST only use these exact codes: ["LU","LI","ST","SP","HT","SI","BL","KI","PC","TB","GB","LV","GV","CV"]
4. nature MUST be exactly one of: Hot, Warm, Neutral, Cool, Cold
5. flavor items MUST be from: Pungent, Sweet, Bitter, Sour, Salty, Astringent, Bland
6. cautions should reflect real TCM safety considerations (pregnancy, heat patterns, Yin deficiency, etc.)
7. tcmReferences.url — only include if you are certain it is real. Otherwise set to null.
8. references.hero — a direct URL to a clean macro image of the plant or botanical source.
   Only include if you are certain the URL is real and publicly accessible. Otherwise set to null.

Output this exact JSON structure:

{
  "name": "string",
  "name_CN": "Chinese characters (Pinyin romanization)",
  "tcm": {
    "nature": "Hot | Warm | Neutral | Cool | Cold",
    "flavor": ["Pungent"],
    "meridians": ["LU", "SP"],
    "primaryUse": "3–6 word TCM pattern description (e.g. Moves Qi, resolves dampness)",
    "atomicUse": [
      "functional description 1",
      "functional description 2",
      "functional description 3",
      "functional description 4",
      "functional description 5"
    ],
    "description": "1–2 sentences. TCM mechanism in plain language. Mention key organ systems and actions.",
    "cautions": [
      "caution string 1"
    ]
  },
  "tcmReferences": {
    "sourceName": "Primary source title and author",
    "url": "url or null",
    "secondarySource": "alchemicabotanica.com or other relevant source",
    "hero": "url or null"
  }
}""" 

def call_tcm(oil_name):
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "You are a strict JSON generator. Output ONLY valid JSON. No prose. No markdown."},
            {"role": "user", "content": TCM_PROMPT.replace("[OIL_NAME]", oil_name)}
        ],
        response_format={"type": "json_object"},
        temperature=0.15,
        max_tokens=1200,
        timeout=90
    )
    return json.loads(response.choices[0].message.content.strip())

data = json.loads(Path(FILE).read_text(encoding="utf-8"))
to_enrich = [o for o in data if o.get("category") == "Single Oil" and not o.get("tcm")]
print(f"{len(to_enrich)} oils need TCM enrichment")

for entry in to_enrich:
    name = entry["name"]
    print(f"→ {name}")
    try:
        result = call_tcm(name)
        entry["name_CN"] = result.get("name_CN")
        entry["tcm"] = result.get("tcm")
        entry["tcmReferences"] = result.get("tcmReferences")
        entry["tcmDisclaimer"] = "Traditional Chinese Medicine perspective only. Not evaluated by doTERRA or any health authority. For educational purposes."
        Path(FILE).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  ✓ saved")
    except Exception as e:
        print(f"  ⚠️ failed: {e}")
    time.sleep(0.4)

print("Done.")