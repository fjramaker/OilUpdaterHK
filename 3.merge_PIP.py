import json

def merge_promo_and_pip(
    encyclopedia_path="encyclopedia.json",
    pip_path="pip.json",          # your scraped file (now contains "promo")
    output_path="encyclopedia.json"
):
    # Load both files
    with open(encyclopedia_path, "r", encoding="utf-8") as f:
        encyclopedia = json.load(f)
    
    with open(pip_path, "r", encoding="utf-8") as f:
        pip_list = json.load(f)

    # Build lookup: id → promo (and keep old "pip" for backward compatibility)
    link_map = {}
    for item in pip_list:
        item_id = item.get("id")
        if not item_id:
            continue
            
        if "promo" in item and item["promo"]:           # new field from scraper
            link_map[item_id] = {"promo": item["promo"]}
        elif "pip" in item and item["pip"]:             # old field (still works)
            link_map[item_id] = {"PIP": item["pip"]}

    # Merge into encyclopedia
    updated = 0
    missing = 0
    for item in encyclopedia:
        item_no = item.get("itemNo")
        if item_no in link_map:
            # Create references dict if it doesn't exist
            if "references" not in item:
                item["references"] = {}
            
            # Add both promo and/or PIP (whichever is present)
            for key, value in link_map[item_no].items():
                item["references"][key] = value
            updated += 1
        else:
            missing += 1

    # Save
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(encyclopedia, f, indent=2, ensure_ascii=False)

    print("=" * 60)
    print("PROMO + PIP MERGE SUMMARY")
    print("=" * 60)
    print(f"Total encyclopedia entries : {len(encyclopedia)}")
    print(f"Links updated              : {updated}")
    print(f"Missing entries            : {missing}")
    print("=" * 60)
    print("Done. encyclopedia.json now contains both 'promo' and 'PIP' in references.")


if __name__ == "__main__":
    merge_promo_and_pip()