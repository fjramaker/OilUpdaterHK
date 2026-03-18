import json
from pathlib import Path

data = json.loads(Path("encyclopedia.json").read_text(encoding="utf-8"))
heroes = {h["itemNo"]: h["hero"] for h in json.loads(Path("unsplash_hero_updated.json").read_text(encoding="utf-8"))}

for entry in data:
    if entry.get("itemNo") in heroes:
        entry.setdefault("references", {})["hero"] = heroes[entry["itemNo"]]

Path("encyclopedia.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print("hero URLs merged.")
