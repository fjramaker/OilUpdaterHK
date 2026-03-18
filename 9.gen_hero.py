import json
from pathlib import Path

data = json.loads(Path("encyclopedia.json").read_text(encoding="utf-8"))
hero = [{"itemNo": o["itemNo"], "name": o["name"], "hero": None}
        for o in data if o.get("category") == "Single Oil"]
Path("hero.json").write_text(json.dumps(hero, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"{len(hero)} single oils written to hero.json")