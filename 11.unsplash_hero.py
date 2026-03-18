import requests
import json
import time
import os

# ================== CONFIG ==================
UNSPLASH_ACCESS_KEY = "1ShfLdQ6aDnNrwhEgWHbdxICaGKMxbVKf5DoIoyLgQ8" 

INPUT_FILE  = "hero.json"
OUTPUT_FILE = "unsplash_hero_updated.json"  # where we save the result + progress

# ================== LOAD DATA ==================
if not os.path.exists(INPUT_FILE):
    print(f"Error: File '{INPUT_FILE}' not found in the current directory.")
    exit(1)

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Loaded {len(data)} items from {INPUT_FILE}")

# ================== FUNCTION (unchanged except minor cleanup) ==================
def get_url(name):
    query = name.strip()
    print(f"\n🔍 Searching for: '{query}'")
    
    url = "https://api.unsplash.com/search/photos"
    params = {
        "query": query,
        "per_page": 1,
        "orientation": "squarish"
    }
    headers = {"Authorization": "Client-ID " + UNSPLASH_ACCESS_KEY}
    
    try:
        r = requests.get(url, params=params, headers=headers, timeout=10)
        print(f"  Status code: {r.status_code}")
        
        if r.status_code != 200:
            print(f"  API error - status {r.status_code}")
            return None
            
        result = r.json()
        total = result.get("total", 0)
        print(f"  Total results found: {total}")
        
        if total > 0 and result.get("results"):
            first = result["results"][0]
            print(f"  ✓ FOUND! Using photo: {first.get('description') or 'no description'}")
            raw = first["urls"]["raw"]
            return raw + "?w=500&h=500&fit=crop&crop=entropy&auto=format&ixlib=rb-4.1.0&q=80"
        else:
            print(f"  ✗ No results for '{query}'")
            # Optional: show short preview only when debugging needed
            # print(f"  Response preview: {json.dumps(result, indent=2)[:400]}...")
    except Exception as e:
        print(f"  Error: {e}")
    
    return None

# ================== MAIN LOOP – resume-friendly ==================
updated_count = 0
skipped_count = 0

for i, item in enumerate(data):
    # Accept both Python None and JSON null (loaded as None)
    if item.get("hero") is not None and item["hero"] != "":
        skipped_count += 1
        continue  # already has a value → skip
    
    print(f"\n[{i+1}/{len(data)}] Processing {item['name']} ({item['itemNo']})")
    
    image_url = get_url(item["name"])
    
    item["hero"] = image_url  # set it (None if failed)
    
    if image_url:
        updated_count += 1
    
    # Save after EVERY item → resume works even after interruption
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"  → Saved progress ({'updated' if image_url else 'failed/no result'})")
    
    time.sleep(1.3)  # ~46 requests/hour → very safe under 50/h limit

# ================== FINAL SUMMARY ==================
print("\n" + "="*70)
print(f"Finished processing.")
print(f"Already had value : {skipped_count}")
print(f"Newly filled      : {updated_count}")
print(f"Still null        : {len(data) - skipped_count - updated_count}")
print(f"Latest save → {OUTPUT_FILE}")
print("="*70)

# Optional: overwrite input file if you want (careful!)
# with open(INPUT_FILE, "w", encoding="utf-8") as f:
#     json.dump(data, f, indent=2, ensure_ascii=False)
# print("Also updated original hero.json")