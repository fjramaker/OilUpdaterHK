import json
import re

# The HTML block you provided
html_data = """<div><p><a href="https://media.doterra.com/hk-otg/en/flyers/arborvitae-infographic.pdf">Arborvitae</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/basil-infographic.pdf">Basil</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/bergamot-infographic.pdf">Bergamot</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/black-pepper-infographic.pdf">Black Pepper</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/black-spruce-infographic.pdf">Black Spruce</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/blue-tansy-infographic.pdf">Blue Tansy</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/cardamom-infographic.pdf">Cardamom</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/cassia-infographic.pdf">Cassia</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/cedarwood-infographic.pdf">Cedarwood</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/cilantro-infographic.pdf">Cilantro</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/cinnamon-bark-infographic.pdf">Cinnamon</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/clary-sage-infographic.pdf">Clary Sage</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/clove-infographic.pdf">Clove</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/copaiba-infographic.pdf">Copaiba</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/coriander-infographic.pdf">Coriander</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/cypress-infographic.pdf">Cypress</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/douglas-fir-infographic.pdf">Douglas Fir</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/eucalyptus-infographic.pdf">Eucalyptus Radiata</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/fennel-sweet-infographic.pdf">Fennel (Sweet)</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/frankincense-infographic.pdf">Frankincense</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/geranium-infographic.pdf">Geranium</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/grapefruit-infographic.pdf">Grapefruit</a></p>  <p><a href="https://media.doterra.com/hk-otg/en/flyers/helichrysum-infographic.pdf">Helichrysum</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/juniper-berry-infographic.pdf">Juniper Berry</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/lavender-infographic.pdf">Lavender</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/lemon-infographic.pdf">Lemon</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/lime-infographic.pdf">Lime</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/marjoram-infographic.pdf">Marjoram</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/melaleuca-infographic.pdf">Melaleuca</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/melissa-infographic.pdf">Melissa</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/myrrh-infographic.pdf">Myrrh</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/oregano-infographic.pdf">Oregano</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/patchouli-infographic.pdf">Patchouli</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/peppermint-infographic.pdf">Peppermint</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/petitgrain-infographic.pdf">Petitgrain</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/roman-chamomile-infographic.pdf">Roman Chamomile</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/rosemary-infographic.pdf">Rosemary</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/hawaiian-sandalwood-infographic.pdf">Sandalwood (Hawaiian)</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/siberian-fir-infographic.pdf">Siberian Fir</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/spearmint-infographic.pdf">Spearmint</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/tangerine-infographic.pdf">Tangerine</a></p> <p><a href="http://media.doterra.com/hk-otg/en/flyers/thyme-infographic.pdf">Thyme</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/turmeric-infographic.pdf">Turmeric</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/vetiver-infographic.pdf">Vetiver</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/wild-orange-infographic.pdf">Wild Orange</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/wintergreen-infographic.pdf">Wintergreen</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/ylang-ylang-infographic.pdf">Ylang Ylang</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/yarrow-pom-infographic.pdf">Yarrow|POM</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/jasmine-infographic.pdf">Jasmine</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/jasmine-touch-infographic.pdf">Jasmine Touch Blend</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/neroli-touch-infographic.pdf">Neroli Touch Blend</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/rose-touch-infographic.pdf">Rose Touch Blend</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/clementine-infographic.pdf">Clementine</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/white-grapefruit-infographic.pdf.pdf">White Grapefruit</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/spikenard-infographic.pdf">Spikenard</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/sandalwood-infographic.pdf">Sandalwood</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/kumquat-infographic.pdf">Kumquat</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/hinoki-infographic.pdf">Hinoki</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/lemon-myrtle-infographic.pdf">Lemon Myrtle</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/birch-infographic.pdf">Birch</a></p> <p><a href="https://media.doterra.com/hk-otg/en/flyers/red-mandarin-infographic.pdf">Red Mandarin</a></p></div>"""

def update_pip_with_infographics(pip_path="pip.json"):
    with open(pip_path, "r", encoding="utf-8") as f:
        pip_list = json.load(f)

    # 1. Parse HTML to find (slug, full_url)
    # This regex looks for the filename before "-infographic.pdf"
    pattern = r'href="(https?://media\.doterra\.com/[^"]+/([^/]+)-infographic\.pdf(?:[^"]*)?)"'
    matches = re.findall(pattern, html_data)
    
    # Create a dictionary of {slug: full_pdf_url}
    # Special manual fix for weird ones like 'hawaiian-sandalwood' vs 'sandalwood-hawaiian'
    infographic_map = {m[1]: m[0] for m in matches}
    infographic_map['hawaiian-sandalwood'] = infographic_map.get('hawaiian-sandalwood') # alias

    # 2. Match slugs to pip.json URLs
    updated_count = 0
    for item in pip_list:
        base_url = item.get("url", "")
        # Extract the slug from the end of the product URL
        # e.g., https://media.doterra.com/eu/images/product/arborvitae -> arborvitae
        product_slug = base_url.split('/')[-1]
        
        # Check for direct match or handle the Sandalwood flip
        match_slug = product_slug
        if product_slug == "sandalwood-hawaiian": match_slug = "hawaiian-sandalwood"
        
        if match_slug in infographic_map:
            item["infographic"] = infographic_map[match_slug]
            updated_count += 1

    # 3. Save updated pip.json
    with open(pip_path, "w", encoding="utf-8") as f:
        json.dump(pip_list, f, indent=2, ensure_ascii=False)
    
    print(f"Updated {updated_count} items in pip.json with infographic links.")

if __name__ == "__main__":
    update_pip_with_infographics()