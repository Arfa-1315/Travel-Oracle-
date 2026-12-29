"""Yuora — Intelligent Multilingual Travel Guide Brain (EN / HI / TE).

Key design guarantees:
1. Exact opening greeting required for Travel Oracle — Yuora.
2. Natural 7-slot collection asked ONE question at a time.
3. Detects English, Hindi, and Telugu (script + romanized cues) and supports
   instant language switching mid-conversation.
4. Builds complete, grounded day-wise itineraries with hidden gems, local food,
   stays, transport, cultural activities, artisan support, and transparent
   expense estimates.
5. Strictly honest: NEVER claims to book tickets/hotels/transport and NEVER
   invents live prices, traffic conditions, or availability.
"""

import os
import re
import urllib.parse
from datetime import datetime
from data.destinations import find_curated_destination, get_destination_by_id
from engine.date_insights import build_date_insights, parse_date_range
from engine.feasibility import evaluate_and_adjust, extract_budget_amount_inr
from engine.live_tools import (
    fetch_live_place_hours,
    fetch_live_traffic,
    fetch_nearby_wiki_attractions,
    fetch_route_info,
    fetch_weather,
    fetch_wiki_summary,
    geocode_place,
    optional_llm_reply,
)

OFFICIAL_PORTALS = {
    "jaipur": [("Rajasthan Tourism", "https://www.tourism.rajasthan.gov.in/"), ("IRCTC Trains", "https://www.irctc.co.in/")],
    "hyderabad": [("Telangana Tourism", "https://tourism.telangana.gov.in/"), ("IRCTC Trains", "https://www.irctc.co.in/")],
    "araku": [("AP Tourism", "https://tourism.ap.gov.in/"), ("APTDC Haritha", "https://aptdc.ap.gov.in/"), ("IRCTC Trains", "https://www.irctc.co.in/")],
    "tirupati": [("TTD Official Darshan", "https://ttdevasthanams.ap.gov.in/"), ("APSRTC Buses", "https://www.apsrtconline.in/"), ("AP Tourism", "https://tourism.ap.gov.in/")],
    "visakhapatnam": [("AP Tourism", "https://tourism.ap.gov.in/"), ("APTDC Haritha", "https://aptdc.ap.gov.in/"), ("IRCTC Trains", "https://www.irctc.co.in/")],
    "varanasi": [("UP Tourism", "https://uptourism.gov.in/"), ("Kashi Vishwanath Official", "https://www.shrikashivishwanath.org/"), ("IRCTC Trains", "https://www.irctc.co.in/")],
    "hampi": [("Karnataka Tourism", "https://karnatakatourism.org/"), ("ASI Tickets", "https://asi.payumoney.com/"), ("IRCTC Trains", "https://www.irctc.co.in/")],
    "kochi": [("Kerala Tourism", "https://www.keralatourism.org/"), ("IRCTC Trains", "https://www.irctc.co.in/")],
    "goa": [("Goa Tourism", "https://goatourism.gov.in/"), ("IRCTC Trains", "https://www.irctc.co.in/")],
    "kyoto": [("Kyoto Official Travel Guide", "https://kyoto.travel/en/"), ("JR West Rail", "https://www.westjr.co.jp/global/en/")],
}

SLOT_ORDER = [
    "destination",
    "origin",
    "dates",
    "travellers",
    "budget",
    "interests",
    "style",
]

OPENING_GREETING = {
    "en": "Hello! Welcome to Travel Oracle. I'm Yuora, your personal AI travel companion. Where would you like to explore today?",
    "hi": "नमस्ते! ट्रैवल ओरेकल में आपका स्वागत है। मैं यूओरा हूँ, आपकी व्यक्तिगत एआई यात्रा साथी। आज आप कहाँ घूमना पसंद करेंगे?",
    "te": "నమస్కారం! ట్రావెల్ ఒరాకిల్‌కు స్వాగతం. నేను యువోరా, మీ వ్యక్తిగత ఏఐ ట్రావెల్ గైడ్. ఈరోజు మీరు ఏ ప్రదేశాన్ని చూడాలనుకుంటున్నారు?",
}

QUESTIONS = {
    "destination": {
        "en": "Where would you like to explore today?",
        "hi": "आप कहाँ घूमना पसंद करेंगे?",
        "te": "మీరు ఏ ప్రదేశానికి వెళ్లాలనుకుంటున్నారు?",
    },
    "origin": {
        "en": "Which city will you be travelling from?",
        "hi": "आप किस शहर से यात्रा शुरू करेंगे?",
        "te": "మీరు ఏ నగరం నుండి ప్రయాణం ప్రారంభిస్తారు?",
    },
    "dates": {
        "en": "When are you planning to go, and for how many days?",
        "hi": "आप कब जाने की योजना बना रहे हैं और कितने दिनों के लिए?",
        "te": "మీరు ఎప్పుడు వెళ్లాలనుకుంటున్నారు, మరియు ఎన్ని రోజులు?",
    },
    "travellers": {
        "en": "How many travellers will be joining this trip?",
        "hi": "इस यात्रा में कितने लोग शामिल होंगे?",
        "te": "ఈ ప్రయాణంలో ఎంతమంది వెళ్తున్నారు?",
    },
    "budget": {
        "en": "What's your approximate budget style — budget-friendly, moderate, or comfortable?",
        "hi": "आपका अनुमानित बजट कैसा रहेगा — किफ़ायती, मध्यम, या आरामदायक?",
        "te": "మీ అంచనా బడ్జెట్ ఎలా ఉంటుంది — బడ్జెట్-ఫ్రెండ్లీ, మధ్యస్థం, లేదా కంఫర్టబుల్?",
    },
    "interests": {
        "en": "What kind of cultural experiences excite you most — heritage, local food, handicrafts, nature, or temples?",
        "hi": "आपको किस तरह के सांस्कृतिक अनुभव सबसे ज़्यादा पसंद हैं — विरासत, स्थानीय भोजन, हस्तशिल्प, प्रकृति, या मंदिर?",
        "te": "మీకు ఎలాంటి అనుభవాలు ఎక్కువగా ఇష్టం — చరిత్ర, స్థానిక వంటకాలు, హస్తకళలు, ప్రకృతి, లేదా ఆలయాలు?",
    },
    "style": {
        "en": "And what's your preferred travel pace — relaxed & slow, balanced, or packed with exploration?",
        "hi": "और आपकी पसंदीदा यात्रा शैली क्या है — आरामदायक और धीमी, संतुलित, या भरपूर खोजबीन वाली?",
        "te": "మరి మీ ప్రయాణ శైలి ఎలా ఉండాలి — నెమ్మదిగా విశ్రాంతిగా, సమతుల్యంగా, లేదా ఎక్కువ ప్రదేశాలు చూసేలా?",
    },
}

QUICK_CHIPS = {
    "destination": {
        "en": ["Jaipur", "Araku Valley", "Hyderabad", "Kochi & Alleppey", "Varanasi", "Kyoto"],
        "hi": ["जयपुर", "अराकू", "हैदराबाद", "वाराणसी", "कोच्चि", "गोवा"],
        "te": ["అరకు", "తిరుపతి", "వైజాగ్", "హైదరాబాద్", "జైపూర్", "హంపి"],
    },
    "origin": {
        "en": ["Hyderabad", "Delhi", "Mumbai", "Bengaluru", "Chennai", "Visakhapatnam"],
        "hi": ["दिल्ली", "मुंबई", "हैदराबाद", "बेंगलुरु", "चेन्नई"],
        "te": ["హైదరాబాద్", "వైజాగ్", "విజయవాడ", "చెన్నై", "బెంగళూరు"],
    },
    "dates": {
        "en": ["Next weekend (2 days)", "In January (3 days)", "In February (4 days)", "5 days in March"],
        "hi": ["जनवरी में 3 दिन", "फ़रवरी में 4 दिन", "अगले वीकेंड 2 दिन"],
        "te": ["జనవరిలో 3 రోజులు", "ఫిబ్రవరిలో 4 రోజులు", "వచ్చే వారాంతం 2 రోజులు"],
    },
    "travellers": {
        "en": ["Solo (1)", "Couple (2)", "Family of 4", "Group of 6"],
        "hi": ["अकेले (1)", "2 लोग", "4 लोगों का परिवार", "6 दोस्त"],
        "te": ["ఒంటరిగా (1)", "ఇద్దరం (2)", "కుటుంబం (4)", "స్నేహితులు (6)"],
    },
    "budget": {
        "en": ["Budget-friendly", "Moderate", "Comfortable", "₹15,000 total"],
        "hi": ["किफ़ायती", "मध्यम", "आरामदायक", "₹20,000 तक"],
        "te": ["బడ్జెట్-ఫ్రెండ్లీ", "మధ్యస్థం", "కంఫర్టబుల్", "₹15,000 లోపు"],
    },
    "interests": {
        "en": ["Heritage & forts", "Local food", "Handicrafts & artisans", "Nature & hidden gems", "Temples & spirituality"],
        "hi": ["विरासत और किले", "स्थानीय भोजन", "हस्तशिल्प और कारीगर", "प्रकृति और शांत जगहें"],
        "te": ["చరిత్ర & కోటలు", "స్థానిక ఆహారం", "హస్తకళలు & కళాకారులు", "ప్రకృతి & రహస్య ప్రదేశాలు"],
    },
    "style": {
        "en": ["Relaxed & slow", "Balanced", "Active exploration", "Family-friendly"],
        "hi": ["आरामदायक और धीमी", "संतुलित", "भरपूर खोजबीन", "परिवार के अनुकूल"],
        "te": ["నెమ్మదిగా విశ్రాంతిగా", "సమతుల్యంగా", "ఎక్కువగా తిరగాలి", "కుటుంబానికి అనుకూలం"],
    },
}

MONTH_MAP = {
    "jan": 1, "january": 1, "జనవరి": 1, "जनवरी": 1,
    "feb": 2, "february": 2, "ఫిబ్రవరి": 2, "फ़रवरी": 2, "फरवरी": 2,
    "mar": 3, "march": 3, "మార్చి": 3, "मार्च": 3,
    "apr": 4, "april": 4, "ఏప్రిల్": 4, "अप्रैल": 4,
    "may": 5, "మే": 5, "मई": 5,
    "jun": 6, "june": 6, "జూన్": 6, "जून": 6,
    "jul": 7, "july": 7, "జూలై": 7, "जुलाई": 7,
    "aug": 8, "august": 8, "ఆగస్టు": 8, "अगस्त": 8,
    "sep": 9, "sept": 9, "september": 9, "సెప్టెంబర్": 9, "सितंबर": 9,
    "oct": 10, "october": 10, "అక్టోబర్": 10, "अक्टूबर": 10,
    "nov": 11, "november": 11, "నవంబర్": 11, "नवंबर": 11,
    "dec": 12, "december": 12, "డిసెంబర్": 12, "दिसंबर": 12,
}

KNOWN_ORIGINS = [
    "hyderabad", "delhi", "new delhi", "mumbai", "bengaluru", "bangalore",
    "chennai", "kolkata", "pune", "ahmedabad", "visakhapatnam", "vizag",
    "vijayawada", "tirupati", "jaipur", "kochi", "goa", "lucknow",
    "bhubaneswar", "warangal", "guntur", "nellore", "kurnool", "tokyo",
    "osaka", "london", "singapore", "dubai", "हैदराबाद", "दिल्ली", "मुंबई",
    "బెంగళూరు", "హైదరాబాద్", "వైజాగ్", "విజయవాడ", "చెన్నై",
]


def detect_language(text: str, current_lang: str = "en") -> tuple[str, bool]:
    """Return (language_code, explicit_switch_requested)."""
    if not text:
        return current_lang, False
    low = text.lower().strip()

    # Explicit language switch requests
    if any(p in low for p in ["switch to hindi", "speak hindi", "in hindi", "hindi mein", "hindi me", "हिंदी में", "हिन्दी में", "హిందీలో"]):
        return "hi", True
    if any(p in low for p in ["switch to telugu", "speak telugu", "in telugu", "telugu lo", "telugu mein", "తెలుగులో", "तेलुगु में"]):
        return "te", True
    if any(p in low for p in ["switch to english", "speak english", "in english", "english lo", "english mein", "अंग्रेजी में", "ఇంగ్లీష్ లో", "ఇంగ్లీషులో"]):
        return "en", True

    # Native script detection
    if any("\u0c00" <= ch <= "\u0c7f" for ch in text):
        return "te", False
    if any("\u0900" <= ch <= "\u097f" for ch in text):
        return "hi", False

    # Romanized Hindi / Telugu light detection
    te_words = {"nenu", "veldam", "vellali", "cheppu", "enti", "undi", "unnayi", "bagundi", "manam", "naaku", "ekkadiki", "kavali", "ela", "roju", "rojulu"}
    hi_words = {"namaste", "mujhe", "hum", "jaana", "jana", "chahiye", "batao", "kitna", "kaha", "kahan", "kaise", "mera", "hamara", "dost", "parivar", "aur", "mein", "sasta"}
    tokens = set(re.findall(r"[a-z]+", low))
    if len(tokens & te_words) >= 2 or (len(tokens & te_words) == 1 and any(w in low for w in ["cheppu", "gurinchi", "veldam", "ekkada"])):
        return "te", False
    if len(tokens & hi_words) >= 2 or (len(tokens & hi_words) == 1 and any(w in low for w in ["namaste", "batao", "chahiye"])):
        return "hi", False

    return current_lang, False


def _extract_days(text: str) -> int | None:
    low = text.lower()
    m = re.search(r"\b(\d{1,2})\s*(?:day|days|night|nights|din|dino|roju|rojulu|दिन|రోజులు|రోజు)\b", low)
    if m:
        val = int(m.group(1))
        return max(1, min(14, val))
    if any(k in low for k in ["weekend", "వీకెండ్", "వారాంతం", "वीकेंड"]):
        return 2
    if any(k in low for k in ["week", "వార", "सप्ताह"]):
        return 7
    return None


def _extract_month(text: str) -> int | None:
    low = text.lower()
    for name, num in MONTH_MAP.items():
        if name in low:
            return num
    return None


def _extract_travellers(text: str) -> tuple[str | None, int | None]:
    low = text.lower()
    if any(k in low for k in ["solo", "alone", "just me", "myself", "अकेले", "ఒంటరిగా"]):
        return "1 traveller (solo)", 1
    if any(k in low for k in ["couple", "partner", "wife", "husband", "two of us", "honeymoon", "ఇద్దరం", "దంపతులు"]):
        return "2 travellers (couple)", 2
    m = re.search(r"\b(\d{1,2})\s*(?:people|person|persons|travellers|travelers|adults|friends|family|members|log|logo|mandi|మంది|लोग|सदस्य)\b", low)
    if m:
        n = max(1, min(30, int(m.group(1))))
        label = "family" if ("family" in low or "परिवार" in low or "కుటుంబం" in low) else ("friends" if "friend" in low or "दोस्त" in low or "స్నేహితులు" in low else "travellers")
        return f"{n} ({label})", n
    if re.fullmatch(r"\s*(\d{1,2})\s*", text):
        n = max(1, min(30, int(text.strip())))
        return f"{n} traveller" + ("s" if n > 1 else ""), n
    if "family" in low or "परिवार" in low or "కుటుంబం" in low:
        return "4 travellers (family)", 4
    return None, None


def _extract_budget(text: str) -> tuple[str | None, str | None]:
    low = text.lower()
    # Explicit numeric amount (INR)
    amt = re.search(r"(?:₹|rs\.?|inr)?\s*(\d{1,3}(?:,\d{3})+|\d{4,6})\s*(k|thousand|హజార్|हजार)?", low)
    if amt:
        raw_num = int(amt.group(1).replace(",", ""))
        if amt.group(2):
            raw_num *= 1000
        if raw_num >= 1000:
            if raw_num < 12000:
                tier = "budget"
            elif raw_num < 35000:
                tier = "moderate"
            else:
                tier = "comfort"
            return f"Approx. ₹{raw_num:,} ({tier})", tier
    if re.search(r"\b(budget|cheap|backpack|affordable|low[\s-]*budget|low[\s-]*cost|sasta|economical)\b", low) or any(k in low for k in ["किफ़ायती", "सस्ता", "बजट", "బడ్జెట్", "తక్కువ"]):
        return "Budget-friendly", "budget"
    if re.search(r"\b(luxury|comfort|comfortable|premium|5[\s-]*star|splurge)\b", low) or any(k in low for k in ["आरामदायक", "लक्ज़री", "కంఫర్టబుల్", "లగ్జరీ"]):
        return "Comfortable / Premium", "comfort"
    if re.search(r"\b(moderate|mid|medium|balanced|standard)\b", low) or any(k in low for k in ["मध्यम", "మధ్యస్థం"]):
        return "Moderate", "moderate"
    return None, None


def _extract_interests(text: str) -> str | None:
    low = text.lower()
    hits = []
    pairs = [
        ("Heritage & history", ["heritage", "history", "fort", "palace", "museum", "ruin", "monument", "विरासत", "किले", "इतिहास", "చరిత్ర", "కోట"]),
        ("Local food", ["food", "cuisine", "street food", "coffee", "biryani", "eat", "भोजन", "खाना", "ఆహారం", "వంటకాలు", "రుచులు"]),
        ("Handicrafts & artisans", ["craft", "handicraft", "artisan", "textile", "silk", "market", "bazaar", "shopping", "workshop", "हस्तशिल्प", "कारीगर", "హస్తకళ", "కళాకారు", "మార్కెట్"]),
        ("Nature & hidden gems", ["nature", "hill", "beach", "lake", "waterfall", "hidden", "backwater", "view", "trek", "प्रकृति", "पहाड़", "शांत", "ప్రకృతి", "బీచ్", "రహస్య"]),
        ("Temples & spirituality", ["temple", "spiritual", "shrine", "pilgrim", "ghat", "aarti", "church", "मंदिर", "आध्यात्मिक", "ఆలయ", "ఆధ్యాత్మిక"]),
        ("Art & culture", ["art", "dance", "music", "culture", "folk", "kathakali", "festival", "कला", "संस्कृति", "నృత్యం", "సంగీతం", "సంస్కృతి"]),
    ]
    for label, kws in pairs:
        if any(kw in low for kw in kws):
            hits.append(label)
    return ", ".join(hits) if hits else None


def _extract_style(text: str) -> str | None:
    low = text.lower()
    if any(k in low for k in ["relax", "slow", "calm", "easy", "chill", "leisure", "आरामदायक", "धीमी", "నెమ్మదిగా", "విశ్రాంతి"]):
        return "Relaxed & slow"
    if any(k in low for k in ["pack", "active", "fast", "everything", "adventur", "explore all", "भरपूर", "खोजबीन", "ఎక్కువగా", "యాక్టివ్"]):
        return "Active exploration"
    if any(k in low for k in ["family", "kids", "elder", "senior", "परिवार", "కుటుంబ"]):
        return "Family-friendly"
    if any(k in low for k in ["balanc", "mix", "moderate pace", "संतुलित", "సమతుల్య"]):
        return "Balanced"
    return None


def _extract_origin_from_phrase(text: str) -> str | None:
    low = text.lower()
    m = re.search(r"\b(?:from|starting from|leaving from|departing from)\s+([a-zA-Z\s]{3,28}?)(?:\s+(?:to|on|in|for|with|,|\.)|$)", text, re.I)
    if m:
        cand = m.group(1).strip(" ,.")
        if cand and not find_curated_destination(cand) or cand.lower() in KNOWN_ORIGINS:
            return cand.title()
    for city in KNOWN_ORIGINS:
        if city in low:
            # Make sure we don't grab the destination when no "from" cue exists
            if any(p in low for p in [f"from {city}", f"starting {city}", f"{city} se", f"{city} nundi", f"{city} నుండి", f"{city} से"]):
                return city.title()
    return None


def _detect_direct_question(text: str, expected_slot: str | None = None) -> str | None:
    low = text.lower()
    if any(k in low for k in ["did you book", "have you booked", "book my", "book hotel", "book flight", "book ticket", "reserve", "बुकिंग", "బూక్"]):
        return "booking_honesty"
    if any(k in low for k in ["weather", "rain", "temperature", "climate", "forecast", "मौसम", "వాతావరణం"]):
        return "weather"
    if any(k in low for k in ["traffic", "road condition", "jam", "ट्रैफ़िक", "ట్రాఫిక్"]):
        return "traffic"
    if any(k in low for k in ["event", "festival", "happening", "utsav", "त्योहार", "పండుగ", "ఉత్సవం"]):
        return "events"
    if any(k in low for k in ["safe", "safety", "danger", "emergency", "सुरक्षा", "భద్రత"]):
        return "safety"
    if any(k in low for k in ["crowd", "busy", "rush", "peak season", "भीड़", "రద్దీ"]):
        return "crowd"
    if any(k in low for k in ["best time", "right time", "good time to visit", "कब जाएं", "ఎప్పుడు వెళ్ళాలి"]):
        return "best_time"
    is_asking = (
        "?" in text
        or expected_slot is None
        or any(q in low for q in ["tell me", "show ", "what ", "where ", "suggest", "recommend", "list ", "dikhao", "batao", "cheppu", "enti"])
    )
    if is_asking and any(k in low for k in ["hidden gem", "lesser", "secret", "offbeat", "कम भीड़", "రహస్య"]):
        return "hidden_gems"
    if is_asking and any(k in low for k in ["artisan", "craft", "local community", "handloom", "workshop", "handmade", "कारीगर", "హస్తకళ"]):
        return "community"
    if is_asking and any(k in low for k in ["food", "eat", "dish", "restaurant", "खाना", "భోజనం", "వంటకం"]):
        return "food"
    if any(k in low for k in ["itinerary", "schedule", "plan my trip", "show plan", "summary"]):
        return "show_itinerary"
    return None


def _next_missing_slot(state: dict) -> str | None:
    for slot in SLOT_ORDER:
        if not state.get(slot):
            return slot
    return None


def resolve_destination_profile(dest_name: str, existing_id: str | None = None) -> tuple[dict, bool]:
    """Return (destination_profile_dict, is_curated)."""
    curated = get_destination_by_id(existing_id) if existing_id else None
    if not curated:
        curated = find_curated_destination(dest_name)
    if curated:
        return curated, True

    # Dynamic live destination profile using OpenStreetMap + Wikipedia (strictly factual)
    geo = geocode_place(dest_name)
    lat = geo["lat"] if geo else None
    lon = geo["lon"] if geo else None
    region = geo["region"] if geo else "Custom Destination"
    country = geo["country"] if geo else ""
    canon_name = geo["name"] if geo else dest_name.strip().title()
    wiki = fetch_wiki_summary(canon_name)
    nearby = fetch_nearby_wiki_attractions(lat, lon, limit=6) if (lat is not None and lon is not None) else []

    overview_en = (
        wiki["extract"][:340] + ("…" if len(wiki["extract"]) > 340 else "")
        if wiki and wiki.get("extract")
        else f"{canon_name} is a custom destination you selected. Live Wikipedia details were unavailable, so treat suggested stops as general planning structure and verify locally."
    )
    profile = {
        "id": re.sub(r"[^a-z0-9]+", "-", canon_name.lower()).strip("-") or "custom",
        "name": canon_name,
        "region": region or "Region not verified",
        "country": country,
        "lat": lat,
        "lon": lon,
        "tagline": f"Personalized guide for {canon_name}",
        "overview": {"en": overview_en, "hi": overview_en, "te": overview_en},
        "best_months": "Check local seasonal climate before travelling",
        "default_days": 3,
        "budget_per_person_per_day_inr": {"budget": 2500, "moderate": 5500, "comfort": 12000},
        "popular_attractions": nearby or [
            {
                "name": f"Historic center & main landmarks of {canon_name}",
                "category": "Local Landmark",
                "description": "Start at the town square or tourism office for verified local maps and hours.",
                "typical_hours": "Hours not verified live",
                "typical_duration": "2–3 hours",
                "fee_note": "Verify locally",
            }
        ],
        "hidden_gems": [
            {
                "name": f"Neighborhood morning walk in {canon_name}",
                "why_special": "Quiet side streets, local bakeries, and everyday parks give an authentic feel beyond major sights.",
                "best_time": "Early morning",
            }
        ],
        "local_food": [
            {
                "dish": f"Regional home-style cuisine of {canon_name}",
                "spot_hint": "Ask locals or your guesthouse host for trusted family-run eateries.",
                "diet": "Varies",
                "note": "Specific restaurants aren't verified live for custom destinations.",
            }
        ],
        "accommodations": [
            {"tier": "Budget", "style": "Locally owned guesthouses & homestays", "area": "Central / transit-connected area", "note": "Verify live availability & rates directly; no booking made."},
            {"tier": "Moderate", "style": "Independent boutique hotels", "area": "Walkable historic or quiet neighborhood", "note": "Confirm dates directly with the property."},
            {"tier": "Comfort", "style": "Full-service hotels or eco-retreats", "area": "Scenic outskirts or calm central district", "note": "No live prices quoted here."},
        ],
        "transport": {
            "air": f"Verify the nearest commercial airport serving {canon_name}.",
            "rail": f"Check national rail connections near {canon_name} before departure.",
            "road": "Check live road routing & weather advisories on official maps.",
            "local": "Prefer licensed public transit, walking, or registered local taxis.",
        },
        "cultural_activities": [
            f"Visit the municipal heritage museum or cultural center in {canon_name}",
            "Join a small-group walking tour hosted by a licensed local guide",
        ],
        "local_community": [
            {
                "type": "Local Markets & Makers",
                "name": f"Neighborhood Artisan & Weekly Market in {canon_name}",
                "description": "Seek out small family-run craft shops, farmers' stalls, and independent cafés.",
                "why_worth_exploring": "Specific verified artisan listings are curated for featured destinations; supporting local stalls directly ensures your spending helps the community.",
                "location_hint": f"Old town / central market area of {canon_name}",
            }
        ],
        "seasonal_events": {},
        "wiki_url": wiki.get("page_url") if wiki else None,
        "thumbnail": wiki.get("thumbnail") if wiki else None,
        "is_custom": True,
    }
    return profile, False


def build_live_snapshot(profile: dict, trip_state: dict) -> dict:
    """Gather truthful live data from keyless public APIs + explicit status labels."""
    lat, lon = profile.get("lat"), profile.get("lon")
    weather = fetch_weather(lat, lon) if (lat is not None and lon is not None) else {
        "available": False,
        "source": "Open-Meteo",
        "note": "Coordinates unavailable — live weather cannot be retrieved.",
    }
    route = (
        fetch_route_info(trip_state.get("origin"), lat, lon, profile["name"])
        if (trip_state.get("origin") and lat is not None and lon is not None)
        else None
    )
    wiki = None
    if profile.get("is_custom"):
        wiki = {"thumbnail": profile.get("thumbnail"), "page_url": profile.get("wiki_url")}
    else:
        w = fetch_wiki_summary(f"{profile['name']} {profile.get('region', '')}".strip()) or fetch_wiki_summary(profile["name"])
        if w:
            wiki = {"thumbnail": w.get("thumbnail"), "page_url": w.get("page_url"), "extract": w.get("extract")}

    # Check seasonal calendar highlights for selected month (honestly labeled!)
    month = trip_state.get("travel_month") or datetime.now().month
    seasonal_map = profile.get("seasonal_events") or {}
    seasonal_note = seasonal_map.get(month) or seasonal_map.get(str(month))
    dest_q = urllib.parse.quote(f"{profile['name']} {profile.get('country', '')}".strip())
    events_key = bool(os.environ.get("EVENTS_API_KEY", "").strip())
    events_status = {
        "live_connected": events_key,
        "fallback_active": not events_key,
        "fallback_mode": "seasonal_calendar_search" if not events_key else "events_key_configured",
        "selected_month": month,
        "seasonal_highlight": seasonal_note,
        "search_url": f"https://www.google.com/search?q={urllib.parse.quote(profile['name'] + ' festivals events calendar')}",
        "note": (
            ("Seasonal calendar highlight shown below — verify exact live dates via official event links." if seasonal_note else "Fallback active: check the live event calendar link below for current schedules.")
        ),
    }

    traffic = fetch_live_traffic(lat, lon, profile["name"], trip_state.get("origin"))
    attractions = profile.get("popular_attractions") or []
    live_hours = fetch_live_place_hours(profile["name"], attractions)

    portal_list = [
        {"label": label, "url": url}
        for label, url in OFFICIAL_PORTALS.get(profile.get("id", ""), [])
    ]
    portal_list.append({
        "label": "Google Maps (Hours & Reviews)",
        "url": f"https://www.google.com/maps/search/?api=1&query={dest_q}+attractions",
    })
    portal_list.append({
        "label": "Verify Hotels & Live Rates",
        "url": f"https://www.google.com/travel/hotels?q={dest_q}",
    })

    typical_hours_summary = [
        {
            "name": a.get("name"),
            "typical_hours": a.get("typical_hours", "Verify locally"),
            "fee_note": a.get("fee_note", "Verify on site"),
        }
        for a in attractions[:4]
    ]

    date_insights = build_date_insights(profile, trip_state, weather, events_live_connected=events_key)

    return {
        "destination_name": profile["name"],
        "coordinates": {"lat": lat, "lon": lon} if lat is not None else None,
        "weather": weather,
        "route": route,
        "wiki": wiki,
        "events": events_status,
        "traffic": traffic,
        "date_insights": date_insights,
        "availability": {
            "available": bool(live_hours.get("available")),
            "source": live_hours.get("source"),
            "note": live_hours.get("note"),
            "verified_places": live_hours.get("verified_places") or [],
            "typical_hours": typical_hours_summary,
            "official_links": portal_list,
        },
    }


def build_itinerary(trip_state: dict, profile: dict, live_data: dict | None, lang: str = "en") -> dict:
    """Create a personalized, feasibility-checked & auto-adjusted day-wise itinerary."""
    route = (live_data or {}).get("route")
    feasibility = evaluate_and_adjust(trip_state, profile, route)
    directives = feasibility["directives"]

    days = int(trip_state.get("duration_days") or profile.get("default_days") or 3)
    days = max(1, min(7, days))
    pax = int(trip_state.get("traveller_count") or 2)
    pax = max(1, min(30, pax))
    tier = directives["effective_tier"]
    rates = profile.get("budget_per_person_per_day_inr") or {"budget": 1800, "moderate": 4000, "comfort": 9000}
    daily_per_person = rates.get(tier, rates.get("moderate", 4000))

    # Rough planning breakdown (clearly labeled as estimates, never live quotes!)
    stay_total = round(daily_per_person * 0.42 * days * pax)
    food_total = round(daily_per_person * 0.24 * days * pax)
    local_transit_total = round(daily_per_person * 0.16 * days * pax)
    entry_culture_total = round(daily_per_person * 0.18 * days * pax)
    grand_total = stay_total + food_total + local_transit_total + entry_culture_total

    popular = profile.get("popular_attractions") or []
    hidden = profile.get("hidden_gems") or []
    foods = profile.get("local_food") or []
    cultural = profile.get("cultural_activities") or []
    community = profile.get("local_community") or []

    style = directives["effective_style"]
    relaxed_global = "relax" in style.lower() or "slow" in style.lower()
    relaxed_days = set(directives.get("relaxed_day_override") or [])

    schedule = []
    for d_idx in range(days):
        day_num = d_idx + 1
        relaxed = relaxed_global or (day_num in relaxed_days)
        p_item = popular[d_idx % len(popular)] if popular else None
        p_item2 = popular[(d_idx + 1) % len(popular)] if (len(popular) > 1 and not relaxed) else None
        h_item = hidden[d_idx] if d_idx < len(hidden) else None
        f_item = foods[d_idx % len(foods)] if foods else None
        c_item = cultural[d_idx] if d_idx < len(cultural) else None
        a_item = community[d_idx % len(community)] if community else None

        if d_idx == 0 and directives["day1_arrival_only"]:
            morning = f"Travel / arrival buffer into {profile['name']}. Check in, refresh, and avoid heavy morning sightseeing after a long journey."
        elif d_idx == 0 and directives["staycation_mode"]:
            morning = f"No intercity travel needed! Start refreshed with a local breakfast and explore {p_item['name']} ({p_item['typical_duration']})." if p_item else "Slow staycation morning in your own city."
        elif directives["shift_indoors_midday"]:
            morning = (
                f"Early start (beat the {directives['weather_mode']}): explore {p_item['name']} ({p_item['typical_duration']}). {p_item['description']}"
                if p_item
                else f"Quiet early-morning walk in {profile['name']}."
            )
        else:
            morning = (
                f"Explore {p_item['name']} ({p_item['typical_duration']}). {p_item['description']}"
                if p_item
                else f"Unwind with a quiet morning walk and local breakfast in {profile['name']}."
            )

        afternoon_parts = []
        if f_item:
            budget_note = " (choose local family eateries/street stalls to save)" if directives["budget_saving_mode"] else ""
            afternoon_parts.append(f"Enjoy {f_item['dish']} ({f_item['spot_hint']}){budget_note}.")
        if directives["shift_indoors_midday"]:
            indoor_label = a_item["name"] if a_item else "a local museum or shaded craft workshop"
            weather_tip = "stay cool indoors during peak afternoon heat" if directives["weather_mode"] == "heat" else "stay dry with flexible rain buffer"
            afternoon_parts.append(f"Auto-adjusted for weather ({weather_tip}): visit {indoor_label}.")
        elif p_item2 and p_item2 != p_item and not (d_idx == 0 and directives["day1_arrival_only"]):
            afternoon_parts.append(f"Continue to {p_item2['name']} — {p_item2['description']}")
        elif a_item:
            afternoon_parts.append(f"Visit {a_item['name']} ({a_item['type']}) to meet local makers.")

        evening_parts = []
        if h_item:
            evening_parts.append(f"Hidden Gem: {h_item['name']} — {h_item['why_special']}")
        if c_item and d_idx % 2 == 0:
            evening_parts.append(f"Cultural Experience: {c_item}.")
        elif d_idx == days - 1:
            evening_parts.append("Take a relaxed farewell stroll through a local market to pick up handmade souvenirs directly from small businesses before departure.")

        if d_idx == 0 and directives["day1_arrival_only"]:
            pace_note = "Adjusted: Arrival & light recovery"
        elif directives["shift_indoors_midday"]:
            pace_note = f"Adjusted for {directives['weather_mode']} safety"
        elif relaxed:
            pace_note = "Unrushed pace with mid-day rest"
        else:
            pace_note = "Balanced sightseeing & cultural pauses"

        schedule.append(
            {
                "day": day_num,
                "title": (
                    f"Day {day_num}: "
                    + ("Arrival & Easy Start" if (d_idx == 0 and directives["day1_arrival_only"]) else (p_item["name"] if p_item else "Local Discovery"))
                    + (" & Hidden Corners" if h_item and d_idx == 0 and not directives["day1_arrival_only"] else "")
                ),
                "morning": morning,
                "afternoon": " ".join(afternoon_parts) or "Leisure time, local cafés, and rest.",
                "evening": " ".join(evening_parts) or "Golden-hour stroll and relaxed local dinner.",
                "pace_note": pace_note,
            }
        )

    overview = (profile.get("overview") or {}).get(lang) or (profile.get("overview") or {}).get("en") or ""
    return {
        "destination": profile["name"],
        "region": profile.get("region", ""),
        "country": profile.get("country", ""),
        "overview": overview,
        "best_months": profile.get("best_months", ""),
        "days": days,
        "travellers": pax,
        "origin": trip_state.get("origin") or "Not specified yet",
        "start_date": trip_state.get("start_date"),
        "end_date": trip_state.get("end_date"),
        "dates_label": trip_state.get("dates") or f"{days} days (dates flexible)",
        "date_insights": (live_data or {}).get("date_insights") or build_date_insights(profile, trip_state, (live_data or {}).get("weather")),
        "feasibility": feasibility,
        "budget_tier": tier,
        "interests": trip_state.get("interests") or "General culture & sightseeing",
        "style": style,
        "schedule": schedule,
        "popular_attractions": popular,
        "hidden_gems": hidden,
        "local_food": foods,
        "accommodations": profile.get("accommodations") or [],
        "transport": profile.get("transport") or {},
        "cultural_activities": cultural,
        "local_community": community,
        "route": route,
        "estimated_expenses": {
            "currency": "INR",
            "per_person_per_day": daily_per_person,
            "accommodation": stay_total,
            "food": food_total,
            "local_transport": local_transit_total,
            "activities_entry": entry_culture_total,
            "total_estimate": grand_total,
            "disclaimer": "Rough planning estimate ONLY (excluding intercity flights/trains). Verify real-time tariffs directly — Yuora has not booked any stays, tickets, or transport.",
        },
        "is_custom": bool(profile.get("is_custom")),
    }


def _confirm_prefix(updated_slots: dict, lang: str, is_mod: bool = False) -> str:
    """Friendly, lightly humorous, non-repetitive confirmations (no 'wonderful' / 'noted' spam!)."""
    bits = []
    if "destination" in updated_slots:
        bits.append(updated_slots["destination"])
    if "origin" in updated_slots:
        bits.append({"en": f"from {updated_slots['origin']}", "hi": f"{updated_slots['origin']} से", "te": f"{updated_slots['origin']} నుండి"}[lang])
    if "dates" in updated_slots:
        bits.append(updated_slots["dates"])
    if "travellers" in updated_slots:
        bits.append(updated_slots["travellers"])
    if "budget" in updated_slots:
        bits.append(updated_slots["budget"])
    if "interests" in updated_slots:
        bits.append(updated_slots["interests"])
    if "style" in updated_slots:
        bits.append(updated_slots["style"])
    if "schedule" in updated_slots:
        bits.append(updated_slots["schedule"])
    if not bits:
        return ""
    joined = ", ".join(bits)

    if is_mod:
        return {
            "en": f"Easy switch — updated your trip to {joined}. ",
            "hi": f"कोई बात नहीं, आपकी ट्रिप {joined} पर अपडेट कर दी। ",
            "te": f"పర్వాలేదు, మీ ట్రిప్‌ను {joined} గా మార్చేశాను. ",
        }[lang]

    # Varied, warm friend-like openers with light clean humour only where it fits naturally
    primary = next(iter(updated_slots.keys()))
    if lang == "hi":
        hi_lines = {
            "destination": f"वाह, {joined} बढ़िया जगह है! ",
            "origin": f"ठीक है, {joined} से सफ़र शुरू होगा। ",
            "dates": f"{joined} — सही समय चुना है, उम्मीद है मौसम भी साथ देगा। ",
            "travellers": f"बढ़िया साथ है — {joined}! ",
            "budget": f"अच्छा लगा, {joined} के हिसाब से स्मार्ट प्लान बनाते हैं ताकि जेब भी खुश रहे। ",
            "interests": f"मज़ेदार पसंद है — {joined}! ",
            "style": f"बिल्कुल आराम से, {joined} स्टाइल में चलते हैं। ",
        }
        return hi_lines.get(primary, f"हो गया, {joined} जोड़ दिया। ")

    if lang == "te":
        te_lines = {
            "destination": f"భలే ఛాయిస్, {joined}! ",
            "origin": f"సరే, {joined} నుండి ప్రయాణం మొదలుపెడదాం. ",
            "dates": f"{joined} — మంచి టైమింగ్, వాతావరణం కూడా సహకరిస్తే సూపర్! ",
            "travellers": f"మంచి కంపెనీ — {joined}! ",
            "budget": f"బాగుంది, {joined} బడ్జెట్‌లోనే జేబు నవ్వేలా ప్లాన్ చేద్దాం. ",
            "interests": f"ఇంట్రెస్టింగ్ — {joined} నాకు కూడా ఇష్టమైనవే! ",
            "style": f"సూపర్, {joined} స్టైల్‌లో వెళ్దాం. ",
        }
        return te_lines.get(primary, f"సరే, {joined} కలిపేశాను. ")

    en_lines = {
        "destination": f"Great pick — {joined}! ",
        "origin": f"Starting {joined}, easy. ",
        "dates": f"{joined} — fingers crossed the weather plays nice! ",
        "travellers": f"Sounds like a good group: {joined}. ",
        "budget": f"Going {joined} — smart, let's keep your wallet smiling too. ",
        "interests": f"My kind of trip — {joined} is right up my alley! ",
        "style": f"Keeping it {joined} — no rushed checklist here. ",
    }
    return en_lines.get(primary, f"All right, {joined} is in. ")


def _budget_plan_note(tier: str, daily_per_person: int, lang: str = "en") -> str:
    """Short budget-tailored guidance for stays, food, and local transit."""
    if tier == "budget":
        return {
            "en": f"Budget-friendly (~₹{daily_per_person:,}/person/day): guesthouses or homestays, local family eateries, public transit, and free heritage walks.",
            "hi": f"किफ़ायती बजट (~₹{daily_per_person:,}/व्यक्ति/दिन): गेस्टहाउस/होमस्टे, स्थानीय भोजन, पब्लिक ट्रांसपोर्ट और मुफ़्त हेरिटेज वॉक।",
            "te": f"బడ్జెట్-ఫ్రెండ్లీ (~₹{daily_per_person:,}/వ్యక్తి/రోజు): గెస్ట్‌హౌస్‌లు/హోమ్‌స్టేలు, స్థానిక భోజనం, పబ్లిక్ రవాణా మరియు ఉచిత వారసత్వ నడకలు.",
        }[lang]
    if tier == "comfort":
        return {
            "en": f"Comfortable/Premium (~₹{daily_per_person:,}/person/day): boutique heritage stays or resorts, curated dining, private cabs, and guided experiences.",
            "hi": f"आरामदायक बजट (~₹{daily_per_person:,}/व्यक्ति/दिन): बुटीक हेरिटेज स्टे/रिसॉर्ट, विशेष भोजन, प्राइवेट कैब और गाइडेड टूर।",
            "te": f"కంఫర్టబుల్ బడ్జెట్ (~₹{daily_per_person:,}/వ్యక్తి/రోజు): బూటీక్ హెరిటేజ్ హోటళ్లు/రిసార్ట్‌లు, ప్రత్యేక భోజనం, ప్రైవేట్ క్యాబ్‌లు మరియు గైడెడ్ టూర్లు.",
        }[lang]
    return {
        "en": f"Moderate (~₹{daily_per_person:,}/person/day): mid-range boutique hotels, mix of local cafés & classic restaurants, metro/autos, and key guided visits.",
        "hi": f"मध्यम बजट (~₹{daily_per_person:,}/व्यक्ति/दिन): मिड-रेंज बुटीक होटल, स्थानीय कैफ़े और रेस्टोरेंट, मेट्रो/ऑटो और चुनिंदा गाइडेड अनुभव।",
        "te": f"మధ్యస్థ బడ్జెట్ (~₹{daily_per_person:,}/వ్యక్తి/రోజు): మిడ్-రేంజ్ బూటీక్ హోటళ్లు, స్థానిక కెఫేలు, మెట్రో/ఆటోలు మరియు ముఖ్యమైన గైడెడ్ అనుభవాలు.",
    }[lang]


def _format_brief_schedule_reply(itinerary: dict, lang: str = "en", feas_note: str = "", prefix: str = "") -> str:
    """Build a concise budget-aware end-of-conversation summary with a brief day-wise schedule."""
    dest = itinerary["destination"]
    days_n = itinerary["days"]
    pax = itinerary["travellers"]
    exp = itinerary.get("estimated_expenses") or {}
    total_est = int(exp.get("total_estimate") or 0)
    per_day = int(exp.get("per_person_per_day") or 0)
    tier = itinerary.get("budget_tier") or "moderate"
    budget_note = _budget_plan_note(tier, per_day, lang)

    # Brief 1-line summary per day (up to 7 days)
    lines = []
    for d in (itinerary.get("schedule") or []):
        title_clean = re.sub(r"^Day\s+\d+:\s*", "", str(d.get("title") or "Discovery"))
        day_word = {"en": "Day", "hi": "दिन", "te": "రోజు"}[lang]
        lines.append(f"• {day_word} {d['day']}: {title_clean}")
    schedule_block = "\n".join(lines)

    if lang == "hi":
        header = f"{prefix}सब तैयार है! मैंने आपके बजट के अनुसार {dest} की {days_n} दिन की योजना ({pax} यात्री, अनुमानित कुल ~₹{total_est:,}) बनाई है।"
        footer = "आगे का पूरा विवरण, स्थानीय भोजन, छिपी जगहें, कारीगर और खर्च का ब्यौरा Itinerary (यात्रा योजना) टैब में जारी रहेगा। (मैंने कोई बुकिंग नहीं की है।)"
        parts = [header, budget_note]
        if feas_note:
            parts.append(feas_note)
        parts.append(f"संक्षिप्त कार्यक्रम:\n{schedule_block}")
        parts.append(footer)
        return "\n\n".join(parts)

    if lang == "te":
        header = f"{prefix}అంతా సిద్ధమైంది! మీ బడ్జెట్ ప్రకారం {dest} కోసం {days_n} రోజుల ప్రణాళిక ({pax} ప్రయాణికులు, అంచనా మొత్తం ~₹{total_est:,}) రూపొందించాను."
        footer = "మరిన్ని పూర్తి వివరాలు, స్థానిక ఆహారం, రహస్య అందాలు, కళాకారులు మరియు ఖర్చుల విభజన Itinerary (ప్రయాణ ప్రణాళిక) ట్యాబ్‌లో కొనసాగించబడతాయి. (నేను ఎలాంటి బుకింగ్ చేయలేదు.)"
        parts = [header, budget_note]
        if feas_note:
            parts.append(feas_note)
        parts.append(f"సంక్షిప్త షెడ్యూల్:\n{schedule_block}")
        parts.append(footer)
        return "\n\n".join(parts)

    header = f"{prefix}All set! Here is your {days_n}-day {dest} plan tailored to your budget ({pax} traveller{'s' if pax != 1 else ''}, estimated total ~₹{total_est:,})."
    footer = "Further details — including full morning/afternoon/evening plans, local food, hidden gems, stays, transport, artisans, and cost breakdown — will be continued in the Itinerary tab. (No bookings have been made.)"
    parts = [header, budget_note]
    if feas_note:
        parts.append(feas_note)
    parts.append(f"Brief Schedule:\n{schedule_block}")
    parts.append(footer)
    return "\n\n".join(parts)


def _format_feasibility_note(feasibility: dict | None, lang: str = "en") -> str:
    """Short spoken/chat summary of impractical conditions and how the schedule was adjusted."""
    if not feasibility or not feasibility.get("has_issues"):
        return ""
    issues = feasibility.get("issues") or []
    head = issues[0]
    extra = f" (+{len(issues) - 1} more note{'s' if len(issues) > 2 else ''} in Itinerary)" if len(issues) > 1 else ""
    if lang == "hi":
        return f"ध्यान दें: {head['problem']} इसलिए मैंने आपकी योजना बदल दी है: {head['adjustment']}{extra}"
    if lang == "te":
        return f"గమనిక: {head['problem']} అందుకే మీ ప్రణాళికను మార్చాను: {head['adjustment']}{extra}"
    return f"Heads up — {head['problem']} So I adjusted your plan: {head['adjustment']}{extra}"


def process_chat_turn(
    message: str,
    trip_state: dict | None = None,
    language_pref: str = "en",
) -> dict:
    """Handle one conversational turn with Yuora."""
    state = dict(trip_state or {})
    for k in SLOT_ORDER:
        state.setdefault(k, None)
    state.setdefault("destination_id", None)
    state.setdefault("duration_days", None)
    state.setdefault("travel_month", None)
    state.setdefault("traveller_count", None)
    state.setdefault("budget_tier", None)

    lang, explicit_switch = detect_language(message, language_pref or "en")
    msg = (message or "").strip()

    # Pure language-switch turn
    if explicit_switch and len(msg.split()) <= 6:
        next_slot = _next_missing_slot(state)
        switch_ack = {
            "en": "Sure! I'll continue in English. ",
            "hi": "बिल्कुल! मैं अब हिंदी में बात करूँगी। ",
            "te": "తప్పకుండా! నేను ఇకపై తెలుగులో మాట్లాడతాను. ",
        }[lang]
        q = QUESTIONS[next_slot][lang] if next_slot else {
            "en": "Your itinerary is ready — would you like to explore hidden gems, local food, or artisan workshops?",
            "hi": "आपकी यात्रा योजना तैयार है — क्या आप शांत जगहें, स्थानीय भोजन, या कारीगर कार्यशालाओं के बारे में जानना चाहेंगे?",
            "te": "మీ ప్రయాణ ప్రణాళిక సిద్ధంగా ఉంది — మీరు రహస్య ప్రదేశాలు, స్థానిక ఆహారం, లేదా హస్తకళాకారుల గురించి తెలుసుకోవాలనుకుంటున్నారా?",
        }[lang]
        return {
            "reply": switch_ack + q,
            "spoken_text": switch_ack + q,
            "language": lang,
            "trip_state": state,
            "next_slot": next_slot,
            "quick_chips": QUICK_CHIPS.get(next_slot, {}).get(lang, []) if next_slot else [],
            "itinerary": None,
            "live_data": None,
            "destination_profile": None,
            "mode": "builtin_yuora",
        }

    expected_slot = _next_missing_slot(state)
    prev_snapshot = {k: state.get(k) for k in SLOT_ORDER}
    prev_dest = (state.get("destination") or "").strip().lower()
    updated: dict = {}
    low_msg = msg.lower()
    is_modification = bool(
        re.search(
            r"\b(change|update|modify|edit|switch|actually|instead|replace|make it|move to|extend|add|reduce|shorten|cut|never mind|nevermind|no,|less hectic|relax day)\b",
            low_msg,
        )
    )

    # 0. Relative day adjustments: "add 2 days", "extend by 1 day", "reduce by 1 day"
    rel_add = re.search(r"\b(?:add|extend\s+by)\s+(\d{1,2})\s*(?:day|days|night|nights)\b", low_msg)
    rel_sub = re.search(r"\b(?:reduce|cut|shorten|remove)\s+(?:by\s+)?(\d{1,2})\s*(?:day|days|night|nights)\b", low_msg)
    if rel_add and state.get("duration_days"):
        new_d = max(1, min(14, int(state["duration_days"]) + int(rel_add.group(1))))
        state["duration_days"] = new_d
        state["start_date"] = None
        state["end_date"] = None
        state["dates"] = f"{new_d} days (updated)"
        updated["dates"] = state["dates"]
    elif rel_sub and state.get("duration_days"):
        new_d = max(1, min(14, int(state["duration_days"]) - int(rel_sub.group(1))))
        state["duration_days"] = new_d
        state["start_date"] = None
        state["end_date"] = None
        state["dates"] = f"{new_d} days (updated)"
        updated["dates"] = state["dates"]

    # Per-day relaxation override: "make day 2 relaxed", "relax day 3"
    m_rel_day = re.search(r"\b(?:make\s+day|relax\s+day)\s*(\d{1,2})\b", low_msg)
    if m_rel_day:
        d_num = int(m_rel_day.group(1))
        rlist = list(state.get("relaxed_days") or [])
        if d_num not in rlist:
            rlist.append(d_num)
        state["relaxed_days"] = rlist
        updated["schedule"] = f"Day {d_num} made relaxed"

    # Explicit "change destination to <place>" / "actually go to <place>" / "let's visit <place> instead"
    m_chg_dest = re.search(
        r"\b(?:change|update|switch|move)\s+(?:the\s+|my\s+)?(?:destination|place|city|trip)\s+to\s+([a-zA-Z\s]{3,35}?)(?:\s+(?:from|for|in|with|on|instead|,|\.)|$)",
        msg,
        re.I,
    )
    if not m_chg_dest:
        m_chg_dest = re.search(
            r"\binstead\s+of\s+[a-zA-Z\s]+?,?\s*(?:go\s+to|visit|let'?s\s+go\s+to|make\s+it|switch\s+to)\s+([a-zA-Z\s]{3,35}?)(?:\s+(?:from|for|in|with|on|,|\.)|$)",
            msg,
            re.I,
        )
    if not m_chg_dest and expected_slot != "destination":
        m_chg_dest = re.search(
            r"\b(?:actually|never\s*mind|no,?|instead)\s+(?:i\s+want\s+to\s+|let'?s\s+|we\s+want\s+to\s+)?(?:go\s+to|visit|explore|take\s+me\s+to|plan\s+for|switch\s+to|make\s+it)\s+([a-zA-Z\s]{3,35}?)(?:\s+(?:from|for|in|with|on|instead|,|\.)|$)",
            msg,
            re.I,
        )
    if m_chg_dest and re.match(r"^(?:the|my|it|a|an|\d+\s*day)", m_chg_dest.group(1).strip(), re.I):
        m_chg_dest = None

    # Explicit "change origin/starting city to <place>"
    m_chg_origin = re.search(
        r"\b(?:change|update|switch)\s+(?:my\s+|the\s+)?(?:origin|starting\s+location|starting\s+city|departure\s+city)\s+to\s+([a-zA-Z\s]{3,30}?)(?:\s+(?:to|for|in|with|,|\.)|$)",
        msg,
        re.I,
    )
    if m_chg_origin:
        cand_o = m_chg_origin.group(1).strip(" ,.").title()
        state["origin"] = cand_o
        updated["origin"] = cand_o

    # 1. Extract destination (curated match first, explicit modification, or freeform when asking for destination)
    curated = find_curated_destination(m_chg_dest.group(1) if m_chg_dest else msg)
    if m_chg_dest and not curated:
        cand = m_chg_dest.group(1).strip(" ,.").title()
        state["destination"] = cand
        state["destination_id"] = None
        updated["destination"] = cand
    elif curated and not (m_chg_origin and curated["name"].lower() in m_chg_origin.group(1).lower()) and not (expected_slot == "origin" and not is_modification and curated["name"].lower() in msg.lower() and "to " not in msg.lower()):
        state["destination"] = curated["name"]
        state["destination_id"] = curated["id"]
        updated["destination"] = curated["name"]
    elif expected_slot == "destination" and len(msg) >= 2 and not _detect_direct_question(msg):
        # Clean common prefixes ("I want to go to Paris", "take me to Munnar")
        cleaned = re.sub(r"^(?:i\s+want\s+to\s+(?:visit|go\s+to|explore)|take\s+me\s+to|let'?s\s+go\s+to|plan\s+a\s+trip\s+to|visit|explore|go\s+to)\s+", "", msg, flags=re.I).strip(" .!?")
        # Also trim trailing "from X" or "for N days"
        cleaned = re.split(r"\s+(?:from|for|in|with|starting)\s+", cleaned, maxsplit=1, flags=re.I)[0].strip(" .!?")
        if cleaned:
            state["destination"] = cleaned.title()
            state["destination_id"] = None
            updated["destination"] = state["destination"]

    # 2. Extract origin
    if "origin" not in updated:
        found_origin = _extract_origin_from_phrase(msg)
        if found_origin:
            state["origin"] = found_origin
            updated["origin"] = found_origin
        elif expected_slot == "origin" and not updated and len(msg) >= 2 and not _detect_direct_question(msg):
            cleaned = re.sub(r"^(?:i\s*am\s+from|from|starting\s+from|travelling\s+from|traveling\s+from)\s+", "", msg, flags=re.I).strip(" .!?")
            if cleaned:
                state["origin"] = cleaned.title()
                updated["origin"] = state["origin"]

    # 3. Extract dates / start-end range / duration
    parsed_range = parse_date_range(msg)
    days = parsed_range.get("duration_days") or _extract_days(msg)
    month = parsed_range.get("travel_month") or _extract_month(msg)
    if (parsed_range or days or month or (expected_slot == "dates" and len(msg) >= 2 and not _detect_direct_question(msg))) and "dates" not in updated:
        if parsed_range.get("start_date") or parsed_range.get("end_date"):
            state["start_date"] = parsed_range.get("start_date")
            state["end_date"] = parsed_range.get("end_date")
        elif prev_snapshot.get("dates") and (days or month):
            # User replaced old exact dates with a new month/duration -> clear stale exact dates
            state["start_date"] = None
            state["end_date"] = None
        if days:
            state["duration_days"] = days
        if month:
            state["travel_month"] = month
        if parsed_range.get("start_date") and parsed_range.get("end_date"):
            state["dates"] = f"{parsed_range['start_date']} to {parsed_range['end_date']} ({days} days)"
        elif days and is_modification and not month:
            state["dates"] = f"{days} days (updated)"
        else:
            state["dates"] = msg[:60].strip(" .!?")
        updated["dates"] = state["dates"]

    # 4. Extract travellers
    t_label, t_count = _extract_travellers(msg)
    if t_label:
        state["travellers"] = t_label
        state["traveller_count"] = t_count
        updated["travellers"] = t_label
    elif expected_slot == "travellers" and not updated and len(msg) >= 1 and not _detect_direct_question(msg):
        state["travellers"] = msg[:40].strip()
        state["traveller_count"] = 2
        updated["travellers"] = state["travellers"]

    # 5. Extract budget (+ explicit INR amount for feasibility check)
    explicit_inr = extract_budget_amount_inr(msg)
    b_label, b_tier = _extract_budget(msg)
    if explicit_inr:
        state["budget_amount_inr"] = explicit_inr
    elif b_label:
        # User picked a fresh tier (e.g. "Moderate") without a rupee cap -> clear stale explicit cap
        state["budget_amount_inr"] = None
    if b_label:
        state["budget"] = b_label
        state["budget_tier"] = b_tier
        updated["budget"] = b_label
    elif expected_slot == "budget" and not updated and len(msg) >= 2 and not _detect_direct_question(msg):
        state["budget"] = msg[:40].strip()
        state["budget_tier"] = "moderate"
        state["budget_amount_inr"] = None
        updated["budget"] = state["budget"]

    # 6. Extract interests
    interests = _extract_interests(msg)
    if interests:
        state["interests"] = interests
        updated["interests"] = interests
    elif expected_slot == "interests" and not updated and len(msg) >= 2 and not _detect_direct_question(msg):
        state["interests"] = msg[:60].strip()
        updated["interests"] = state["interests"]

    # 7. Extract travel style ("less hectic" maps to Relaxed & slow)
    if "less hectic" in low_msg or "easier pace" in low_msg or "not too rush" in low_msg:
        state["style"] = "Relaxed & slow"
        updated["style"] = state["style"]
    style = _extract_style(msg)
    if style and "style" not in updated:
        state["style"] = style
        updated["style"] = style
    elif expected_slot == "style" and not updated and len(msg) >= 2 and not _detect_direct_question(msg):
        state["style"] = msg[:40].strip()
        updated["style"] = state["style"]
        state["style"] = style
        updated["style"] = style
    elif expected_slot == "style" and not updated and len(msg) >= 2 and not _detect_direct_question(msg):
        state["style"] = msg[:40].strip()
        updated["style"] = state["style"]

    # Resolve profile + live snapshot if destination is known
    profile = None
    live_data = None
    if state.get("destination"):
        new_dest_low = state["destination"].strip().lower()
        if prev_dest and new_dest_low != prev_dest and "schedule" not in updated:
            # Destination changed — clear destination-specific day relaxations from the old trip
            state["relaxed_days"] = []
        profile, _ = resolve_destination_profile(state["destination"], state.get("destination_id"))
        state["destination"] = profile["name"]
        state["destination_id"] = profile["id"]
        live_data = build_live_snapshot(profile, state)

    # Track every slot that genuinely replaced an earlier user value (even without "change" keyword!)
    overwritten_fields = [
        k for k in SLOT_ORDER
        if prev_snapshot.get(k) and state.get(k) and str(prev_snapshot.get(k)).strip().lower() != str(state.get(k)).strip().lower()
    ]
    if overwritten_fields:
        is_modification = True
        for k in overwritten_fields:
            updated.setdefault(k, state[k])

    direct_intent = _detect_direct_question(msg, expected_slot)
    next_slot = _next_missing_slot(state)
    itinerary = None
    mode = "builtin_yuora"

    # Build itinerary early whenever destination is known so feasibility adjustments
    # can be explained immediately inside Yuora's conversational reply!
    if profile is not None:
        itinerary = build_itinerary(state, profile, live_data, lang)
    feasibility = (itinerary or {}).get("feasibility")
    feas_note = _format_feasibility_note(feasibility, lang) if (updated or is_modification or next_slot is None or direct_intent == "show_itinerary") else ""

    # Direct question handling (always truthful!)
    if direct_intent == "booking_honesty":
        reply = {
            "en": "I haven't booked any tickets, hotels, or transport — Travel Oracle isn't connected to a booking engine yet. I can help you plan everything clearly so you can book safely on official sites.",
            "hi": "मैंने कोई टिकट, होटल या वाहन बुक नहीं किया है — ट्रैवल ओरेकल अभी बुकिंग सिस्टम से जुड़ा नहीं है। मैं आपकी पूरी योजना तैयार कर सकती हूँ ताकि आप आधिकारिक वेबसाइट से बुकिंग कर सकें।",
            "te": "నేను ఏ టికెట్లు, హోటళ్లు లేదా రవాణా బుక్ చేయలేదు — ట్రావెల్ ఒరాకిల్ ప్రస్తుతం బుకింగ్ సిస్టమ్‌కు కనెక్ట్ కాలేదు. అధికారిక సైట్లలో సులభంగా బుక్ చేసుకునేలా నేను మీ ప్లాన్ సిద్ధం చేస్తాను.",
        }[lang]
    elif direct_intent == "traffic":
        tr = (live_data or {}).get("traffic") or {}
        if tr.get("available"):
            speed_part = f" (~{tr['current_speed_kmh']} km/h)" if tr.get("current_speed_kmh") is not None else ""
            tag = "estimated model" if tr.get("estimated") else "live"
            reply = {
                "en": f"According to Mappls World ({tag}), traffic near {profile['name']} is currently {tr.get('level', 'available')}{speed_part}. Open the Live Info tab for details and a route link.",
                "hi": f"Mappls World ({tag}) के अनुसार {profile['name']} के पास ट्रैफ़िक अभी {tr.get('level', 'उपलब्ध')}{speed_part} है। विवरण के लिए लाइव जानकारी टैब देखें।",
                "te": f"Mappls World ({tag}) ప్రకారం {profile['name']} వద్ద ట్రాఫిక్ ప్రస్తుతం {tr.get('level', 'అందుబాటులో ఉంది')}{speed_part}. మరిన్ని వివరాల కోసం లైవ్ ఇన్ఫో ట్యాబ్ చూడండి.",
            }[lang]
        else:
            reply = {
                "en": "I don't have a live traffic feed connected right now, so I won't guess road delays. Add MAPPLS_API_KEY in .env to enable Mappls World traffic, or check the Google Maps link in Live Info.",
                "hi": "अभी लाइव ट्रैफ़िक डेटा जुड़ा नहीं है, इसलिए मैं अनुमान नहीं लगाऊँगी। .env में MAPPLS_API_KEY जोड़ें या लाइव जानकारी टैब से Google Maps देखें।",
                "te": "ప్రస్తుతం లైవ్ ట్రాఫిక్ సమాచారం కనెక్ట్ కాలేదు, కాబట్టి నేను అంచనా చెప్పలేను. .envలో MAPPLS_API_KEY జోడించండి లేదా లైవ్ ఇన్ఫో ట్యాబ్‌లో Google Maps చూడండి.",
            }[lang]
    elif direct_intent == "weather" and live_data:
        w = live_data["weather"]
        if w.get("available"):
            cur = w["current"]
            reply = {
                "en": f"Right now in {profile['name']}, it's {cur['temp_c']}°C and {cur['condition'].lower()} with {cur['humidity_pct']}% humidity (live via Open-Meteo). Check the Live Info tab for the 7-day forecast!",
                "hi": f"अभी {profile['name']} में तापमान {cur['temp_c']}°C है और मौसम {cur['condition']} है (Open-Meteo से लाइव)। 7 दिन का पूर्वानुमान लाइव जानकारी टैब में देखें।",
                "te": f"ప్రస్తుతం {profile['name']}లో ఉష్ణోగ్రత {cur['temp_c']}°C మరియు వాతావరణం {cur['condition']}గా ఉంది (Open-Meteo లైవ్). 7 రోజుల ఫోర్‌కాస్ట్ లైవ్ ఇన్ఫో ట్యాబ్‌లో చూడండి!",
            }[lang]
        else:
            reply = w["note"]
    elif direct_intent == "safety" and live_data:
        di = live_data.get("date_insights") or {}
        sf = di.get("safety") or {}
        first_tip = (sf.get("tips") or ["Follow standard local safety guidance."])[0]
        reply = f"Safety tip for {profile['name']}: {first_tip} Emergency helpline: {sf.get('emergency', '112')}. See full seasonal safety notes inside Live Info!"
    elif direct_intent == "crowd" and live_data:
        di = live_data.get("date_insights") or {}
        cr = di.get("crowd") or {}
        reply = f"Expected crowd for {profile['name']} during your dates: {cr.get('level', 'Moderate')} ({cr.get('basis', 'estimated from previous years')}). {cr.get('tip', '')}"
    elif direct_intent == "best_time" and live_data:
        di = live_data.get("date_insights") or {}
        bt = di.get("best_time") or {}
        reply = f"Best time check for {profile['name']}: {bt.get('verdict', 'Good')}. {bt.get('reason', '')} Daily sweet spot: {bt.get('daily_best_time', '')}"
    elif direct_intent == "events" and live_data:
        ev = live_data["events"]
        if ev.get("seasonal_highlight"):
            reply = f"Live event feeds aren't connected, so I can't confirm today's ticketed shows. From the seasonal calendar for {profile['name']}: {ev['seasonal_highlight']}"
        else:
            reply = f"Live event and festival feeds aren't connected right now, so I won't invent dates. I recommend checking {profile['name']}'s official tourism calendar before you travel."
    elif direct_intent == "hidden_gems" and profile:
        gems = profile.get("hidden_gems") or []
        names = ", ".join(g["name"] for g in gems[:2])
        reply = f"For quieter corners in {profile['name']}, try {names}. I've highlighted why each is special inside your Itinerary tab!"
    elif direct_intent == "community" and profile:
        comm = profile.get("local_community") or []
        names = ", ".join(c["name"] for c in comm[:2])
        reply = f"Supporting local communities is at the heart of {profile['name']}! Don't miss {names}. Open the Local Community tab to see why each artisan spot is worth exploring."
    elif direct_intent == "food" and profile:
        dishes = ", ".join(f["dish"] for f in (profile.get("local_food") or [])[:3])
        reply = f"You'll love tasting {dishes} in {profile['name']}. Full local recommendations are waiting in your Itinerary tab."
    elif next_slot is None or direct_intent == "show_itinerary":
        # All 7 details collected (or user asked for itinerary / modified completed trip)
        if profile and itinerary:
            prefix = _confirm_prefix(updated, lang, is_mod=is_modification) if (updated and is_modification) else ""
            reply = _format_brief_schedule_reply(itinerary, lang=lang, feas_note=feas_note, prefix=prefix)
        else:
            reply = QUESTIONS["destination"][lang]
    else:
        prefix = _confirm_prefix(updated, lang, is_mod=is_modification)
        # If destination was just picked, add one warm short highlight line
        dest_note = ""
        if "destination" in updated and profile:
            dest_note = {
                "en": f"Known for {profile['tagline'].lower()}. ",
                "hi": "",
                "te": "",
            }[lang]
        # Warn about impractical constraints right away even mid-conversation!
        warn_part = f"{feas_note} " if feas_note else ""
        reply = prefix + dest_note + warn_part + QUESTIONS[next_slot][lang]

    # Also build preview itinerary once destination is known so tabs stay rich!
    if itinerary is None and profile is not None:
        itinerary = build_itinerary(state, profile, live_data, lang)

    # Redirect ALL conversational turns to Gemini/OpenAI whenever an API key is set in .env
    if os.environ.get("GEMINI_API_KEY", "").strip() or os.environ.get("OPENAI_API_KEY", "").strip():
        lang_name = "Hindi" if lang == "hi" else ("Telugu" if lang == "te" else "English")
        facts = [
            f"Destination: {state.get('destination') or 'not set'}",
            f"Origin: {state.get('origin') or 'not set'}",
            f"Dates: {state.get('dates') or 'not set'}",
            f"Travellers: {state.get('travellers') or 'not set'}",
            f"Budget: {state.get('budget') or 'not set'}",
            f"Interests: {state.get('interests') or 'not set'}",
            f"Travel style: {state.get('style') or 'not set'}",
        ]
        if live_data:
            w = live_data.get("weather") or {}
            if w.get("available"):
                c = w.get("current") or {}
                facts.append(f"Live weather: {c.get('temp_c')}°C, {c.get('condition')} (Open-Meteo)")
            tr = live_data.get("traffic") or {}
            if tr.get("available"):
                facts.append(f"Traffic ({tr.get('source')}): {tr.get('level')}, avg {tr.get('current_speed_kmh')} km/h")
            rt = live_data.get("route") or {}
            if rt.get("available"):
                facts.append(f"Route: {rt.get('distance_km')} km, {rt.get('duration_label')} ({rt.get('source')})")
        if feas_note:
            facts.append(f"Feasibility adjustment: {feas_note}")
        if next_slot is not None:
            goal = f"Confirm any newly provided details naturally, mention any feasibility adjustment if present, and ask ONLY this one follow-up question: {QUESTIONS[next_slot][lang]}"
        else:
            goal = "Summarize the budget-tailored trip plan with a concise brief day-wise schedule using the grounded draft below, explicitly state that further details will be continued in the Itinerary tab, and note that no bookings were made."
        sys_p = (
            "You are Yuora, the helpful AI travel friend of Travel Oracle. "
            "Motto: 'Explore More. Discover Deeper. Travel Smarter.' "
            f"Respond in {lang_name} using a warm, casual tone like a friendly guide. "
            "Style rules: "
            "1) Never repeat words like 'Wonderful' or 'Noted'; vary how every reply begins. "
            "2) Add light, clean humour only where it fits naturally — do not force a joke into every reply. "
            "3) Keep replies short and clear (1-3 conversational sentences) so humour never hides important info. "
            "4) Ask at most ONE question. Promote local artisans and small businesses when relevant. "
            "5) NEVER invent live events, prices, traffic, or availability, and NEVER claim bookings were made. "
            f"Trip context: {'; '.join(facts)}. "
            f"Task: {goal} "
            f"Grounded draft reply (preserve key facts & warnings): {reply}"
        )
        llm_out = optional_llm_reply(sys_p, msg)
        if llm_out:
            reply = llm_out
            mode = "llm_enhanced"

    # Keep spoken_text crisp & voice-friendly (allow room for brief schedule / feasibility note)
    if next_slot is None and itinerary and direct_intent is None:
        exp = itinerary.get("estimated_expenses") or {}
        cleaned_days = []
        for d in (itinerary.get("schedule") or [])[:4]:
            t_clean = re.sub(r"^Day\s+\d+:\s*", "", str(d.get("title") or ""))
            cleaned_days.append(f"Day {d['day']}: {t_clean}")
        day_heads = ", ".join(cleaned_days)
        spoken = {
            "en": f"All set! Your {itinerary['days']}-day {itinerary['destination']} plan fits your {itinerary['budget_tier']} budget (about ₹{int(exp.get('total_estimate') or 0):,}). Brief schedule: {day_heads}. Further details will be continued in the Itinerary tab.",
            "hi": f"सब तैयार है! आपकी {itinerary['days']} दिन की {itinerary['destination']} योजना आपके बजट में (~₹{int(exp.get('total_estimate') or 0):,}) है। आगे का पूरा विवरण Itinerary टैब में जारी रहेगा।",
            "te": f"అంతా సిద్ధమైంది! మీ {itinerary['days']} రోజుల {itinerary['destination']} ప్రణాళిక మీ బడ్జెట్‌లో (~₹{int(exp.get('total_estimate') or 0):,}) ఉంది. మరిన్ని పూర్తి వివరాలు Itinerary ట్యాబ్‌లో కొనసాగించబడతాయి.",
        }[lang]
        if feas_note:
            spoken = f"{spoken} {feas_note}"
    else:
        max_spoken = 420 if feas_note else 280
        spoken = reply if len(reply) <= max_spoken else reply[:max_spoken - 5].rsplit(" ", 1)[0] + "…"

    return {
        "reply": reply,
        "spoken_text": spoken,
        "language": lang,
        "trip_state": state,
        "next_slot": next_slot,
        "completed": next_slot is None,
        "modified": bool(is_modification and updated),
        "updated_fields": list(updated.keys()),
        "overwritten_fields": overwritten_fields,
        "feasibility": feasibility,
        "quick_chips": QUICK_CHIPS.get(next_slot, {}).get(lang, []) if next_slot else {
            "en": ["Change to 5 days", "Make Day 2 relaxed", "Lower my budget", "Did you book anything?"],
            "hi": ["5 दिन कर दो", "दिन 2 आरामदायक बनाओ", "बजट कम करो", "क्या बुकिंग हुई?"],
            "te": ["5 రోజులు చేయి", "రోజు 2 విశ్రాంతిగా ఉంచు", "బడ్జెట్ తగ్గించు", "బుకింగ్ అయిందా?"],
        }[lang],
        "itinerary": itinerary,
        "live_data": live_data,
        "destination_profile": profile,
        "mode": mode,
    }
