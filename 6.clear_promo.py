import json

def delete_promo_fields(file_path="encyclopedia.json"):
    try:
        # 1. Load the data
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        removed_count = 0
        
        # 2. Iterate and remove
        for item in data:
            references = item.get("references")
            if isinstance(references, dict):
                # .pop(key, None) removes the key if it exists, otherwise does nothing
                if "promo" in references:
                    references.pop("promo")
                    removed_count += 1
        
        # 3. Save the cleaned data
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        print(f"✅ Cleaned up! Removed 'promo' from {removed_count} entries.")

    except FileNotFoundError:
        print(f"❌ Error: {file_path} not found in this directory.")
    except Exception as e:
        print(f"⚠️ An error occurred: {e}")

if __name__ == "__main__":
    delete_promo_fields()