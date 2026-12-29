"""Date-range parsing & seasonal travel insights for Travel Oracle — Yuora.

Generates start/end-date-aware updates covering:
- Events & festivals (clearly labeled live vs. estimated from previous years' pattern)
- Crowd level estimate & practical timing tip
- Safety advisory (destination + season specific + official emergency helpline)
- Best time assessment (compares selected dates against ideal season + best daily hours)
- Overlapping live 7-day Open-Meteo forecast days (when dates fall within the live window)
"""

import re
from datetime import date, datetime, timedelta

MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

SHORT_MONTH_MAP = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}

# Peak tourist months per curated destination (based on typical previous-year patterns)
DEST_PEAK_MONTHS = {
    "jaipur": {1, 2, 10, 11, 12},
    "hyderabad": {10, 11, 12, 1, 2},
    "araku": {10, 11, 12, 1, 2},
    "tirupati": {9, 10, 12, 1, 5},
    "visakhapatnam": {10, 11, 12, 1, 2},
    "varanasi": {10, 11, 12, 1, 2, 3},
    "hampi": {10, 11, 12, 1, 2},
    "kochi": {8, 9, 11, 12, 1, 2},
    "goa": {11, 12, 1, 2},
    "kyoto": {3, 4, 5, 10, 11},
}

DEST_IDEAL_MONTHS = {
    "jaipur": {10, 11, 12, 1, 2, 3},
    "hyderabad": {10, 11, 12, 1, 2},
    "araku": {10, 11, 12, 1, 2},
    "tirupati": {9, 10, 11, 12, 1, 2},
    "visakhapatnam": {10, 11, 12, 1, 2, 3},
    "varanasi": {10, 11, 12, 1, 2, 3},
    "hampi": {10, 11, 12, 1, 2},
    "kochi": {10, 11, 12, 1, 2, 3},
    "goa": {11, 12, 1, 2},
    "kyoto": {3, 4, 5, 10, 11},
}

DEST_CAUTION_MONTHS = {
    "jaipur": {4, 5, 6},
    "hyderabad": {4, 5},
    "araku": {7, 8},
    "tirupati": {4, 5},
    "visakhapatnam": {5, 6, 10},
    "varanasi": {5, 6, 7, 8},
    "hampi": {4, 5, 6},
    "kochi": {6, 7},
    "goa": {6, 7, 8},
    "kyoto": {7, 8},
}

DEST_SAFETY_BASE = {
    "jaipur": [
        "Carry sun protection & water in forts; stick to licensed e-rickshaws or app cabs after dusk.",
        "Agree on rickshaw fares upfront in narrow Old City bazaars and keep valuables secure in busy markets.",
    ],
    "araku": [
        "Ananthagiri ghat roads can get foggy — avoid fast night driving and use experienced local drivers.",
        "Carry light woollens for early mornings and keep offline maps handy in hill stretches.",
    ],
    "tirupati": [
        "Book darshan only via official ttdevasthanams.ap.gov.in — avoid unauthorized agents.",
        "Follow official queue guidelines and stay hydrated on Tirumala hill walkways.",
    ],
    "varanasi": [
        "Use only licensed river boats and wear life jackets during sunrise/evening Ganga rides.",
        "Keep belongings close inside crowded Dashashwamedh Ghat lanes during evening Aarti.",
    ],
    "goa": [
        "Follow lifeguard flags carefully before swimming — rip currents occur on several beaches.",
        "Helmets and valid driving licenses are mandatory if renting scooters; avoid riding after dark on unfamiliar village roads.",
    ],
    "kyoto": [
        "Follow local signage and photography etiquette in Gion & shrine precincts.",
        "Check typhoon/weather advisories during late summer and keep IC transit card topped up.",
    ],
}


def _safe_date(y: int, m: int, d: int) -> date | None:
    try:
        return date(y, m, d)
    except ValueError:
        return None


def _infer_year(month: int, day: int, ref: date) -> int:
    cand = _safe_date(ref.year, month, day)
    if cand and cand >= ref - timedelta(days=2):
        return ref.year
    return ref.year + 1


def parse_date_range(text: str, ref_date: date | None = None) -> dict:
    """Parse start_date and end_date (ISO strings) from natural user text."""
    if not text:
        return {}
    ref = ref_date or date.today()
    low = text.lower()

    # 1. Explicit ISO dates: 2027-01-15 to 2027-01-19
    iso_hits = re.findall(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b", low)
    if iso_hits:
        d1 = _safe_date(int(iso_hits[0][0]), int(iso_hits[0][1]), int(iso_hits[0][2]))
        d2 = _safe_date(int(iso_hits[1][0]), int(iso_hits[1][1]), int(iso_hits[1][2])) if len(iso_hits) >= 2 else None
        if d1:
            if d2 and d2 < d1:
                d1, d2 = d2, d1
            dur = (d2 - d1).days + 1 if d2 else None
            return {
                "start_date": d1.isoformat(),
                "end_date": d2.isoformat() if d2 else None,
                "duration_days": max(1, min(14, dur)) if dur else None,
                "travel_month": d1.month,
            }

    # 2. Month-name + day pairs: "Jan 15 to Jan 19", "15 Jan to 19 Feb 2027", "January 15 - 19"
    mon_pat = r"(january|february|march|april|may|june|july|august|september|sept|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)"
    # Pattern A: "15 Jan (2027) to 19 Feb (2027)"
    m_pair_a = re.search(
        rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+{mon_pat}(?:\s+(20\d{{2}}))?\s*(?:to|-|–|until|till)\s*(\d{{1,2}})(?:st|nd|rd|th)?\s+{mon_pat}(?:\s+(20\d{{2}}))?\b",
        low,
    )
    if m_pair_a:
        day1, m1_s, y1_s, day2, m2_s, y2_s = m_pair_a.groups()
        m1, m2 = SHORT_MONTH_MAP[m1_s], SHORT_MONTH_MAP[m2_s]
        y1 = int(y1_s) if y1_s else _infer_year(m1, int(day1), ref)
        y2 = int(y2_s) if y2_s else (y1 + 1 if m2 < m1 else y1)
        d1 = _safe_date(y1, m1, int(day1))
        d2 = _safe_date(y2, m2, int(day2))
        if d1 and d2:
            if d2 < d1:
                d1, d2 = d2, d1
            return {
                "start_date": d1.isoformat(),
                "end_date": d2.isoformat(),
                "duration_days": max(1, min(14, (d2 - d1).days + 1)),
                "travel_month": d1.month,
            }

    # Pattern B: "Jan 15 to Jan 19 (2027)" or "Jan 15 - 19"
    m_pair_b = re.search(
        rf"\b{mon_pat}\s+(\d{{1,2}})(?:st|nd|rd|th)?(?:\s*,?\s*(20\d{{2}}))?\s*(?:to|-|–|until|till)\s*(?:{mon_pat}\s+)?(\d{{1,2}})(?:st|nd|rd|th)?(?:\s*,?\s*(20\d{{2}}))?\b",
        low,
    )
    if m_pair_b:
        m1_s, day1, y1_s, m2_s, day2, y2_s = m_pair_b.groups()
        m1 = SHORT_MONTH_MAP[m1_s]
        m2 = SHORT_MONTH_MAP[m2_s] if m2_s else m1
        y1 = int(y1_s) if y1_s else _infer_year(m1, int(day1), ref)
        y2 = int(y2_s) if y2_s else (y1 + 1 if m2 < m1 else y1)
        d1 = _safe_date(y1, m1, int(day1))
        d2 = _safe_date(y2, m2, int(day2))
        if d1 and d2:
            if d2 < d1:
                d1, d2 = d2, d1
            return {
                "start_date": d1.isoformat(),
                "end_date": d2.isoformat(),
                "duration_days": max(1, min(14, (d2 - d1).days + 1)),
                "travel_month": d1.month,
            }

    return {}


def _parse_iso(s: str | None) -> date | None:
    if not s or not isinstance(s, str):
        return None
    m = re.match(r"^\s*(20\d{2})-(\d{1,2})-(\d{1,2})\s*$", s)
    if not m:
        return None
    return _safe_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))


def _months_spanned(start_d: date | None, end_d: date | None, fallback_month: int) -> list[int]:
    if not start_d:
        return [fallback_month]
    if not end_d or end_d < start_d:
        return [start_d.month]
    months = []
    cur = date(start_d.year, start_d.month, 1)
    last = date(end_d.year, end_d.month, 1)
    while cur <= last and len(months) < 12:
        if cur.month not in months:
            months.append(cur.month)
        if cur.month == 12:
            cur = date(cur.year + 1, 1, 1)
        else:
            cur = date(cur.year, cur.month + 1, 1)
    return months or [fallback_month]


def _has_weekend(start_d: date | None, end_d: date | None) -> bool:
    if not start_d or not end_d:
        return False
    cur = start_d
    steps = 0
    while cur <= end_d and steps < 31:
        if cur.weekday() in (5, 6):
            return True
        cur += timedelta(days=1)
        steps += 1
    return False


def build_date_insights(profile: dict, trip_state: dict, weather: dict | None = None, events_live_connected: bool = False) -> dict:
    """Build transparent date-specific updates: events, crowd, safety, best time, forecast overlap."""
    dest_id = profile.get("id", "")
    country = (profile.get("country") or "").lower()

    start_d = _parse_iso(trip_state.get("start_date"))
    end_d = _parse_iso(trip_state.get("end_date"))
    if start_d and end_d and end_d < start_d:
        start_d, end_d = end_d, start_d

    fallback_month = int(trip_state.get("travel_month") or (start_d.month if start_d else date.today().month))
    fallback_month = max(1, min(12, fallback_month))
    months = _months_spanned(start_d, end_d, fallback_month)
    days = (end_d - start_d).days + 1 if (start_d and end_d) else int(trip_state.get("duration_days") or profile.get("default_days") or 3)

    if start_d and end_d:
        window_label = f"{start_d.strftime('%d %b %Y')} → {end_d.strftime('%d %b %Y')} ({days} day{'s' if days != 1 else ''})"
    elif start_d:
        window_label = f"Starting {start_d.strftime('%d %b %Y')} ({days} days)"
    else:
        month_labels = ", ".join(MONTH_NAMES[m] for m in months)
        window_label = f"{month_labels} ({days} day{'s' if days != 1 else ''}) — set exact start/end dates for daily checks"

    # 1. Events & Updates for all spanned months (honestly labeled!)
    seasonal_map = profile.get("seasonal_events") or {}
    events_list = []
    for m in months:
        note = seasonal_map.get(m) or seasonal_map.get(str(m))
        if note:
            events_list.append({
                "month": MONTH_NAMES[m],
                "title": note,
                "source_type": "live" if events_live_connected else "previous_years_estimate",
                "badge": "Live Event Feed" if events_live_connected else "Est. from Previous Years",
            })

    # 2. Match live Open-Meteo 7-day forecast days overlapping selected dates
    forecast_overlap = []
    if weather and weather.get("available") and start_d:
        end_match = end_d or (start_d + timedelta(days=max(0, days - 1)))
        for fc in weather.get("forecast_7day") or []:
            fd = _parse_iso(fc.get("date"))
            if fd and start_d <= fd <= end_match:
                forecast_overlap.append(fc)

    # 3. Crowd estimate (previous years' seasonal pattern + weekend boost)
    peak_set = DEST_PEAK_MONTHS.get(dest_id, {10, 11, 12, 1, 2})
    caution_set = DEST_CAUTION_MONTHS.get(dest_id, {6, 7})
    has_wknd = _has_weekend(start_d, end_d)
    if any(m in peak_set for m in months):
        crowd_level = "High / Peak"
        crowd_tone = "warn"
        crowd_tip = (
            "Popular travel season — book accommodation and intercity rail/flights directly early. "
            "Visit major monuments before 8:30 AM for calmer photos and shorter lines."
        )
    elif any(m in caution_set for m in months):
        crowd_level = "Low / Quiet"
        crowd_tone = "live"
        crowd_tip = "Fewer tourists and calmer lanes — ideal for relaxed travellers who plan around midday heat or rain showers."
    else:
        crowd_level = "Moderate"
        crowd_tone = "fallback"
        crowd_tip = "Comfortable balance of atmosphere and space. Weekdays are noticeably quieter than Saturdays/Sundays."
    if has_wknd and crowd_level != "High / Peak":
        crowd_tip += " Note: your dates include a weekend, so expect busier evening markets & viewpoints."
    elif has_wknd:
        crowd_tip += " Weekend dates can add extra queue time at headline attractions."

    # 4. Best time assessment
    ideal_set = DEST_IDEAL_MONTHS.get(dest_id, {10, 11, 12, 1, 2})
    if all(m in ideal_set for m in months):
        best_verdict = "Ideal Season"
        best_tone = "live"
        best_reason = f"Your selected period matches {profile['name']}'s best travel window ({profile.get('best_months', 'pleasant season')})."
    elif any(m in caution_set for m in months):
        best_verdict = "Weather Caution / Off-Peak"
        best_tone = "warn"
        best_reason = f"These dates fall outside {profile['name']}'s ideal window ({profile.get('best_months', 'cooler months')}) — plan around heat or monsoon rain."
    else:
        best_verdict = "Good / Shoulder Season"
        best_tone = "fallback"
        best_reason = f"Pleasant transitional period near {profile['name']}'s peak window ({profile.get('best_months', 'check seasonal weather')})."

    # Practical best-time-of-day guidance based on season
    if any(m in (4, 5, 6) for m in months) and "japan" not in country:
        daily_best_time = "Early mornings (6:00–9:30 AM) & evenings (after 5:00 PM). Rest indoors midday."
    elif any(m in (7, 8, 9) for m in months) and "japan" not in country:
        daily_best_time = "Mornings for outdoor views; keep afternoon buffers for monsoon showers & misty viewpoints."
    else:
        daily_best_time = "Sunrise (6:00–8:30 AM) for quiet landmarks & golden hour (4:30–6:00 PM) for viewpoints."

    # 5. Safety advisory (destination + season + emergency number)
    safety_tips = list(DEST_SAFETY_BASE.get(dest_id, [
        "Use registered local transport or official transit apps, especially after dark.",
        "Keep digital copies of ID/tickets and confirm attraction hours locally before departure.",
    ]))
    if any(m in (6, 7, 8, 9) for m in months) and "japan" not in country:
        safety_tips.append("Monsoon advisory: watch for slippery stone steps, fog on ghat roads, and local rain alerts.")
    if any(m in (4, 5) for m in months) and "japan" not in country:
        safety_tips.append("Heat safety: carry electrolytes, sunscreen, and a hat; limit steep climbs between 12 PM and 4 PM.")
    if any(m in (12, 1) for m in months) and dest_id in ("jaipur", "varanasi", "araku"):
        safety_tips.append("Winter visibility tip: early-morning fog can delay trains/flights and hill roads — add buffer time.")
    if any(m in peak_set for m in months) and dest_id in ("tirupati", "varanasi"):
        safety_tips.append("High pilgrimage crowd tip: agree on a family meeting point and follow official police/temple signage.")

    emergency_number = "110 (Police) / 119 (Ambulance & Fire)" if "japan" in country else "112 (India National Emergency Helpline)"

    return {
        "selected_window": {
            "start_date": start_d.isoformat() if start_d else None,
            "end_date": end_d.isoformat() if end_d else None,
            "duration_days": days,
            "months": [MONTH_NAMES[m] for m in months],
            "label": window_label,
            "has_exact_dates": bool(start_d and end_d),
            "includes_weekend": has_wknd,
        },
        "data_basis": "Live 7-day forecast overlap + previous years' seasonal pattern" if forecast_overlap else "Estimated from previous years' seasonal pattern (no live event/crowd feed connected)",
        "events_and_updates": events_list,
        "forecast_overlap": forecast_overlap,
        "crowd": {
            "level": crowd_level,
            "tone": crowd_tone,
            "basis": "Estimated from previous years' pattern",
            "tip": crowd_tip,
        },
        "safety": {
            "tips": safety_tips,
            "emergency": emergency_number,
        },
        "best_time": {
            "verdict": best_verdict,
            "tone": best_tone,
            "ideal_window": profile.get("best_months", "Check local climate"),
            "reason": best_reason,
            "daily_best_time": daily_best_time,
        },
    }
