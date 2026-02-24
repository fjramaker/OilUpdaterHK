import json

def merge_promo_and_pip(
    encyclopedia_path="encyclopedia.json",
    pip_path="pip.json",          # your scraped file
    output_path="encyclopedia.json"
):
    # Load both files
    with open(encyclopedia_path, "r", encoding="utf-8") as f:
        encyclopedia = json.load(f)
    
    with open(pip_path, "r", encoding="utf-8") as f:
        pip_list = json.load(f)

    # Build lookup: id -> { "promo": value, "PIP": value, "infographic": value }
    link_map = {}
    for item in pip_list:
        item_id = item.get("id")
        if item_id:
            link_map[item_id] = {
                "promo": item.get("promo"),
                "PIP": item.get("pip"),
                "infographic": item.get("infographic") # Added infographic
            }

    # Merge into encyclopedia
    updated = 0
    missing = 0
    for item in encyclopedia:
        item_no = item.get("itemNo")
        
        if item_no in link_map:
            # Create references dict if it doesn't exist
            if "references" not in item:
                item["references"] = {}
            
            source_data = link_map[item_no]
            
            # --- PROMO LOGIC ---
            if source_data.get("promo"):
                item["references"]["promo"] = source_data["promo"]
            else:
                item["references"].pop("promo", None)

            # --- INFOGRAPHIC LOGIC ---
            # Added infographic update/delete logic
            if source_data.get("infographic"):
                item["references"]["infographic"] = source_data["infographic"]
            else:
                item["references"].pop("infographic", None)

            # --- PIP LOGIC ---
            if source_data.get("PIP"):
                item["references"]["PIP"] = source_data["PIP"]
            
            updated += 1
        else:
            missing += 1

    # Save
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(encyclopedia, f, indent=2, ensure_ascii=False)

    print("=" * 60)
    print("PROMO + PIP + INFOGRAPHIC MERGE SUMMARY")
    print("=" * 60)
    print(f"Total encyclopedia entries : {len(encyclopedia)}")
    print(f"Links updated/cleaned      : {updated}")
    print(f"Missing entries            : {missing}")
    print("=" * 60)
    print("Done. Encyclopedia now includes 'infographic' and clean 'promo' fields.")


if __name__ == "__main__":
    merge_promo_and_pip()