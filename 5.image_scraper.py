import json
import requests
from bs4 import BeautifulSoup
from typing import Optional   # <-- this fixes the error

# ================== CONFIG ==================
JSON_FILE = "pip.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36"
}
TIMEOUT = 10
# ===========================================

def find_promo_image(page_url: str) -> Optional[str]:
    try:
        r = requests.get(page_url, headers=HEADERS, timeout=TIMEOUT)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        # 1. Best: Open Graph image (doTERRA always has this)
        og = soup.find("meta", property="og:image")
        if og and og.get("content"):
            return og["content"]

        # 2. Fallback: the classic 2x3 promo PNG
        for img in soup.find_all("img"):
            src = img.get("src") or ""
            if "doterra-prod-media1.s3.amazonaws.com" in src and "2x3_" in src:
                return src if src.startswith("http") else "https:" + src

        return None
    except Exception:
        return None


# ================== MAIN ==================
with open(JSON_FILE, encoding="utf-8") as f:
    data = json.load(f)

print(f"Loaded {len(data)} products. Starting scrape...\n")

for i, item in enumerate(data, 1):
    url = item.get("url")
    name = item.get("name", "Unknown")

    if not url or not url.startswith("http"):
        print(f"{i:2d}. {name} → no URL, skipping")
        item["promo"] = None
        continue

    print(f"{i:2d}. {name} → scraping...", end=" ")
    promo = find_promo_image(url)
    item["promo"] = promo
    print("✅" if promo else "❌")

# Save back
with open(JSON_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print("\nDone! pip.json now contains the 'promo' field for every product.")