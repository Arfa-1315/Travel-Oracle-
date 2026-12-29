"""Curated culturally rich destinations for Travel Oracle — Yuora.

All opening hours, fees, seasonal festivals, and budget ranges are clearly framed
as typical planning guidance — never as live ticket availability, real-time rates,
or confirmed bookings.
"""

CURATED_DESTINATIONS = [
    {
        "id": "jaipur",
        "name": "Jaipur",
        "region": "Rajasthan",
        "country": "India",
        "lat": 26.9124,
        "lon": 75.7873,
        "aliases": ["pink city", "जयपुर", "జైపూర్", "amber", "amer"],
        "tagline": "Palace courtyards, stepwells, and centuries-old block-printing guilds",
        "overview": {
            "en": "Jaipur blends rose-pink sandstone forts, astronomical wonders, vibrant bazaars, and living craft towns where families still carve wooden printing blocks by hand.",
            "hi": "जयपुर गुलाबी बलुआ पत्थर के किलों, ऐतिहासिक बाज़ारों और जीवंत हस्तशिल्प परंपराओं का अद्भुत संगम है, जहाँ परिवार आज भी हाथ से लकड़ी के ब्लॉक तैयार करते हैं।",
            "te": "జైపూర్ గులాబీ రంగు కోటలు, చారిత్రక బజార్లు మరియు తరతరాలుగా చేతితో బ్లాక్-ప్రింటింగ్ చేసే కళాకారుల సంప్రదాయాలకు నిలయం.",
        },
        "best_months": "October to March",
        "default_days": 3,
        "budget_per_person_per_day_inr": {"budget": 1800, "moderate": 4200, "comfort": 9500},
        "popular_attractions": [
            {
                "name": "Amber Fort (Amer Fort)",
                "category": "Heritage Fort",
                "description": "Hilltop palace complex overlooking Maota Lake, famous for the mirror-inlaid Sheesh Mahal.",
                "typical_hours": "Typical: 8:00 AM – 5:30 PM (verify before visit)",
                "typical_duration": "2.5–3 hours",
                "fee_note": "Ticketed entry; verify official Rajasthan Tourism rate",
            },
            {
                "name": "Hawa Mahal",
                "category": "Landmark",
                "description": "Iconic five-story honeycomb facade with 953 jharokha windows designed to catch desert breezes.",
                "typical_hours": "Typical: 9:00 AM – 5:00 PM (verify before visit)",
                "typical_duration": "1 hour",
                "fee_note": "Ticketed entry; verify current rate at gate",
            },
            {
                "name": "City Palace & Jantar Mantar",
                "category": "Royal Heritage",
                "description": "Historic royal residence beside the UNESCO-listed stone astronomical observatory.",
                "typical_hours": "Typical: 9:30 AM – 5:00 PM (verify before visit)",
                "typical_duration": "2.5 hours",
                "fee_note": "Separate tickets for palace & observatory",
            },
            {
                "name": "Nahargarh Fort Sunset Point",
                "category": "Viewpoint",
                "description": "Panoramic sunset sweep over the illuminated Pink City from the Aravalli ridge.",
                "typical_hours": "Typical: 10:00 AM – 5:30 PM (verify before visit)",
                "typical_duration": "1.5 hours",
                "fee_note": "Verify current entry & vehicle pass fees",
            },
        ],
        "hidden_gems": [
            {
                "name": "Panna Meena ka Kund",
                "why_special": "Symmetrical 16th-century crisscross stepwell tucked quietly below Amber Fort — serene in early morning light.",
                "best_time": "Before 8:30 AM",
            },
            {
                "name": "Galta Ji (Sun Temple Gorge)",
                "why_special": "Peaceful hillside ravine lined with sacred spring pools and historic pavilions away from main bazaar traffic.",
                "best_time": "Late afternoon",
            },
            {
                "name": "Patrika Gate & Jawahar Circle",
                "why_special": "Hand-painted pavilion celebrating Rajasthan's regional art motifs, lovely for quiet architectural photography.",
                "best_time": "Sunrise",
            },
        ],
        "local_food": [
            {"dish": "Dal Baati Churma", "spot_hint": "Old City traditional Rajasthani thali kitchens", "diet": "Vegetarian", "note": "Baked wheat dumplings, spiced lentils, and sweet ghee-crumbled churma."},
            {"dish": "Pyaaz Kachori & Mirchi Vada", "spot_hint": "MI Road & Johari Bazaar morning stalls", "diet": "Vegetarian", "note": "Crisp spiced onion pastry best enjoyed warm with tamarind chutney."},
            {"dish": "Ghewar", "spot_hint": "Heritage sweet shops in Bapu & Johari Bazaar", "diet": "Vegetarian", "note": "Delicate honeycomb sweet soaked in saffron syrup, especially during festivals."},
            {"dish": "Kulhad Masala Chai", "spot_hint": "Small roadside stalls near Old City gates", "diet": "Vegetarian", "note": "Cardamom-ginger tea served in biodegradable clay cups."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "Family-run haveli guesthouses & boutique hostels", "area": "Bani Park or near Sindhi Camp", "note": "Verify availability and live rates directly; no booking made."},
            {"tier": "Moderate", "style": "Restored heritage boutique hotels", "area": "C-Scheme or Old City outskirts", "note": "Walkable cafés and quieter courtyards; check official listings."},
            {"tier": "Comfort", "style": "Classic palace hotels & serene garden resorts", "area": "Civil Lines or Amer foothills", "note": "Confirm dates, policies, and current tariffs directly with the property."},
        ],
        "transport": {
            "air": "Jaipur International Airport (JAI) — ~12 km south of the center.",
            "rail": "Jaipur Junction (JP) — major broad-gauge hub connecting Delhi, Mumbai, Hyderabad, and Ahmedabad.",
            "road": "Well linked via NH48 (Delhi–Jaipur–Ajmer) and regular state/private express buses.",
            "local": "Jaipur Metro (Pink Line), e-rickshaws for narrow Old City lanes, metered/app cabs, and city buses.",
        },
        "cultural_activities": [
            "Hands-on natural-dye block printing workshop in Bagru or Sanganer",
            "Blue pottery glazing demonstration with master ceramicists",
            "Evening folk music & puppet (kathputli) storytelling hosted by local artists",
            "Guided Old City sunrise heritage walk through spice and bangle lanes",
        ],
        "local_community": [
            {
                "type": "Handicraft Village",
                "name": "Bagru & Sanganer Block-Print Guilds",
                "description": "Multi-generational artisan workshops practicing Dabu mud-resist and vegetable-dye hand block printing.",
                "why_worth_exploring": "Visiting workshops directly supports rural textile families and lets you see centuries-old botanical dyeing instead of factory prints.",
                "location_hint": "~30–40 min outside central Jaipur",
            },
            {
                "type": "Traditional Craft",
                "name": "Jaipur Blue Pottery Studios",
                "description": "Quartz-based, non-clay pottery painted in cobalt, turquoise, and floral Persian-Rajasthani motifs.",
                "why_worth_exploring": "Each piece is hand-molded and kiln-fired by local craftspeople keeping a rare GI-tagged art form alive.",
                "location_hint": "Amer Road & Kot Jewar studios",
            },
            {
                "type": "Traditional Market",
                "name": "Johari Bazaar & Maniharon ka Rasta",
                "description": "Historic Old City lanes famous for lac bangles, handmade mojari footwear, and small independent jewellers.",
                "why_worth_exploring": "Buying directly from tiny street-side bangle makers sustains traditional family micro-enterprises.",
                "location_hint": "Walled Old City near Hawa Mahal",
            },
            {
                "type": "Small Business Workshop",
                "name": "Handmade Kagzi Paper Makers",
                "description": "Eco-friendly paper crafted from recycled cotton rags in Sanganer's traditional Kagzi lane.",
                "why_worth_exploring": "Supports zero-waste sustainable artisans supplying calligraphers and bookbinders worldwide.",
                "location_hint": "Sanganer",
            },
        ],
        "seasonal_events": {
            1: "Jaipur Literature Festival (typically late Jan) & Makar Sankranti kite flying (Jan 14) — verify exact annual dates.",
            2: "Pleasant heritage festival season & winter craft melas — check official Rajasthan Tourism calendar.",
            3: "Holi & Elephant/Spring cultural celebrations (typically March) — verify live dates locally.",
            8: "Teej Festival processions in the Old City (monsoon) — confirm exact tithi dates.",
            10: "Navratri & Diwali lighting across the Pink City bazaars — verify exact annual dates.",
            11: "Peak winter cultural fairs & Pushkar season nearby — confirm live schedules.",
            12: "Winter artisan craft bazaars & pleasant daytime sightseeing.",
        },
    },
    {
        "id": "hyderabad",
        "name": "Hyderabad",
        "region": "Telangana",
        "country": "India",
        "lat": 17.3850,
        "lon": 78.4867,
        "aliases": ["hyd", "city of pearls", "हैदराबाद", "హైదరాబాద్", "charminar", "secunderabad"],
        "tagline": "Deccani forts, pearl & bangle lanes, Irani cafés, and Telugu-Urdu artistry",
        "overview": {
            "en": "Hyderabad weaves Qutb Shahi domes, sweeping granite forts, centuries-old lacquer bangle lanes, and legendary slow-cooked Deccani cuisine with lively modern tech cafés.",
            "hi": "हैदराबाद क़ुतुब शाही गुंबदों, गोलकोंडा किले, लाख की चूड़ियों वाले पुराने बाज़ारों और विश्व-प्रसिद्ध दक्कनी व्यंजनों का जीवंत संगम है।",
            "te": "హైదరాబాద్ గోల్కొండ కోట, చార్మినార్, లాడ్ బజార్ గాజుల కళ, ఇరానీ ఛాయ్ మరియు దక్కనీ రుచులకు ప్రసిద్ధి చెందిన సజీవ నగరం.",
        },
        "best_months": "October to February",
        "default_days": 3,
        "budget_per_person_per_day_inr": {"budget": 1700, "moderate": 3900, "comfort": 8800},
        "popular_attractions": [
            {
                "name": "Charminar & Mecca Masjid",
                "category": "Iconic Monument",
                "description": "Sixteenth-century four-minaret heart of the Old City surrounded by bustling historic markets.",
                "typical_hours": "Typical: 9:30 AM – 5:30 PM (verify before visit)",
                "typical_duration": "1.5 hours",
                "fee_note": "ASI monument ticket; verify live fee",
            },
            {
                "name": "Golconda Fort",
                "category": "Heritage Fort",
                "description": "Dramatic hilltop citadel celebrated for its acoustic clap architecture and sunset panoramas.",
                "typical_hours": "Typical: 9:00 AM – 5:30 PM (verify before visit)",
                "typical_duration": "2.5–3 hours",
                "fee_note": "Ticketed entry; sound-and-light show schedule varies",
            },
            {
                "name": "Salar Jung Museum",
                "category": "Museum",
                "description": "One of India's largest art & antique collections, including the famous musical clock.",
                "typical_hours": "Typical: 10:00 AM – 5:00 PM; often closed Fridays (verify)",
                "typical_duration": "2–3 hours",
                "fee_note": "Ticketed entry; verify official website",
            },
            {
                "name": "Qutb Shahi Tombs",
                "category": "Heritage Gardens",
                "description": "Restored sandstone and granite royal mausoleums set in calm landscaped gardens.",
                "typical_hours": "Typical: 9:30 AM – 4:30 PM (verify before visit)",
                "typical_duration": "1.5 hours",
                "fee_note": "Ticketed entry; verify current timing",
            },
        ],
        "hidden_gems": [
            {
                "name": "Taramati Baradari & Premamati Mosque",
                "why_special": "Breezy historic pavilion near Golconda with serene hillside views and far smaller crowds.",
                "best_time": "Late afternoon",
            },
            {
                "name": "Bansilalpet Stepwell",
                "why_special": "Beautifully restored 17th-century stepped well turned into a quiet neighborhood cultural landmark.",
                "best_time": "Morning",
            },
            {
                "name": "KBR National Park Morning Loop",
                "why_special": "Unexpected urban forest right inside the city, home to peacocks and shaded walking trails.",
                "best_time": "6:30 AM – 8:30 AM",
            },
        ],
        "local_food": [
            {"dish": "Hyderabadi Dum Biryani", "spot_hint": "Old City & Banjara Hills heritage kitchens", "diet": "Non-Veg / Veg options", "note": "Fragrant basmati rice slow-cooked with saffron, caramelized onions, and spices."},
            {"dish": "Irani Chai & Osmania Biscuits", "spot_hint": "Century-old Old City & Abids Irani cafés", "diet": "Vegetarian", "note": "Rich reduced milk tea paired with sweet-salty melt-in-mouth biscuits."},
            {"dish": "Mirchi ka Salan & Baghara Baingan", "spot_hint": "Traditional Deccani meal spots", "diet": "Vegetarian", "note": "Nutty sesame-peanut-tamarind curries deeply rooted in royal kitchens."},
            {"dish": "Qubani ka Meetha & Double ka Meetha", "spot_hint": "Traditional Old City dessert houses", "diet": "Vegetarian", "note": "Slow-stewed apricot compote and warm cardamom bread pudding."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "Clean transit hotels & cozy homestays", "area": "Abids, Secunderabad, or Himayatnagar", "note": "Close to metro & heritage core; verify availability directly."},
            {"tier": "Moderate", "style": "Design boutique hotels & lakeside stays", "area": "Banjara Hills, Jubilee Hills, or Begumpet", "note": "Great dining access; no live rates quoted here."},
            {"tier": "Comfort", "style": "Restored palace hotels & luxury business resorts", "area": "Falaknuma ridge, Hussain Sagar, or Gachibowli", "note": "Confirm availability directly with properties; no booking made."},
        ],
        "transport": {
            "air": "Rajiv Gandhi International Airport (HYD) — Pushpak Express buses & cabs connect into the city.",
            "rail": "Secunderabad (SC), Hyderabad Deccan (HYB), and Kacheguda (KCG).",
            "road": "Major national highway hub connected to Bengaluru, Vijayawada, Mumbai, and Nagpur.",
            "local": "Hyderabad Metro (fast cross-city links), autos, MMTS trains, and app-based cabs.",
        },
        "cultural_activities": [
            "Guided Old City morning chai-and-heritage walk from Madina to Charminar",
            "Bidriware silver-inlay metal craft demonstration with local artisans",
            "Handloom shopping & weaver stories at Pochampally Ikat stalls in Shilparamam",
            "Deccani poetry & classical Telugu Kuchipudi cultural evenings when scheduled",
        ],
        "local_community": [
            {
                "type": "Traditional Market",
                "name": "Laad Bazaar (Choodi Bazaar)",
                "description": "Historic 17th-century lane glittering with handmade lacquer bangles encrusted with glass stones.",
                "why_worth_exploring": "Generations of family workshops shape and stud bangles right inside narrow lanes — buying here supports local artisans directly.",
                "location_hint": "Just west of Charminar",
            },
            {
                "type": "Artisan Village",
                "name": "Shilparamam Crafts Village",
                "description": "Open-air cultural village showcasing Telangana & Andhra weavers, woodcarvers, and terracotta potters.",
                "why_worth_exploring": "Direct artisan-to-traveller sales preserve Pochampally Ikat, Nirmal painting, and Cheriyal scroll traditions.",
                "location_hint": "Madhapur / HITEC City",
            },
            {
                "type": "Traditional Craft",
                "name": "Old City Attar & Itar Perfumers",
                "description": "Tiny family shops distilling alcohol-free botanical perfumes like rose, sandalwood, and vetiver.",
                "why_worth_exploring": "A rare living sensory tradition carried forward by independent heritage perfumers.",
                "location_hint": "Pathergatti & Charminar lanes",
            },
            {
                "type": "Small Business",
                "name": "Begum Bazaar Brass & Spice Merchants",
                "description": "Centuries-old wholesale lane packed with hand-beaten copperware, aromatic Deccan spices, and small traders.",
                "why_worth_exploring": "Gives a genuine glimpse into Hyderabad's everyday merchant community beyond tourist malls.",
                "location_hint": "Near Afzal Gunj",
            },
        ],
        "seasonal_events": {
            1: "Sankranti & Deccan cultural evenings — verify exact annual dates locally.",
            7: "Bonalu festival celebrations across historic Telangana temples (July–Aug) — confirm exact dates.",
            9: "Bathukamma floral festival season (typically Sept–Oct) — verify live dates.",
            12: "Winter music, craft & literary events at Shilparamam and Lamakaan — verify live schedules.",
        },
    },
    {
        "id": "araku",
        "name": "Araku Valley",
        "region": "Andhra Pradesh",
        "country": "India",
        "lat": 18.3273,
        "lon": 82.8775,
        "aliases": ["araku", "అరకు", "అరకు లోయ", "अराकू", "borra caves", "araku coffee"],
        "tagline": "Misty Eastern Ghats valleys, shade-grown tribal coffee, and Dhimsa dance heritage",
        "overview": {
            "en": "Nestled in the Eastern Ghats, Araku Valley is famed for its scenic Vistadome rail climb, limestone Borra Caves, organic tribal coffee estates, and warm indigenous culture.",
            "hi": "पूर्वी घाट की हरी-भरी पहाड़ियों में बसी अराकू घाटी अपनी प्राकृतिक रेल यात्रा, बोर्रा गुफाओं, जैविक कॉफ़ी बागानों और जनजातीय संस्कृति के लिए जानी जाती है।",
            "te": "తూర్పు కనుమలలో ఉన్న అరకు లోయ అందమైన రైలు ప్రయాణం, బొర్రా గుహలు, ఆర్గానిక్ కాఫీ తోటలు మరియు గిరిజన ధింసా సంస్కృతికి ప్రసిద్ధి.",
        },
        "best_months": "October to February",
        "default_days": 2,
        "budget_per_person_per_day_inr": {"budget": 1500, "moderate": 3200, "comfort": 6500},
        "popular_attractions": [
            {
                "name": "Borra Caves",
                "category": "Natural Wonder",
                "description": "Million-year-old limestone caves featuring dramatic stalactites and stalagmites in the Ananthagiri Hills.",
                "typical_hours": "Typical: 10:00 AM – 5:00 PM (verify before visit)",
                "typical_duration": "1.5–2 hours",
                "fee_note": "Verify current AP Tourism entry ticket",
            },
            {
                "name": "Araku Coffee Museum & Estates",
                "category": "Culture & Tasting",
                "description": "Story of Araku's internationally celebrated shade-grown Arabica coffee cultivated by local tribal farmers.",
                "typical_hours": "Typical: 9:00 AM – 6:00 PM (verify before visit)",
                "typical_duration": "1 hour",
                "fee_note": "Modest entry / optional tasting",
            },
            {
                "name": "Tribal Museum (Araku)",
                "category": "Cultural Museum",
                "description": "Exhibits on Eastern Ghats indigenous communities, brass crafts, tools, and traditional life.",
                "typical_hours": "Typical: 10:00 AM – 6:00 PM (verify before visit)",
                "typical_duration": "1 hour",
                "fee_note": "Verify current ticket rate at gate",
            },
            {
                "name": "Padmapuram Botanical Gardens",
                "category": "Nature",
                "description": "Historic hillside orchards and shaded hanging cottages surrounded by cool mountain air.",
                "typical_hours": "Typical: 8:30 AM – 6:00 PM (verify before visit)",
                "typical_duration": "1.5 hours",
                "fee_note": "Ticketed entry; verify on site",
            },
        ],
        "hidden_gems": [
            {
                "name": "Chaparai (Dumbriguda) Stream Cascades",
                "why_special": "Smooth forest rock cascades framed by green hills — calm and misty in the early morning.",
                "best_time": "Morning before 10 AM",
            },
            {
                "name": "Madagada Viewpoint",
                "why_special": "Quiet sunrise ridge where low valley clouds drift beneath coffee-covered slopes.",
                "best_time": "5:45 AM – 7:00 AM",
            },
            {
                "name": "Galikonda Viewpoint",
                "why_special": "One of the highest panoramic stops along the ghat road overlooking terraced hills.",
                "best_time": "Morning or sunset",
            },
        ],
        "local_food": [
            {"dish": "Bamboo Chicken (Bongulo Chicken)", "spot_hint": "Local tribal roadside kitchens in Araku & Ananthagiri", "diet": "Non-Veg", "note": "Marinated chicken slow-roasted inside green bamboo over glowing wood embers."},
            {"dish": "Araku Organic Arabica Filter Coffee", "spot_hint": "Estate cafés & Tribal cooperative stalls", "diet": "Vegetarian", "note": "Aromatic single-origin mountain roast supporting local farmers."},
            {"dish": "Millet Ragi Sangati & Forest Honey", "spot_hint": "Village eateries & Friday tribal haat", "diet": "Vegetarian", "note": "Nutritious traditional hill staple rich in local flavor."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "APTDC Haritha Hill Resort standard rooms & village homestays", "area": "Araku Valley town", "note": "Check official APTDC portal for availability; no booking made."},
            {"tier": "Moderate", "style": "Coffee-estate cottages & valley eco-resorts", "area": "Ananthagiri or Padmapuram road", "note": "Verify seasonal rates directly with hosts."},
            {"tier": "Comfort", "style": "Scenic boutique hill retreats with valley views", "area": "Sunkarimetta / Ananthagiri ridge", "note": "Confirm availability directly; no booking made."},
        ],
        "transport": {
            "air": "Nearest major airport: Visakhapatnam Airport (VTZ), ~110–115 km away.",
            "rail": "Visakhapatnam–Kirandul Vistadome scenic train passes through tunnels & bridges (book early via IRCTC — not booked here).",
            "road": "Scenic ghat road via Ananthagiri (~3–3.5 hrs drive from Vizag, traffic & fog permitting).",
            "local": "Local autos, shared jeeps, and hired cabs for viewpoints and waterfalls.",
        },
        "cultural_activities": [
            "Evening Dhimsa community folk dance gathering (confirm local schedule)",
            "Coffee bean roasting & brewing walk with indigenous growers",
            "Shopping at the weekly tribal market (Santha) for wild honey and spices",
        ],
        "local_community": [
            {
                "type": "Local Farmers Cooperative",
                "name": "Araku Valley Tribal Coffee Growers",
                "description": "Smallholder indigenous families cultivating chemical-free shade-grown Arabica coffee and black pepper.",
                "why_worth_exploring": "Buying directly from cooperative stalls channels fairer income to mountain farming communities.",
                "location_hint": "Coffee Museum & estate stalls",
            },
            {
                "type": "Traditional Market",
                "name": "Weekly Tribal Haat (Santha)",
                "description": "Lively rural market where hill villagers trade turmeric, tamarind, millets, forest honey, and bamboo baskets.",
                "why_worth_exploring": "An authentic window into local ecology and small-scale rural livelihoods.",
                "location_hint": "Araku / Dumbriguda (check local weekly market day)",
            },
            {
                "type": "Cultural Performance",
                "name": "Dhimsa Folk Dance Collective",
                "description": "Traditional rhythmic circle dance celebrating harmony, harvest, and community spirit in the Eastern Ghats.",
                "why_worth_exploring": "Respectful patronage supports youth groups keeping Eastern Ghats oral traditions alive.",
                "location_hint": "Araku cultural centers & eco-resorts",
            },
        ],
        "seasonal_events": {
            1: "Araku Utsav / Chali Utsav winter tribal & coffee festival (typically Jan/Feb) — verify live dates from AP Tourism.",
            11: "Mist & coffee harvest season begins across Ananthagiri hills.",
            12: "Cool winter peak ideal for sunrise viewpoints and Vistadome rail journeys.",
        },
    },
    {
        "id": "tirupati",
        "name": "Tirupati",
        "region": "Andhra Pradesh",
        "country": "India",
        "lat": 13.6288,
        "lon": 79.4192,
        "aliases": ["tirumala", "తిరుపతి", "తిరుమల", "तिरुपति", "balaji"],
        "tagline": "Sacred Seven Hills, Dravidian temple architecture, and Srikalahasti Kalamkari art",
        "overview": {
            "en": "Home to the revered Sri Venkateswara Temple on Tirumala's Seven Hills, Tirupati pairs deep spiritual heritage with nearby waterfalls, forts, and world-famous Kalamkari hand-painting.",
            "hi": "तिरुमला की सात पहाड़ियों पर स्थित श्री वेंकटेश्वर मंदिर के लिए प्रसिद्ध तिरुपति, आध्यात्मिक परंपरा, जलप्रपात और कलमकारी हस्तकला का अनूठा संगम है।",
            "te": "తిరుమల సప్తగిరులపై కొలువైన శ్రీ వెంకటేశ్వర స్వామి సన్నిధితో పాటు, తిరుపతి చుట్టూ ఆధ్యాత్మిక క్షేత్రాలు, జలపాతాలు మరియు శ్రీకాళహస్తి కలంకారీ కళ విశేషంగా ఉంటాయి.",
        },
        "best_months": "September to February",
        "default_days": 2,
        "budget_per_person_per_day_inr": {"budget": 1400, "moderate": 3400, "comfort": 7500},
        "popular_attractions": [
            {
                "name": "Sri Venkateswara Temple (Tirumala)",
                "category": "Sacred Pilgrimage",
                "description": "One of the world's most visited hilltop shrines with intricate Dravidian gopurams and serene rituals.",
                "typical_hours": "Open throughout the day by official TTD darshan slot (verify live slots)",
                "typical_duration": "3–6 hours (varies by queue/slot)",
                "fee_note": "Book darshan only via official ttdevasthanams.ap.gov.in — Yuora does not book slots",
            },
            {
                "name": "Sri Padmavathi Ammavari Temple",
                "category": "Temple Heritage",
                "description": "Revered shrine in Tiruchanur dedicated to Goddess Padmavathi, traditionally visited with Tirumala.",
                "typical_hours": "Typical: early morning to evening (verify TTD timings)",
                "typical_duration": "1–2 hours",
                "fee_note": "Verify current darshan queues officially",
            },
            {
                "name": "Sri Kapila Theertham",
                "category": "Temple & Waterfall",
                "description": "Peaceful Shiva shrine at the foot of the Tirumala hills featuring a seasonal cliff waterfall.",
                "typical_hours": "Typical: 5:00 AM – 8:00 PM (verify before visit)",
                "typical_duration": "1 hour",
                "fee_note": "Free entry typically",
            },
            {
                "name": "Chandragiri Fort",
                "category": "Historic Fort",
                "description": "Eleventh-century Vijayanagara heritage fort with elegant Indo-Islamic palace pavilions.",
                "typical_hours": "Typical: 9:30 AM – 5:00 PM (verify before visit)",
                "typical_duration": "1.5–2 hours",
                "fee_note": "Ticketed entry; verify ASI rate",
            },
        ],
        "hidden_gems": [
            {
                "name": "Silathoranam (Natural Rock Arch)",
                "why_special": "Rare prehistoric geological rock arch near Tirumala surrounded by quiet wooded paths.",
                "best_time": "Morning",
            },
            {
                "name": "Talakona Waterfall Forest Trail",
                "why_special": "Tallest waterfall in Andhra Pradesh tucked inside lush Sri Venkateswara National Park.",
                "best_time": "Post-monsoon mornings",
            },
            {
                "name": "Srikalahasti Kalamkari Artisan Lanes",
                "why_special": "Master painters hand-draw mythological stories onto cloth using bamboo pens and natural vegetable dyes.",
                "best_time": "Daytime studio visit",
            },
        ],
        "local_food": [
            {"dish": "Tirupati Laddu (Srivari Prasadam)", "spot_hint": "Official TTD counters at Tirumala", "diet": "Vegetarian", "note": "GI-tagged cardamom-nut temple sweet treasured by pilgrims."},
            {"dish": "South Indian Banana-Leaf Meals", "spot_hint": "Traditional vegetarian messes in Tirupati town", "diet": "Vegetarian", "note": "Pulihora, sambar, avial, rasam, and crispy papadam."},
            {"dish": "Pesarattu & Ginger Chutney", "spot_hint": "Local morning tiffin centers", "diet": "Vegetarian", "note": "Savory green-gram dosa served crisp and warm."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "TTD official guest houses & pilgrim choultries", "area": "Tirumala / Tirupati", "note": "Book only via official TTD portal; live availability not connected."},
            {"tier": "Moderate", "style": "APTDC Haritha & family hotels", "area": "Alipiri Road or Tirupati town", "note": "Confirm availability directly; no bookings made."},
            {"tier": "Comfort", "style": "Full-service hillside resorts & contemporary hotels", "area": "Alipiri foothills & Renigunta corridor", "note": "Verify tariffs directly with the hotel."},
        ],
        "transport": {
            "air": "Tirupati International Airport (TIR) at Renigunta (~15 km from town).",
            "rail": "Tirupati Main (TPTY) & Renigunta Junction (RU) — major national rail links.",
            "road": "Well connected via NH716/NH40; frequent APSRTC electric buses run up Tirumala ghat road.",
            "local": "APSRTC pilgrim buses, autos, and registered taxis.",
        },
        "cultural_activities": [
            "Witness Srikalahasti bamboo-pen Kalamkari natural dyeing (~38 km east)",
            "Explore Chandragiri Fort's Vijayanagara museum & garden grounds",
            "Sunrise footpath walk (Alipiri or Srivari Mettu) if physically comfortable",
        ],
        "local_community": [
            {
                "type": "Handicraft Masters",
                "name": "Srikalahasti Kalamkari Studios",
                "description": "Artisans drawing intricate epics by hand with a bamboo kalam pen and dyes made from jaggery, iron, and pomegranate peel.",
                "why_worth_exploring": "Every piece takes weeks of patience — supporting family studios keeps an authentic GI-tagged heritage art thriving.",
                "location_hint": "Srikalahasti (~38 km from Tirupati)",
            },
            {
                "type": "Traditional Craft",
                "name": "Tiruchanur & Madhavamala Brass/Wood Carvers",
                "description": "Small workshops shaping traditional brass lamps, bells, and sacred wood carvings.",
                "why_worth_exploring": "Preserves traditional South Indian temple-craft skills passed between generations.",
                "location_hint": "Near Tirupati & Tiruchanur",
            },
            {
                "type": "Traditional Market",
                "name": "Gandhi Road Flower & Pilgrim Market",
                "description": "Fragrant morning market brimming with jasmine garlands, turmeric, kumkum, and handmade lamps.",
                "why_worth_exploring": "Directly supports local florists and small family stalls serving the town.",
                "location_hint": "Central Tirupati",
            },
        ],
        "seasonal_events": {
            9: "Annual Srivari Brahmotsavams (typically Sept/Oct depending on lunar calendar) — verify exact TTD dates.",
            12: "Vaikuntha Ekadasi winter festival (typically Dec/Jan) — verify official TTD schedule early.",
            1: "Ratha Saptami / Makar Sankranti celebrations — verify exact dates.",
        },
    },
    {
        "id": "visakhapatnam",
        "name": "Visakhapatnam",
        "region": "Andhra Pradesh",
        "country": "India",
        "lat": 17.6868,
        "lon": 83.2185,
        "aliases": ["vizag", "వైజాగ్", "విశాఖపట్నం", "विशाखापत्तनम", "rk beach", "kailasagiri"],
        "tagline": "Sweeping Bay of Bengal bays, hilltop sea views, Buddhist ruins, and coastal flavours",
        "overview": {
            "en": "Known as the Jewel of the East Coast, Visakhapatnam brings together golden beaches, Kailasagiri hill panoramas, ancient Buddhist monasteries, and warm coastal Andhra hospitality.",
            "hi": "पूर्वी तट का रत्न कहलाने वाला विशाखापत्तनम (वाइज़ैग) सुनहरे समुद्र तटों, कैलासगिरी की पहाड़ियों, प्राचीन बौद्ध स्थलों और तटीయ व्यंजनों का सुंदर संगम है।",
            "te": "తూర్పు తీర ముత్యమైన విశాఖపట్నం (వైజాగ్) అందమైన సముద్ర తీరాలు, కైలాసగిరి కొండలు, ప్రాచీన బౌద్ధ క్షేత్రాలు మరియు కోస్తా ఆంధ్ర రుచులకు ప్రసిద్ధి.",
        },
        "best_months": "October to March",
        "default_days": 3,
        "budget_per_person_per_day_inr": {"budget": 1600, "moderate": 3600, "comfort": 8200},
        "popular_attractions": [
            {
                "name": "Ramakrishna (RK) Beach & Submarine Museum",
                "category": "Coastline & Museum",
                "description": "Iconic seaside promenade alongside the INS Kurusura submarine converted into a walk-through museum.",
                "typical_hours": "Beach open daily; museum typically 2:00 PM – 8:30 PM (verify)",
                "typical_duration": "2 hours",
                "fee_note": "Beach free; verify museum ticket locally",
            },
            {
                "name": "Kailasagiri Hilltop Park",
                "category": "Viewpoint",
                "description": "Lush hilltop overlook offering sweeping views of the bay and city coastline, accessible by road or ropeway.",
                "typical_hours": "Typical: 10:00 AM – 8:00 PM (verify before visit)",
                "typical_duration": "1.5–2 hours",
                "fee_note": "Verify current entry & ropeway fee",
            },
            {
                "name": "Thotlakonda Buddhist Complex",
                "category": "Archaeology",
                "description": "Peaceful 2,000-year-old hilltop monastery ruins overlooking the sparkling Bay of Bengal.",
                "typical_hours": "Typical: 9:00 AM – 5:00 PM (verify before visit)",
                "typical_duration": "1–1.5 hours",
                "fee_note": "Verify current entry guidance",
            },
            {
                "name": "Rushikonda Beach",
                "category": "Beach",
                "description": "Scenic curved bay framed by coastal hills, popular for morning strolls and ocean breezes.",
                "typical_hours": "Open daytime (follow lifeguard flags)",
                "typical_duration": "2 hours",
                "fee_note": "Public shoreline; water sports priced by local operators",
            },
        ],
        "hidden_gems": [
            {
                "name": "Bavikonda & Yarada Beach Cove",
                "why_special": "Sheltered hill-backed beach and tranquil Buddhist hilltop cisterns far quieter than central beaches.",
                "best_time": "Morning or golden hour",
            },
            {
                "name": "Bheemili (Bheemunipatnam) Heritage Promenade",
                "why_special": "Breezy coastal town with 17th-century Dutch cemetery remnants, red cliffs, and serene lighthouse views.",
                "best_time": "Late afternoon",
            },
            {
                "name": "Erra Matti Dibbalu (Red Sand Dunes)",
                "why_special": "Rare coastal red-earth geological formations sculpted by wind and monsoon rains.",
                "best_time": "Sunrise",
            },
        ],
        "local_food": [
            {"dish": "Coastal Andhra Seafood & Royyala Vepudu", "spot_hint": "Beach Road & coastal family kitchens", "diet": "Non-Veg", "note": "Spicy coastal prawns and fresh local catch cooked with curry leaves."},
            {"dish": "Muri Mixture", "spot_hint": "Evening stalls along RK Beach promenade", "diet": "Vegetarian", "note": "Zesty puffed-rice street snack tossed with tomato, lime, peanuts, and spices."},
            {"dish": "Bamboo Biryani & Pootharekulu", "spot_hint": "Regional sweet shops & local restaurants", "diet": "Veg / Non-Veg", "note": "Paper-thin rice-starch sweets filled with jaggery and ghee."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "City guesthouses & APTDC Haritha Rushikonda rooms", "area": "MVP Colony or near Railway Station", "note": "Check availability directly; no bookings made."},
            {"tier": "Moderate", "style": "Sea-facing boutique hotels", "area": "Beach Road / Lawsons Bay", "note": "Verify live rates and sea-view options directly."},
            {"tier": "Comfort", "style": "Upscale beachfront resorts", "area": "Rushikonda or Bheemili coast", "note": "Confirm current tariffs & policies directly."},
        ],
        "transport": {
            "air": "Visakhapatnam International Airport (VTZ) — ~12 km from city center.",
            "rail": "Visakhapatnam Junction (VSKP) — key East Coast Railway hub.",
            "road": "NH16 coastal highway linking Kolkata, Bhubaneswar, Vijayawada, and Chennai.",
            "local": "APSRTC city buses, autos, and app-based cabs along Beach Road.",
        },
        "cultural_activities": [
            "Day trip to Etikoppaka lacquer toy-making village (~65 km)",
            "Explore Simhachalam temple's Kalinga-Dravidian stone carvings",
            "Morning coastal heritage walk through Bheemili's old port lanes",
        ],
        "local_community": [
            {
                "type": "Handicraft Village",
                "name": "Etikoppaka Wooden Toy Artisans",
                "description": "GI-tagged turned-wood lacquer toys colored solely with natural plant, seed, and leaf dyes.",
                "why_worth_exploring": "Safe, eco-friendly heirlooms that directly support master woodworkers keeping a 400-year craft alive.",
                "location_hint": "Etikoppaka village (~65 km SW of Vizag)",
            },
            {
                "type": "Small Business",
                "name": "Fishing Harbour Artisan Community",
                "description": "Early-morning coastal livelihood hub with traditional wooden craft boats and small local fishmongers.",
                "why_worth_exploring": "Offers respectful insight into the city's maritime heritage and working coastal families.",
                "location_hint": "Visakhapatnam Fishing Harbour",
            },
            {
                "type": "Traditional Market",
                "name": "Poorna Market & Jagadamba Heritage Lanes",
                "description": "Old bustling neighborhood market selling spices, brass items, handloom cottons, and coastal produce.",
                "why_worth_exploring": "Supports independent local merchants rather than chain stores.",
                "location_hint": "Old Town / Jagadamba Junction",
            },
        ],
        "seasonal_events": {
            1: "Visakha Utsav cultural & beach festival (typically Jan/Feb) — verify live AP Tourism announcements.",
            10: "Pleasant post-monsoon coastal evenings and temple festivities.",
            12: "Peak beach season and winter outdoor concerts along Beach Road.",
        },
    },
    {
        "id": "varanasi",
        "name": "Varanasi",
        "region": "Uttar Pradesh",
        "country": "India",
        "lat": 25.3176,
        "lon": 82.9739,
        "aliases": ["kashi", "banaras", "benares", "वाराणसी", "काशी", "बनारस", "వారణాసి", "కాశీ"],
        "tagline": "Dawn river ghats, timeless silk looms, classical music alleys, and sacred lamps",
        "overview": {
            "en": "One of the world's oldest living cities, Varanasi unfolds along the sacred Ganga with meditative sunrise boat rides, labyrinthine silk-weaving lanes, and soulful evening aarti.",
            "hi": "विश्व के सबसे प्राचीन जीवंत नगरों में से एक वाराणसी (काशी), सुबह की नौका विहार, शाम की गंगा आरती और विश्व-प्रसिद्ध बनारसी रेशमी बुनाई के लिए प्रसिद्ध है।",
            "te": "ప్రపంచంలోని పురాతన సజీవ నగరాలలో ఒకటైన వారణాసి (కాశీ), గంగా నది ఘాట్లపై సూర్యోదయ పడవ ప్రయాణం, సాయంత్రం హారతి మరియు బనారసీ పట్టు నేతకు ప్రసిద్ధి.",
        },
        "best_months": "October to March",
        "default_days": 3,
        "budget_per_person_per_day_inr": {"budget": 1400, "moderate": 3400, "comfort": 8500},
        "popular_attractions": [
            {
                "name": "Dashashwamedh Ghat & Evening Ganga Aarti",
                "category": "Sacred Ritual",
                "description": "Atmospheric twilight lamp ceremony with conch shells, bells, and chanting on the riverfront.",
                "typical_hours": "Ghat open all day; evening aarti near dusk (verify seasonal time)",
                "typical_duration": "1.5 hours",
                "fee_note": "Free on the steps; boat viewing negotiated locally",
            },
            {
                "name": "Kashi Vishwanath Corridor & Temple",
                "category": "Sacred Pilgrimage",
                "description": "Historic Shiva shrine connected directly to the Ganga via a spacious pedestrian corridor.",
                "typical_hours": "Typical: early morning to late evening (verify official rules)",
                "typical_duration": "1.5–2.5 hours",
                "fee_note": "Follow official security rules; lockers available",
            },
            {
                "name": "Sarnath Buddhist Park",
                "category": "Heritage & Peace",
                "description": "Tranquil deer park and Dhamek Stupa where Buddha delivered his first sermon.",
                "typical_hours": "Typical: sunrise to sunset (museum hours vary)",
                "typical_duration": "2 hours",
                "fee_note": "Verify current ASI & museum fees",
            },
        ],
        "hidden_gems": [
            {
                "name": "Assi Ghat Dawn Subah-e-Banaras",
                "why_special": "Calmer southern ghat hosting sunrise classical ragas, yoga, and peaceful chai before crowds wake.",
                "best_time": "5:30 AM – 7:00 AM",
            },
            {
                "name": "Madanpura Silk-Weaving Lanes",
                "why_special": "Hear the rhythmic click of wooden handlooms inside centuries-old family workshops.",
                "best_time": "Late morning",
            },
            {
                "name": "Bharat Kala Bhavan Museum",
                "why_special": "Hidden gem of miniature paintings, textiles, and sculptures inside the leafy BHU campus.",
                "best_time": "Afternoon",
            },
        ],
        "local_food": [
            {"dish": "Kachori Sabzi & Hot Jalebi", "spot_hint": "Old lanes near Godowlia & Chowk", "diet": "Vegetarian", "note": "Classic hearty morning breakfast cooked fresh in brass cauldrons."},
            {"dish": "Malaiyyo (Winter Only)", "spot_hint": "Old City Chowk morning stalls (Nov–Feb)", "diet": "Vegetarian", "note": "Cloud-light saffron-cardamom milk foam whipped in cool morning dew."},
            {"dish": "Banarasi Tamatar Chaat & Lassi", "spot_hint": "Traditional earthen-cup lassi shops", "diet": "Vegetarian", "note": "Tangy-spiced warm tomato chaat followed by thick kulhad lassi."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "Riverside guesthouses & cozy heritage homestays", "area": "Assi Ghat or Shivala", "note": "Verify availability directly; no booking made."},
            {"tier": "Moderate", "style": "Restored courtyard havelis", "area": "Near Assi or Dasaswamedh lanes", "note": "Confirm stair/walking access before booking."},
            {"tier": "Comfort", "style": "Historic riverfront palace & garden hotels", "area": "Nadesar / Cantonment or Chet Singh Ghat", "note": "No live prices quoted here; verify directly."},
        ],
        "transport": {
            "air": "Lal Bahadur Shastri Airport (VNS) — ~25 km from the city.",
            "rail": "Varanasi Junction (BSB), Banaras (BSBS), and Pt. DD Upadhyaya Junction (DDU).",
            "road": "Highway links to Prayagraj, Lucknow, and Gaya; Old City core is largely pedestrian.",
            "local": "Cycle-rickshaws, e-rickshaws, walking, and licensed wooden rowboats on the Ganga.",
        },
        "cultural_activities": [
            "Silent sunrise rowboat ride from Assi to Manikarnika",
            "Live Hindustani classical sitar or tabla baithak hosted by local musicians",
            "Meet handloom weavers crafting real zari Banarasi silk",
        ],
        "local_community": [
            {
                "type": "Traditional Weavers",
                "name": "Madanpura & Sarai Mohana Handloom Guilds",
                "description": "Independent master weavers creating hand-brocaded Banarasi silk sarees and stoles on wooden pit looms.",
                "why_worth_exploring": "Buying directly from weaver cooperatives protects authentic handloom livelihoods from power-loom imitations.",
                "location_hint": "Madanpura & Peeli Kothi lanes",
            },
            {
                "type": "Local Artists",
                "name": "Banarasi Classical Music Baithaks",
                "description": "Intimate neighborhood homes where generations of vocalists, sitarists, and tabla players share evening recitals.",
                "why_worth_exploring": "Directly supports living heritage artists of the Banaras gharana.",
                "location_hint": "Kabir Chaura & Assi Ghat",
            },
            {
                "type": "Handicraft",
                "name": "Khojwan Wooden Lacquerware Makers",
                "description": "Small workshops carving colorful miniature wooden toys and decorative pieces.",
                "why_worth_exploring": "Helps preserve a delicate GI-recognized urban craft cluster.",
                "location_hint": "Khojwan & Kashipura",
            },
        ],
        "seasonal_events": {
            11: "Dev Deepawali — tens of thousands of clay lamps illuminate every ghat (typically Nov full moon) — verify exact date.",
            2: "Maha Shivratri celebrations across historic shrines — verify lunar calendar dates.",
            3: "Holi & cultural music gatherings along the ghats — verify live dates.",
        },
    },
    {
        "id": "hampi",
        "name": "Hampi",
        "region": "Karnataka",
        "country": "India",
        "lat": 15.3350,
        "lon": 76.4600,
        "aliases": ["vijayanagara", "హంపి", "हम्पी", "hospet"],
        "tagline": "Boulder-strewn golden ruins, sculpted stone chariots, and quiet river coracles",
        "overview": {
            "en": "Set amidst surreal golden granite boulders and banana groves along the Tungabhadra River, UNESCO-listed Hampi holds the hauntingly beautiful remains of the 14th-century Vijayanagara Empire.",
            "hi": "तुंगभद्रा नदी और विशाल सुनहरे पत्थरों के बीच बसा यूनेस्को विश्व धरोहर स्थल हम्पी, विजयनगर साम्राज्य के अद्भुत मंदिरों और शांत वातावरण के लिए जाना जाता है।",
            "te": "తుంగభద్ర నది తీరాన విస్తరించిన బంగారు కొండరాళ్ల మధ్య ఉన్న యునెస్కో వారసత్వ క్షేత్రం హంపి, విజయనగర సామ్రాజ్య శిల్పకళా వైభవానికి నిదర్శనం.",
        },
        "best_months": "October to February",
        "default_days": 3,
        "budget_per_person_per_day_inr": {"budget": 1300, "moderate": 3000, "comfort": 7200},
        "popular_attractions": [
            {
                "name": "Vittala Temple & Stone Chariot",
                "category": "UNESCO Heritage",
                "description": "Iconic sculpted granite chariot and famous resonant musical pillars surrounded by sunlit stone courts.",
                "typical_hours": "Typical: 8:30 AM – 5:30 PM (verify before visit)",
                "typical_duration": "2 hours",
                "fee_note": "ASI ticketed monument; verify current fee",
            },
            {
                "name": "Virupaksha Temple",
                "category": "Living Temple",
                "description": "Centuries-old active temple anchored by a soaring riverside gopuram and bustling bazaar street.",
                "typical_hours": "Typical: 6:00 AM – 1:00 PM, 5:00 PM – 9:00 PM (verify)",
                "typical_duration": "1–1.5 hours",
                "fee_note": "Verify camera/entry notes at gate",
            },
            {
                "name": "Lotus Mahal & Elephant Stables",
                "category": "Royal Enclosure",
                "description": "Graceful arched Indo-Islamic pavilion and domed royal stables set in calm green lawns.",
                "typical_hours": "Typical: 8:30 AM – 5:30 PM (verify before visit)",
                "typical_duration": "1.5 hours",
                "fee_note": "Included with combined ASI monument pass typically",
            },
        ],
        "hidden_gems": [
            {
                "name": "Matanga Hill Sunrise",
                "why_special": "360-degree golden dawn panorama over ruins, palms, and misty boulders.",
                "best_time": "5:45 AM – 7:00 AM",
            },
            {
                "name": "Sanapur Lake & Anegundi Village",
                "why_special": "Timeless rural lanes, traditional thatched homes, and peaceful water across the river.",
                "best_time": "Late afternoon",
            },
        ],
        "local_food": [
            {"dish": "North Karnataka Jolada Rotti Thali", "spot_hint": "Local family eateries in Hampi Bazaar & Hospet", "diet": "Vegetarian", "note": "Sorghum flatbread with peanut chutney, brinjal curry, and warm dal."},
            {"dish": "Banana-Leaf South Indian Breakfast", "spot_hint": "Small morning cafés near Virupaksha", "diet": "Vegetarian", "note": "Fresh idli, vada, and filter coffee before sunrise walks."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "Cozy village homestays & guesthouses", "area": "Hampi Bazaar or Anegundi", "note": "Verify live availability; no bookings made."},
            {"tier": "Moderate", "style": "Eco-lodges amidst boulder gardens", "area": "Kamalapura or across the river", "note": "Confirm dates directly with hosts."},
            {"tier": "Comfort", "style": "Heritage-inspired luxury retreats", "area": "Kamalapura corridor", "note": "Verify tariffs directly; no rates quoted."},
        ],
        "transport": {
            "air": "Jindal Vijaynagar Airport (VDY) ~35 km or Hubballi (HBX) ~165 km.",
            "rail": "Hosapete Junction (HPT) — ~13 km away with overnight trains from Hyderabad & Bengaluru.",
            "road": "Well linked by overnight buses and highways from Bengaluru, Hyderabad, and Goa.",
            "local": "Bicycles, mopeds (verify license rules), autos, and traditional river coracles when river level permits.",
        },
        "cultural_activities": [
            "Guided architectural walk through the Royal Enclosure",
            "Banana-fiber craft & natural-dye weaving visit in Anegundi",
            "Peaceful sunrise sketching or photography atop Hemakuta Hill",
        ],
        "local_community": [
            {
                "type": "Women's Craft Collective",
                "name": "Anegundi Banana-Fiber Craft Studios",
                "description": "Local women artisans weaving bags, mats, and baskets from sustainably harvested banana stems.",
                "why_worth_exploring": "Turns agricultural waste into livelihood income while preserving rural handcraft skills.",
                "location_hint": "Anegundi village (across Tungabhadra)",
            },
            {
                "type": "Local Artisans",
                "name": "Tungabhadra Coracle Boatmen",
                "description": "Traditional round bamboo-and-hide river boat operators navigating calm river stretches.",
                "why_worth_exploring": "Supports historic river communities whose families have ferried pilgrims for generations.",
                "location_hint": "Near Virupaksha & Sanapur",
            },
        ],
        "seasonal_events": {
            1: "Hampi Utsav cultural celebration (dates vary annually by Karnataka Tourism) — verify live schedule.",
            11: "Cool winter hiking, rock-climbing & heritage season begins.",
        },
    },
    {
        "id": "kochi",
        "name": "Kochi & Alleppey",
        "region": "Kerala",
        "country": "India",
        "lat": 9.9312,
        "lon": 76.2673,
        "aliases": ["cochin", "fort kochi", "kerala", "alleppey", "alappuzha", "कोच्चि", "केरल", "కొచ్చి", "కేరళ"],
        "tagline": "Chinese fishing nets, spice warehouses, Kathakali theatre, and tranquil backwaters",
        "overview": {
            "en": "Fort Kochi's leafy lanes carry echoes of global spice routes alongside contemporary art cafés, while nearby Alleppey unfolds into glassy palm-fringed backwaters and village canoe trails.",
            "hi": "कोच्चि के शांत मसाला बाज़ार, कला कैफ़े और कथकली नृत्य के साथ पास के अलेप्पी के हरे-भरे बैकवाटर्स एक बेहद सुकून भरा अनुभव देते हैं।",
            "te": "కొచ్చిలోని సుగంధ ద్రవ్యాల వీధులు, కళా కెఫేలు, కథకళి నాట్యం మరియు అలెప్పీ ప్రశాంతమైన బ్యాక్‌వాటర్స్ మనసుకు ఎంతో ఆహ్లాదాన్ని ఇస్తాయి.",
        },
        "best_months": "October to March",
        "default_days": 3,
        "budget_per_person_per_day_inr": {"budget": 1800, "moderate": 4200, "comfort": 9800},
        "popular_attractions": [
            {
                "name": "Fort Kochi Chinese Fishing Nets & Promenade",
                "category": "Heritage Coastline",
                "description": "Iconic cantilevered timber nets operating along the harbor edge, glowing warmly at sunset.",
                "typical_hours": "Open throughout the day",
                "typical_duration": "1–1.5 hours",
                "fee_note": "Free to walk; tip respectfully if photographing demonstrations",
            },
            {
                "name": "Mattancherry Palace & Jew Town Spice Lanes",
                "category": "Heritage & Culture",
                "description": "Murals depicting epics paired with historic warehouses fragrant with cardamom and pepper.",
                "typical_hours": "Typical: 10:00 AM – 5:00 PM; check weekly closing days",
                "typical_duration": "2 hours",
                "fee_note": "Modest entry fee; verify on site",
            },
            {
                "name": "Alleppey Village Backwater Canoe Cruise",
                "category": "Nature & Culture",
                "description": "Gentle wooden country-boat glide through narrow palm-lined canals past village life.",
                "typical_hours": "Best sunrise or late afternoon (verify local operators)",
                "typical_duration": "2–3 hours",
                "fee_note": "Book directly with licensed local boat cooperatives; no booking made here",
            },
        ],
        "hidden_gems": [
            {
                "name": "Kumbalangi Model Fishing Village",
                "why_special": "Calm island community practicing sustainable crab farming, coir making, and serene twilight kayaking.",
                "best_time": "Late afternoon",
            },
            {
                "name": "Kadamakkudy Islands",
                "why_special": "Cluster of sleepy backwater islands just north of Kochi with misty birdlife and Toddy-shop food.",
                "best_time": "Sunrise",
            },
        ],
        "local_food": [
            {"dish": "Appam & Coconut Vegetable/Chicken Stew", "spot_hint": "Fort Kochi family kitchens & cafés", "diet": "Veg / Non-Veg", "note": "Lacy fermented rice hoppers soaked in gently spiced coconut milk."},
            {"dish": "Kerala Sadhya on Banana Leaf", "spot_hint": "Traditional vegetarian homes & eateries", "diet": "Vegetarian", "note": "Vibrant feast of avial, thoran, pachadi, sambar, and warm payasam."},
            {"dish": "Karimeen Pollichathu", "spot_hint": "Backwater family shacks in Alleppey/Kumbalangi", "diet": "Non-Veg", "note": "Pearl-spot fish marinated in coastal masala and grilled inside a banana leaf."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "Friendly heritage homestays", "area": "Fort Kochi or Alleppey canal side", "note": "Confirm availability directly; no booking made."},
            {"tier": "Moderate", "style": "Restored colonial courtyard boutiques", "area": "Fort Kochi / Princess Street", "note": "Verify current seasonal tariffs directly."},
            {"tier": "Comfort", "style": "Harbor-front heritage hotels & serene backwater villas", "area": "Willingdon Island / Kumarakom / Alleppey", "note": "No live rates quoted here."},
        ],
        "transport": {
            "air": "Cochin International Airport (COK) — ~35–40 km from Fort Kochi.",
            "rail": "Ernakulam Junction (ERS) & Alappuzha (ALLP).",
            "road": "Well linked along NH66 coastal highway across Kerala.",
            "local": "Kochi Water Metro (electric ferries!), public harbor ferries, autos, and bicycles in Fort Kochi.",
        },
        "cultural_activities": [
            "Evening Kathakali classical dance-drama with live makeup preview",
            "Kalaripayattu traditional martial arts demonstration",
            "Hands-on Kerala home-cooking class using garden spices",
        ],
        "local_community": [
            {
                "type": "Local Cooperative",
                "name": "Coir & Coconut-Fiber Artisans (Alleppey)",
                "description": "Village women twisting natural golden coconut husk fibers into sturdy eco-friendly ropes and mats.",
                "why_worth_exploring": "Directly supports Kerala's coastal rural craft heritage using zero-plastic natural materials.",
                "location_hint": "Alappuzha rural canals",
            },
            {
                "type": "Small Business",
                "name": "Mattancherry Spice Traders & Antique Lanes",
                "description": "Family-run spice godowns grading Malabar black pepper, nutmeg, cloves, and green cardamom.",
                "why_worth_exploring": "Connects travellers with real spice heritage and small independent merchants.",
                "location_hint": "Jew Town, Mattancherry",
            },
            {
                "type": "Cultural Artists",
                "name": "Local Kathakali & Kalaripayattu Ensembles",
                "description": "Dedicated stage artists spending years mastering classical facial mudras, percussion, and movement.",
                "why_worth_exploring": "Your ticket directly sustains small independent performing-arts schools.",
                "location_hint": "Fort Kochi cultural centers",
            },
        ],
        "seasonal_events": {
            8: "Onam harvest festival & snake-boat races (Aug–Sept) — verify exact annual dates.",
            12: "Cochin Carnival & winter art biennale season (when held) — check official Kochi calendars.",
        },
    },
    {
        "id": "goa",
        "name": "Goa",
        "region": "Goa",
        "country": "India",
        "lat": 15.4909,
        "lon": 73.8278,
        "aliases": ["panaji", "panjim", "गोवा", "గోవా", "fontainhas"],
        "tagline": "Pastel Latin-quarter lanes, serene coastal coves, feni heritage, and Konkani artistry",
        "overview": {
            "en": "Beyond lively shorelines, Goa reveals pastel-painted Portuguese-Konkani neighborhoods in Fontainhas, quiet spice plantations, historic churches, and warm village bakeries.",
            "hi": "खूबसूरत समुद्र तटों के अलावा गोवा अपने रंगीन फ़ोंटेन्हास इलाक़े, शांत मसाला बागानों, ऐतिहासिक चर्चों और स्थानीय बेकरियों के लिए भी ख़ास है।",
            "te": "అందమైన బీచ్‌లతో పాటు గోవా తన రంగురంగుల ఫాంటైన్హాస్ వీధులు, సుగంధ ద్రవ్యాల తోటలు, చారిత్రక చర్చిలు మరియు స్థానిక సంస్కృతికి ప్రసిద్ధి.",
        },
        "best_months": "November to February",
        "default_days": 3,
        "budget_per_person_per_day_inr": {"budget": 2000, "moderate": 4800, "comfort": 11000},
        "popular_attractions": [
            {
                "name": "Fontainhas Latin Quarter (Panaji)",
                "category": "Heritage Walk",
                "description": "Colorful mustard, indigo, and terracotta-tiled heritage lane lined with small art galleries and cafés.",
                "typical_hours": "Open daily (quietest in early morning)",
                "typical_duration": "1.5 hours",
                "fee_note": "Free to walk — please respect residents' privacy",
            },
            {
                "name": "Old Goa Churches (Basilica of Bom Jesus)",
                "category": "UNESCO Heritage",
                "description": "Monumental 16th-century laterite churches framed by tranquil palm lawns.",
                "typical_hours": "Typical: 9:00 AM – 6:30 PM (verify Sunday service times)",
                "typical_duration": "2 hours",
                "fee_note": "Free entry typically",
            },
            {
                "name": "Agonda or Palolem Coastal Cove",
                "category": "Relaxed Beach",
                "description": "Crescent-shaped southern beaches backed by coconut palms and gentle sunset waters.",
                "typical_hours": "Public shoreline",
                "typical_duration": "Half day",
                "fee_note": "Shack prices vary; no live rates quoted",
            },
        ],
        "hidden_gems": [
            {
                "name": "Divar Island Ferry & Village Lanes",
                "why_special": "Sleepy green island reached by a free public ferry — whitewashed chapels, paddy fields, and zero rush.",
                "best_time": "Morning",
            },
            {
                "name": "Chorla Ghat Forest Overlooks",
                "why_special": "Misty Western Ghats biodiversity corridor bursting with streams and quiet views.",
                "best_time": "Morning",
            },
        ],
        "local_food": [
            {"dish": "Goan Poi Bread & Ross Omelette / Bhaji", "spot_hint": "Village poder (baker) & local morning stalls", "diet": "Veg / Non-Veg", "note": "Wood-fired hollow wheat bread baked fresh before dawn."},
            {"dish": "Goan Fish Curry & Kokum Sol Kadhi", "spot_hint": "Family-run Konkani eateries", "diet": "Non-Veg / Veg curry", "note": "Tangy coconut-kokum coastal curry paired with steamed red rice."},
            {"dish": "Bebinca", "spot_hint": "Heritage Panaji bakeries", "diet": "Vegetarian", "note": "Layered coconut-egg-jaggery festive dessert."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "Cozy guesthouses & boutique hostels", "area": "Anjuna outskirts, Panaji, or Palolem", "note": "Confirm availability directly; no booking made."},
            {"tier": "Moderate", "style": "Heritage Portuguese bungalows & eco-huts", "area": "Assagao, Fontainhas, or Agonda", "note": "Rates swing heavily by season — verify live."},
            {"tier": "Comfort", "style": "Boutique coastal resorts & quiet hill villas", "area": "South Goa (Cavelossim/Agonda) or Siolim", "note": "No live rates quoted here."},
        ],
        "transport": {
            "air": "Dabolim Airport (GOI) & Manohar International Airport, Mopa (GOX).",
            "rail": "Madgaon (MAO), Thivim (THVM), and Karmali (KRMI).",
            "road": "NH66 scenic highway linking Mumbai, Pune, and Karwar.",
            "local": "Registered taxis, public buses, ferries across river islands, and licensed scooter rentals (helmet & license mandatory).",
        },
        "cultural_activities": [
            "Azulejos hand-painted ceramic tile workshop in Panaji",
            "Organic spice plantation walk & traditional Konkani lunch",
            "Pottery wheel morning with Bicholim/Mapusa artisans",
        ],
        "local_community": [
            {
                "type": "Local Craft",
                "name": "Velha Goa Azulejos Ceramic Studios",
                "description": "Artists hand-painting cobalt-and-ochre glazed ceramic tiles and house nameplates.",
                "why_worth_exploring": "Sustains independent visual artists and traditional kiln craftsmanship.",
                "location_hint": "Panaji / Fontainhas",
            },
            {
                "type": "Traditional Market",
                "name": "Mapusa Friday Market",
                "description": "Vibrant weekly market where rural vendors bring handmade clay pots, spices, kokum, and woven baskets.",
                "why_worth_exploring": "Directly supports small farmers, bakers, and home-based Goan makers.",
                "location_hint": "Mapusa town (Fridays)",
            },
        ],
        "seasonal_events": {
            2: "Goa Carnival colorful heritage parade (typically Feb) — verify exact annual dates.",
            3: "Shigmo spring folk festival across Goan towns — confirm live dates.",
            12: "Peak festive winter & heritage church celebrations — verify travel/stay early.",
        },
    },
    {
        "id": "kyoto",
        "name": "Kyoto",
        "region": "Kansai",
        "country": "Japan",
        "lat": 35.0116,
        "lon": 135.7681,
        "aliases": ["क्योतो", "క్యోటో", "arashiyama", "gion"],
        "tagline": "Moss temple gardens, wooden machiya teahouses, artisan ceramics, and seasonal calm",
        "overview": {
            "en": "Japan's cultural heart, Kyoto preserves wooden teahouses, serene cedar shrines, centuries-old Nishijin silk weaving, and thoughtful seasonal hospitality.",
            "hi": "जापान की सांस्कृतिक राजधानी क्योतो अपने शांत मंदिरों, बांस के जंगलों, पारंपरिक चायघरों और उत्कृष्ट हस्तशिल्प के लिए विश्व प्रसिद्ध है।",
            "te": "జపాన్ సాంస్కృతిక రాజధాని క్యోటో తన ప్రశాంతమైన దేవాలయాలు, వెదురు తోటలు, టీ హౌసులు మరియు సంప్రదాయ కళలకు ప్రసిద్ధి.",
        },
        "best_months": "March–May & October–November",
        "default_days": 4,
        "budget_per_person_per_day_inr": {"budget": 6500, "moderate": 13500, "comfort": 28000},
        "popular_attractions": [
            {
                "name": "Fushimi Inari Taisha",
                "category": "Shrine Trail",
                "description": "Thousands of vermilion torii gates winding up peaceful forested Mount Inari.",
                "typical_hours": "Grounds open daily (early dawn is serene)",
                "typical_duration": "2 hours",
                "fee_note": "Free entry typically",
            },
            {
                "name": "Kiyomizu-dera & Higashiyama Lanes",
                "category": "Temple & Historic District",
                "description": "Iconic wooden hillside terrace above preserved merchant lanes and potteries.",
                "typical_hours": "Typical: 6:00 AM – 6:00 PM (verify seasonal hours)",
                "typical_duration": "2.5 hours",
                "fee_note": "Modest entry fee; verify on official site",
            },
            {
                "name": "Arashiyama Bamboo Grove",
                "category": "Nature",
                "description": "Towering green bamboo path beside historic Tenryu-ji gardens and the Katsura River.",
                "typical_hours": "Open daily (arrive before 8 AM for calm)",
                "typical_duration": "2 hours",
                "fee_note": "Grove free; temple gardens ticketed",
            },
        ],
        "hidden_gems": [
            {
                "name": "Ohara Rural Mountain Village",
                "why_special": "Mossy cedar shrines, pickled-vegetable farms, and quiet mountain streams north of the city.",
                "best_time": "Morning",
            },
            {
                "name": "Philosopher's Path Side Alleys",
                "why_special": "Tiny family potteries and independent matcha cafés tucked one street off the canal.",
                "best_time": "Late afternoon",
            },
        ],
        "local_food": [
            {"dish": "Obanzai Seasonal Home Dishes", "spot_hint": "Small counter restaurants near Nishiki side lanes", "diet": "Vegetarian options", "note": "Kyoto's comforting everyday vegetable dishes cooked simply with local produce."},
            {"dish": "Matcha & Wagashi Sweets", "spot_hint": "Traditional Uji & Higashiyama teahouses", "diet": "Vegetarian", "note": "Stone-ground green tea balanced by delicate seasonal bean-paste sweets."},
            {"dish": "Hand-Pulled Soba Noodles", "spot_hint": "Quiet neighborhood soba shops", "diet": "Vegetarian options", "note": "Served chilled in summer or in warm broth in winter."},
        ],
        "accommodations": [
            {"tier": "Budget", "style": "Machiya guesthouses & compact business inns", "area": "Near Kyoto Station or Gojo", "note": "Check availability directly; no bookings made."},
            {"tier": "Moderate", "style": "Design townhouse hotels & modern ryokans", "area": "Nakagyo or Higashiyama edge", "note": "Verify seasonal peak dates early."},
            {"tier": "Comfort", "style": "Traditional luxury ryokan with garden baths", "area": "Higashiyama or Arashiyama", "note": "Confirm availability & dietary notes directly."},
        ],
        "transport": {
            "air": "Kansai International Airport (KIX) — ~75 min via Haruka Express train.",
            "rail": "Kyoto Station connects directly via Shinkansen to Tokyo, Osaka, and Nara.",
            "road": "Well served by regional buses; city driving is discouraged during peak seasons.",
            "local": "Subway, IC-card city buses, walking, and bicycle rentals along the Kamogawa River.",
        },
        "cultural_activities": [
            "Intimate tea ceremony lesson in a family-run machiya",
            "Kiyomizu-yaki ceramic glazing workshop with local potters",
            "Furoshiki cloth-wrapping & Nishijin silk loom viewing",
        ],
        "local_community": [
            {
                "type": "Artisan Guild",
                "name": "Nishijin Textile District",
                "description": "Family weaving studios producing intricate silk obi and hand-dyed fabrics on wooden looms.",
                "why_worth_exploring": "Direct visits help sustain centuries-old neighborhood artisans facing rising costs.",
                "location_hint": "Kamigyo Ward",
            },
            {
                "type": "Traditional Market",
                "name": "Teramachi & Independent Craft Lanes",
                "description": "Small shops offering handmade brushes, washi paper, incense, and kitchen knives.",
                "why_worth_exploring": "Connects travellers with multi-generational craft businesses.",
                "location_hint": "Central Kyoto",
            },
        ],
        "seasonal_events": {
            4: "Cherry blossom (Sakura) season & spring dances — verify exact annual bloom & schedules.",
            7: "Gion Matsuri traditional float festival — confirm live parade dates.",
            11: "Autumn maple foliage illuminations at historic temples — verify exact hours.",
        },
    },
]


def find_curated_destination(text: str) -> dict | None:
    """Match a destination name or alias inside free text (EN/HI/TE)."""
    if not text:
        return None
    low = text.lower().strip()
    # Exact/substring match prioritizing longer tokens to prevent accidental partial hits
    best = None
    best_len = 0
    for d in CURATED_DESTINATIONS:
        keys = [d["name"], d["id"]] + d.get("aliases", [])
        for k in keys:
            kl = k.lower().strip()
            if len(kl) >= 3 and kl in low and len(kl) > best_len:
                best = d
                best_len = len(kl)
    return best


def get_destination_by_id(dest_id: str) -> dict | None:
    if not dest_id:
        return None
    low = dest_id.strip().lower()
    for d in CURATED_DESTINATIONS:
        if d["id"] == low or d["name"].lower() == low:
            return d
    return None


def list_destination_cards() -> list[dict]:
    return [
        {
            "id": d["id"],
            "name": d["name"],
            "region": d["region"],
            "country": d["country"],
            "tagline": d["tagline"],
            "best_months": d["best_months"],
            "lat": d["lat"],
            "lon": d["lon"],
            "hidden_gem_count": len(d.get("hidden_gems", [])),
            "artisan_count": len(d.get("local_community", [])),
        }
        for d in CURATED_DESTINATIONS
    ]
