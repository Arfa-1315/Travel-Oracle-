"""Trip Feasibility Checker & Auto-Adjuster for Travel Oracle — Yuora.

Detects impractical user constraints (tight budgets, impossible road distance vs.
trip duration, same origin/destination, extreme off-season heat/monsoon, overly
packed family/short schedules, past dates, or oversized durations) and:
1. Explains the problem clearly and politely.
2. Automatically adjusts the itinerary schedule & pacing to stay practical.
"""

from datetime import date
import re


def extract_budget_amount_inr(text: str) -> int | None:
    """Extract an explicit rupee budget figure if mentioned (e.g. '₹4000', '5k', '10,000')."""
    if not text:
        return None
    low = text.lower()
    m = re.search(r"(?:₹|rs\.?|inr)?\s*(\d{1,3}(?:,\d{3})+|\d{3,6})\s*(k|thousand|హజార్|हजार)?\b", low)
    if not m:
        return None
    # Avoid accidentally treating years like 2026 / 2027 as rupee budgets
    raw_digits = m.group(1).replace(",", "")
    val = int(raw_digits)
    has_currency = bool(re.search(r"(?:₹|rs\.?|inr|rupee|rupees|budget|total|under|max)", low))
    has_k = bool(m.group(2))
    if has_k:
        val *= 1000
    if not has_currency and not has_k:
        return None
    if not has_k and 2024 <= val <= 2035 and not re.search(r"(?:₹|rs\.?|inr|rupee)", low):
        return None
    return val if val >= 500 else None


def evaluate_and_adjust(
    trip_state: dict,
    profile: dict,
    route: dict | None = None,
) -> dict:
    """Check trip practicality and return adjustment directives + user-facing advisories."""
    days = int(trip_state.get("duration_days") or profile.get("default_days") or 3)
    days = max(1, min(14, days))
    pax = int(trip_state.get("traveller_count") or 2)
    pax = max(1, min(30, pax))
    tier = trip_state.get("budget_tier") or "moderate"
    style = trip_state.get("style") or "Balanced"
    rates = profile.get("budget_per_person_per_day_inr") or {"budget": 1800, "moderate": 4000, "comfort": 9000}

    issues: list[dict] = []
    directives = {
        "effective_tier": tier,
        "effective_style": style,
        "day1_arrival_only": False,
        "shift_indoors_midday": False,
        "weather_mode": None,      # "heat" | "monsoon"
        "staycation_mode": False,
        "budget_saving_mode": False,
        "relaxed_day_override": trip_state.get("relaxed_days") or [],
    }

    # 1. Explicit budget feasibility check
    explicit_budget = trip_state.get("budget_amount_inr")
    if not explicit_budget and trip_state.get("budget"):
        explicit_budget = extract_budget_amount_inr(trip_state["budget"])
    min_daily = int(rates.get("budget", 1800))
    min_total = min_daily * days * pax
    if explicit_budget and explicit_budget < min_total * 0.9:
        shortfall = min_total - explicit_budget
        suggested_days = max(1, int(explicit_budget // max(1, min_daily * pax)))
        issues.append({
            "type": "tight_budget",
            "severity": "warn",
            "title": "Budget is tighter than typical trip costs",
            "problem": (
                f"₹{explicit_budget:,} for {pax} traveller(s) over {days} day(s) is about ₹{shortfall:,} below "
                f"the typical budget-friendly minimum (~₹{min_total:,}, ~₹{min_daily:,}/person/day)."
            ),
            "adjustment": (
                f"Switched your plan to Budget-Friendly mode (free heritage walks, public transit, local thalis & guesthouses). "
                + (f"Consider shortening to {suggested_days} day(s) or raising the budget to ~₹{min_total:,}." if suggested_days < days else f"Plan for at least ~₹{min_total:,} for comfort.")
            ),
        })
        directives["effective_tier"] = "budget"
        directives["budget_saving_mode"] = True

    # 2. Same origin & destination -> Staycation mode
    origin = (trip_state.get("origin") or "").strip()
    dest_name = (profile.get("name") or "").strip()
    if origin and dest_name and origin.lower() == dest_name.lower():
        issues.append({
            "type": "same_city",
            "severity": "info",
            "title": "Starting city matches destination (Staycation)",
            "problem": f"You listed {origin} as both your starting location and destination.",
            "adjustment": "Adjusted Day 1 to skip intercity travel and focus on local hidden gems, cafés, and artisan neighborhoods right in town.",
        })
        directives["staycation_mode"] = True

    # 3. Distance vs. trip duration feasibility check
    if route and route.get("available") and not directives["staycation_mode"]:
        dist_km = float(route.get("distance_km") or 0)
        mode = route.get("mode") or "driving"
        if mode != "air_estimate":
            if dist_km >= 500 and days <= 1:
                issues.append({
                    "type": "distance_vs_time",
                    "severity": "warn",
                    "title": "Too much road travel for a 1-day trip",
                    "problem": f"{round(dist_km)} km by road from {route.get('origin')} to {dest_name} takes ~{route.get('duration_label')} each way — leaving almost no sightseeing time.",
                    "adjustment": "Changed your schedule to highlight only must-see core stops (no distant detours) and recommend flying or extending to at least 3 days.",
                })
                directives["day1_arrival_only"] = True
                directives["effective_style"] = "Relaxed & slow"
            elif dist_km >= 950 and days <= 2:
                issues.append({
                    "type": "distance_vs_time",
                    "severity": "warn",
                    "title": "Very long journey for 2 days",
                    "problem": f"{round(dist_km)} km from {route.get('origin')} to {dest_name} takes ~{route.get('duration_label')} by road.",
                    "adjustment": "Rebuilt Day 1 around arrival + one light evening highlight (no rushed marathon), and recommend taking a flight or overnight train (or adding 1–2 days).",
                })
                directives["day1_arrival_only"] = True
        elif days <= 2:
            issues.append({
                "type": "international_short",
                "severity": "warn",
                "title": "Short trip for a long-haul flight",
                "problem": f"{round(dist_km)} km between {route.get('origin')} and {dest_name} involves long flights and airport transit.",
                "adjustment": "Adjusted Day 1 to be light (recovery & nearby neighborhood walk) and recommend 4–5 days for a comfortable experience.",
            })
            directives["day1_arrival_only"] = True

    # 4. Packed pace with family / large group / 1-day trip
    if "active" in style.lower() and (pax >= 6 or days == 1):
        issues.append({
            "type": "pace_mismatch",
            "severity": "info",
            "title": "Packed schedule adjusted for comfort",
            "problem": f"An 'Active exploration' pace can get tiring for {pax} traveller(s) over {days} day(s).",
            "adjustment": "Automatically eased the schedule to a Balanced pace with built-in rest & meal breaks so everyone enjoys the trip.",
        })
        directives["effective_style"] = "Balanced"

    # 5. Extreme seasonal weather adjustment (heat / monsoon)
    month = int(trip_state.get("travel_month") or date.today().month)
    dest_id = profile.get("id", "")
    country = (profile.get("country") or "").lower()
    if "japan" not in country:
        if month in (4, 5) and dest_id in ("jaipur", "hyderabad", "tirupati", "hampi", "varanasi"):
            issues.append({
                "type": "extreme_heat",
                "severity": "warn",
                "title": "Peak summer heat expected",
                "problem": f"{profile['name']} typically experiences intense afternoon heat in April–May.",
                "adjustment": "Shifted outdoor forts/temples to early morning and golden hour, and moved museums/craft workshops into shaded afternoon slots.",
            })
            directives["shift_indoors_midday"] = True
            directives["weather_mode"] = "heat"
        elif month in (6, 7, 8) and dest_id in ("goa", "kochi", "araku"):
            issues.append({
                "type": "heavy_monsoon",
                "severity": "warn",
                "title": "Heavy monsoon season advisory",
                "problem": f"{profile['name']} typically receives heavy rain during June–August, which can affect beaches, viewpoints, and ghat roads.",
                "adjustment": "Moved outdoor views to morning slots and scheduled indoor artisan/cultural stops in the afternoon with flexible buffer time.",
            })
            directives["shift_indoors_midday"] = True
            directives["weather_mode"] = "monsoon"

    # 6. Over-long trip for compact destinations
    default_d = int(profile.get("default_days") or 3)
    if days > max(7, default_d + 4):
        issues.append({
            "type": "long_stay_compact",
            "severity": "info",
            "title": "Longer stay than typical for this destination",
            "problem": f"Most travellers cover {profile['name']}'s highlights comfortably in {default_d}–{default_d + 2} days (you picked {days}).",
            "adjustment": "Generated a relaxed 7-day core plan — you can spend the extra days on slow craft workshops or nearby regional day trips.",
        })

    # 7. Past start date check
    sd_raw = trip_state.get("start_date")
    if sd_raw:
        try:
            y, m, d = [int(x) for x in str(sd_raw).split("-")]
            if date(y, m, d) < date.today():
                issues.append({
                    "type": "past_date",
                    "severity": "info",
                    "title": "Selected start date is in the past",
                    "problem": f"Your start date ({sd_raw}) has already passed.",
                    "adjustment": "Keeping your plan ready using typical seasonal patterns — update your Start Date in Journey Brief or Live Info for upcoming weather.",
                })
        except Exception:
            pass

    return {
        "has_issues": len(issues) > 0,
        "issues": issues,
        "directives": directives,
    }
