import json
import openai
import time
from pathlib import Path
from datetime import datetime

# ---------------- CONFIG ----------------
BATCH_SIZE = 1
MODEL_DOTERRA = "deepseek-chat"
MODEL_TCM = "deepseek-chat"          # Better for chain-of-thought on TCM
INPUT_FILE = "doterra_products.json"
OUTPUT_FILE = "encyclopedia.json"
PIP_FILE = "PIP.json"
API_KEY_FILE = "deepseek_api_key.txt"
TCM_DISCLAIMER = (
    "Traditional Chinese Medicine perspective only. "
    "Not evaluated by doTERRA or any health authority. "
    "For educational purposes."
)
# ----------------------------------------

api_key = Path(API_KEY_FILE).read_text(encoding="utf-8").strip()
client = openai.OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

# ── Existing doTERRA SYSTEM + TASK PROMPT ──
# (your original, slightly polished for clarity/consistency)
SYSTEM_PROMPT = (
    "You are a strict JSON generator. "
    "Output ONLY valid JSON. No prose. No markdown."
)

TASK_PROMPT = TASK_PROMPT = """
You are an expert assistant specializing in essential oils, consumer health communication, and structured data extraction.

Task:
Generate a structured JSON entry for a essential oil products for use in a consumer website and oil blending tool.

Input:
- Oil name JSON

Output rules:
- Output VALID JSON ONLY
- Use 'type' and 'typeCN' fields for the category
- Follow the provided schema exactly
- Do not invent new benefit categories
- Do not use poetic or vague language
- Do not make disease treatment claims

Steps:
1. Usage
For aromatic, topical, and internal use:
- Indicate whether use is allowed
- Assign intent: primary, secondary, or supportive
- Add brief, practical notes
2. General Benefits
For EACH of the following canonical categories:
sleep, stress, mood, pain, skin, digestive, energy, respiratory, immune, focus
- Assign a score from 1 to 5
- Write a concise, factual summary (max 20 words)
3. Atomic Effects
List 2–5 atomic effects.
Each atomic effect MUST:
- Reference a biological system
- Describe a directional functional change
- Explain one or more general benefit scores
4. Primary Compounds
List the most commonly referenced major constituents if available.
5. Evidence
- Set evidence.level to low, moderate, or strong
- Set verifiedSource to ‘PIP’
6. References
Include:
- doTERRA product page URL
- doTERRA PIP URL

Constraints:
- Plain, confident language
- Consumer-safe phrasing
- No citations, no footnotes, no disclaimers
- No references to FDA or disease claims

With this schema:
‘
{
  ‘itemNo’: ‘string’,
  ‘name’: ‘string’,
  ‘size’: ‘number’,
  ‘unit’: ‘string’,

  ‘prices’: {
    ‘retail_hkd’: ‘number’,
    ‘member_hkd’: ‘number’
  },

  ‘category’: ‘Single Oil | Personal Care | doTERRA Women | Essential Oil Blends | Touch | Wellness | Supplements | Personal Care | Others’,

  ‘usage’: {
    ‘aromatic’: {
      ‘allowed’: true,
      ‘intent’: ‘primary | secondary | supportive’,
      ‘notes’: ‘string | null’
    },
    ‘topical’: {
      ‘allowed’: true,
      ‘intent’: ‘primary | secondary | supportive’,
      ‘dilutionGuidance’: ‘string | null’,
      ‘notes’: ‘string | null’
    },
    ‘internal’: {
      ‘allowed’: false,
      ‘intent’: ‘primary | secondary | supportive | null’,
      ‘notes’: ‘string | null’
    }
  },

  ‘generalBenefits’: {
    ‘sleep’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘stress’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘mood’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘pain’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘skin’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘digestive’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘energy’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘respiratory’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘immune’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    },
    ‘focus’: {
      ‘score’: 1,
      ‘summary’: ‘string’
    }
  },

  ‘atomicEffects’: [
    {
      ‘mechanism’: ‘string’,
      ‘domain’: ‘nervous_system | cardiovascular | endocrine | skin_barrier | digestive | respiratory | immune’,
      ‘description’: ‘string’
    }
  ],

  ‘primaryCompounds’: [
    ‘string’
  ],

  ‘evidence’: {
    ‘level’: ‘low | moderate | strong’,
    ‘verifiedSource’: ‘PIP’
  },

  ‘references’: {
    ‘productPage’: ‘url | null’,
    ‘PIP’: ‘url | null’
  }
}
‘

Here is what an example looks like:
‘
{
  ‘itemNo’: ‘30110001’,
  ‘name’: ‘Lavender’,
  ‘size’: 15,
  ‘unit’: ‘mL’,

  ‘prices’: {
    ‘retail_hkd’: 520,
    ‘member_hkd’: 310
  },

  ‘category’: ‘Single Oil’,

  ‘usage’: {
    ‘aromatic’: {
      ‘allowed’: true,
      ‘intent’: ‘primary’,
      ‘notes’: ‘Commonly diffused for relaxation and sleep support.’
    },
    ‘topical’: {
      ‘allowed’: true,
      ‘intent’: ‘secondary’,
      ‘dilutionGuidance’: ‘Dilute for sensitive skin.’,
      ‘notes’: ‘Often applied to temples or neck.’
    },
    ‘internal’: {
      ‘allowed’: true,
      ‘intent’: ‘supportive’,
      ‘notes’: ‘Use only as directed.’
    }
  },

  ‘generalBenefits’: {
    ‘sleep’: {
      ‘score’: 5,
      ‘summary’: ‘Strong support for relaxation and restful sleep.’
    },
    ‘stress’: {
      ‘score’: 5,
      ‘summary’: ‘Helps calm the nervous system.’
    },
    ‘mood’: {
      ‘score’: 5,
      ‘summary’: ‘Supports emotional balance.’
    },
    ‘pain’: {
      ‘score’: 3,
      ‘summary’: ‘May ease mild tension.’
    },
    ‘skin’: {
      ‘score’: 4,
      ‘summary’: ‘Soothes irritated skin.’
    },
    ‘digestive’: {
      ‘score’: 2,
      ‘summary’: ‘Indirect support through relaxation.’
    },
    ‘energy’: {
      ‘score’: 1,
      ‘summary’: ‘Not stimulating.’
    },
    ‘respiratory’: {
      ‘score’: 2,
      ‘summary’: ‘Gentle inhalation support.’
    },
    ‘immune’: {
      ‘score’: 3,
      ‘summary’: ‘Supports general wellness.’
    },
    ‘focus’: {
      ‘score’: 2,
      ‘summary’: ‘Improves focus indirectly by reducing stress.’
    }
  },

  ‘atomicEffects’: [
    {
      ‘mechanism’: ‘Parasympathetic nervous system activation’,
      ‘domain’: ‘nervous_system’,
      ‘description’: ‘Associated with reduced sympathetic activity and increased relaxation.’
    },
    {
      ‘mechanism’: ‘Cortisol modulation’,
      ‘domain’: ‘endocrine’,
      ‘description’: ‘Observed reductions in stress hormone levels.’
    },
    {
      ‘mechanism’: ‘Mild antimicrobial action’,
      ‘domain’: ‘immune’,
      ‘description’: ‘Demonstrated activity against certain bacteria and fungi.’
    }
  ],

  ‘primaryCompounds’: [
    ‘Linalool’,
    ‘Linalyl acetate’
  ],

  ‘evidence’: {
    ‘level’: ‘strong’,
    ‘verifiedSource’: ‘PIP’
  },

  ‘references’: {
    ‘productPage’: ‘https://www.doterra.com/US/en/p/lavender-oil’,
    ‘PIP’: ‘https://media.doterra.com/us/en/pips/doterra-lavender-essential-oil.pdf’
  }
}
‘
"""

# ── NEW: TCM-specific prompts ──
TCM_SYSTEM_PROMPT = SYSTEM_PROMPT  # Reuse strict JSON rule

TCM_TASK_PROMPT = """
You are an expert in Traditional Chinese Medicine (TCM) and essential oil pharmacognosy.

Enrich the following essential oil using ONLY these authoritative sources:
- Peter Holmes – Aromatica Vol 1 & 2 (or The Complete Book of Essential Oils / Channeling Fragrance)
- Evelyn Robert (with Jeffrey Yuen lineage) – Chinese Medicine Essential Oils: A Materia Medica and Practical Guide

Strict constraints:
1. NEVER invent or guess URLs — use book titles + "p. XX" or "chapter X" only.
2. Safety: atomicUse MUST use functional descriptions only (e.g. "supports occasional restful sleep", NEVER disease names like insomnia, flu, etc.).
3. Meridians: ONLY these codes: ["LU", "LI", "ST", "SP", "HT", "SI", "BL", "KI", "PC", "TB", "GB", "LV", "GV", "CV"]
4. References: primary must be one of the two books above (include page/section if known); secondary can be "alchemicabotanica.com" only if relevant.

First think step-by-step (Chain-of-Thought) internally:
- Step 1: Determine nature (e.g. Warm, Cool), flavors, primary meridians from sources.
- Step 2: Define primaryUse in 3–5 TCM-pattern words.
- Step 3: List 3–6 atomicUse (functional symptoms only).
- Step 4: Write concise description (1–2 sentences, TCM-focused).
- Step 5: List any key cautions.

Then output ONLY this JSON structure — nothing else:

{
  "name": "string",               // English name from input
  "name_CN": "string",            // Chinese name + Pinyin if standard
  "tcm": {
    "nature": "string",
    "flavor": ["string", ...],
    "meridians": ["LU", ...],     // must use exact codes
    "primaryUse": "string",
    "atomicUse": ["string", ...],
    "description": "string",
    "cautions": ["string", ...]
  },
  "tcmReferences": {
    "primary": {
      "book": "string",
      "author": "string",
      "pageOrSection": "string | null"
    },
    "secondary": {
      "site": "string | null",
      "url": "string | null"      // only if truly known, else null
    }
  }
}

Input oil: { "name": "[OIL_NAME]" }
"""

# ── LOAD functions (unchanged) ──
def load_input():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            for v in data.values():
                if isinstance(v, list):
                    return v
        raise ValueError("Could not find input array")

def load_existing():
    if not Path(OUTPUT_FILE).exists():
        return []
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            if isinstance(data, list):
                return data
        except Exception:
            pass
    return []

# ── doTERRA call (minor polish: add print for debugging) ──
def call_deepseek_doterra(item):
    response = client.chat.completions.create(
        model=MODEL_DOTERRA,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": TASK_PROMPT + "\n\nINPUT:\n" + json.dumps(item, ensure_ascii=False)}
        ],
        response_format={"type": "json_object"},
        temperature=0.0,
        max_tokens=2500,
        timeout=120
    )
    content = response.choices[0].message.content.strip()
    if not content:
        raise ValueError("Empty doTERRA response")
    print(f"--- doTERRA raw for {item.get('name')}: {content[:200]}...")  # debug
    return json.loads(content)

# ── NEW: TCM call ──
def call_deepseek_tcm(oil_name):
    prompt_with_name = TCM_TASK_PROMPT.replace("[OIL_NAME]", oil_name)
    response = client.chat.completions.create(
        model=MODEL_TCM,
        messages=[
            {"role": "system", "content": TCM_SYSTEM_PROMPT},
            {"role": "user", "content": prompt_with_name}
        ],
        response_format={"type": "json_object"},
        temperature=0.15,  # slight creativity for TCM nuance, but still tight
        max_tokens=1200,
        timeout=90
    )
    content = response.choices[0].message.content.strip()
    if not content:
        raise ValueError("Empty TCM response")
    print(f"--- TCM raw for {oil_name}: {content[:200]}...")
    return json.loads(content)

# ── NEW: Merge TCM into main result ──
def add_tcm_to_entry(entry):
    if entry.get("category") != "Single Oil":  # adjust string if needed
        entry["tcm"] = None
        return entry

    oil_name = entry.get("name")
    try:
        tcm_data = call_deepseek_tcm(oil_name)
        # Merge cleanly
        entry["name_CN"] = tcm_data.get("name_CN")
        entry["tcm"] = tcm_data.get("tcm")
        entry["tcmReferences"] = tcm_data.get("tcmReferences")
        entry["tcmDisclaimer"] = TCM_DISCLAIMER  # per-entry disclaimer
        print(f"✓ TCM added for {oil_name}")
    except Exception as e:
        print(f"⚠️ TCM failed for {oil_name}: {e}")
        entry["tcm"] = None
        entry["tcmDisclaimer"] = TCM_DISCLAIMER  # still add disclaimer
    return entry

# ── MAIN (your logic + new TCM stage) ──
def main():
    source = load_input()
    existing = load_existing()
    existing_ids = {e.get("itemNo") for e in existing if isinstance(e, dict)}
    enriched = existing.copy()
    total = len(source)
    skipped_existing = 0
    processed = 0
    failed = 0
    new_entries = 0
    pip_entries = []

    # Extract existing PIP
    for e in existing:
        if isinstance(e, dict):
            pip_entries.append({
                "id": e.get("itemNo"),
                "name": e.get("name"),
                "pip": e.get("references", {}).get("PIP")
            })

    print(f"Total source: {total} | Existing: {len(existing_ids)}")

    for i in range(0, total, BATCH_SIZE):
        item = source[i]
        item_id = item.get("itemNo")
        if item_id in existing_ids:
            skipped_existing += 1
            continue

        print(f"→ Processing new: {item.get('name')} ({item_id})")
        try:
            # Step 1: doTERRA enrichment
            result = call_deepseek_doterra(item)
            result["lastUpdated"] = datetime.utcnow().strftime("%Y-%m-%d")

            # Step 2: TCM enrichment (only for new Singles)
            result = add_tcm_to_entry(result)

            enriched.append(result)
            existing_ids.add(item_id)
            processed += 1
            new_entries += 1

            # PIP collection
            pip_entries.append({
                "id": result.get("itemNo"),
                "name": result.get("name"),
                "pip": result.get("references", {}).get("PIP")
            })

        except Exception as e:
            failed += 1
            print(f"⚠️ Failed {item.get('name')}: {e}")

        time.sleep(0.4)

    # Dedupe & save PIP
    seen = set()
    pip_clean = [p for p in pip_entries if p.get("id") not in seen and not seen.add(p.get("id"))]

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(enriched, f, ensure_ascii=False, indent=2)

    with open(PIP_FILE, "w", encoding="utf-8") as f:
        json.dump(pip_clean, f, ensure_ascii=False, indent=2)

    # Summary
    print("\n" + "=" * 60)
    print("ENRICHMENT SUMMARY")
    print("=" * 60)
    print(f"Total source: {total}")
    print(f"Skipped (existing): {skipped_existing}")
    print(f"Newly processed: {new_entries}")
    print(f"Failed: {failed}")
    print(f"Final size: {len(enriched)}")
    print("Done.")

if __name__ == "__main__":
    main()