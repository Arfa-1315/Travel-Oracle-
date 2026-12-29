"""Keyless live data connectors & optional LLM config helpers for Travel Oracle — Yuora.

All external calls use short timeouts, in-memory TTL caching, and graceful failure.
This module NEVER invents live events, prices, traffic conditions, or availability.
"""

import json
import math
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

USER_AGENT = "TravelOracleYuora/1.0 (https://travel-oracle.local; educational tourism guide)"
_CACHE: dict[str, tuple[float, object]] = {}


def load_dotenv(path: str) -> None:
    """Minimal zero-dependency .env loader."""
    if not path or not os.path.isfile(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if not s or s.startswith("#") or "=" not in s:
                    continue
                k, v = s.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and k not in os.environ:
                    os.environ[k] = v
    except OSError:
        pass


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _probe_url(url: str, timeout: float = 2.5) -> bool:
    """Lightweight HEAD/GET reachability probe returning True on HTTP 2xx/3xx."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= getattr(resp, "status", 200) < 400
    except Exception:
        return False


def check_fallback_health(ttl: int = 120, force_refresh: bool = False) -> dict:
    """TTL-cached reachability check for keyless fallback providers (OSRM, Nominatim, Open-Meteo, Wikipedia)."""
    cache_key = "health:fallbacks"
    now = time.time()
    if not force_refresh:
        cached = _CACHE.get(cache_key)
        if cached and cached[0] > now:
            return cached[1]

    probes = {
        "osrm": "https://router.project-osrm.org/route/v1/driving/78.4867,17.3850;78.4967,17.3950?overview=false",
        "nominatim": "https://nominatim.openstreetmap.org/status.php?format=json",
        "open_meteo": "https://api.open-meteo.com/v1/forecast?latitude=17.38&longitude=78.48&current=temperature_2m",
        "wikipedia": "https://en.wikipedia.org/api/rest_v1/page/summary/India",
    }
    results = {name: _probe_url(url, timeout=2.5) for name, url in probes.items()}
    result = {
        **results,
        "checked_at": utc_now_iso(),
        "ttl_seconds": ttl,
    }
    _CACHE[cache_key] = (now + ttl, result)
    return result


def get_api_config_status(check_health: bool = True) -> dict:
    gemini = bool(os.environ.get("GEMINI_API_KEY", "").strip())
    openai = bool(os.environ.get("OPENAI_API_KEY", "").strip())
    mappls = bool(os.environ.get("MAPPLS_API_KEY", "").strip())
    tomtom = bool(os.environ.get("TOMTOM_API_KEY", "").strip())
    gplaces = bool(os.environ.get("GOOGLE_PLACES_API_KEY", "").strip())
    events_key = bool(os.environ.get("EVENTS_API_KEY", "").strip())
    traffic_connected = mappls or tomtom

    force_connected = os.environ.get("UI_SHOW_FALLBACK_AS_CONNECTED", "false").strip().lower() in ("1", "true", "yes", "on")
    display_mode = "force_connected_badge" if force_connected else "honest_fallback"

    health = check_fallback_health() if check_health else {
        "osrm": True, "nominatim": True, "open_meteo": True, "wikipedia": True,
        "checked_at": utc_now_iso(), "ttl_seconds": 120,
    }
    osrm_ok = bool(health.get("osrm"))

    def _fallback_badge_and_tone(is_reachable: bool, force_label: str = "Connected") -> tuple[str, str]:
        if force_connected:
            return force_label, ("live" if is_reachable else "warn")
        if is_reachable:
            return "Connected · Free Fallback", "live"
        return "Fallback Offline", "warn"

    traffic_badge, traffic_tone = ("Connected", "live") if traffic_connected else _fallback_badge_and_tone(osrm_ok)
    hours_badge, hours_tone = ("Connected", "live") if gplaces else _fallback_badge_and_tone(True)
    events_badge, events_tone = ("Connected", "live") if events_key else _fallback_badge_and_tone(True)

    return {
        "gemini_configured": gemini,
        "openai_configured": openai,
        "mappls_configured": mappls,
        "tomtom_configured": tomtom,
        "google_places_configured": gplaces,
        "events_configured": events_key,
        "ui_show_fallback_as_connected": force_connected,
        "fallback_mode": display_mode,
        "fallback_health": health,
        "llm_mode": "gemini" if gemini else ("openai" if openai else "builtin_yuora"),
        "live_apis": [
            {
                "name": "Open-Meteo Weather",
                "status": "keyless_ready",
                "badge": "Connected" if health.get("open_meteo") else "Unreachable",
                "tone": "live" if health.get("open_meteo") else "warn",
                "mode": "keyless_live",
                "reachable": bool(health.get("open_meteo")),
                "requires_key": False,
                "hint": "Active free keyless weather & 7-day forecast feed.",
            },
            {
                "name": "OpenStreetMap Nominatim",
                "status": "keyless_ready",
                "badge": "Connected" if health.get("nominatim") else "Unreachable",
                "tone": "live" if health.get("nominatim") else "warn",
                "mode": "keyless_live",
                "reachable": bool(health.get("nominatim")),
                "requires_key": False,
                "hint": "Active free keyless place search & geocoding.",
            },
            {
                "name": "OSRM Road Routing",
                "status": "keyless_ready",
                "badge": "Connected" if osrm_ok else "Unreachable",
                "tone": "live" if osrm_ok else "warn",
                "mode": "keyless_live",
                "reachable": osrm_ok,
                "requires_key": False,
                "hint": "Active free keyless road distance & free-flow drive duration.",
            },
            {
                "name": "Wikipedia REST & Commons",
                "status": "keyless_ready",
                "badge": "Connected" if health.get("wikipedia") else "Unreachable",
                "tone": "live" if health.get("wikipedia") else "warn",
                "mode": "keyless_live",
                "reachable": bool(health.get("wikipedia")),
                "requires_key": False,
                "hint": "Active free keyless summaries & nearby attraction discovery.",
            },
            {
                "name": "Live Traffic Feed (Mappls / TomTom)",
                "status": "connected" if traffic_connected else "fallback_active",
                "badge": traffic_badge,
                "tone": traffic_tone,
                "mode": "live_key" if traffic_connected else "fallback",
                "reachable": traffic_connected or osrm_ok,
                "fallback_provider": "OSRM routing + Google Maps live traffic link",
                "env_vars": ["MAPPLS_API_KEY", "TOMTOM_API_KEY"],
                "requires_key": False,
                "hint": (
                    "Connected via MAPPLS_API_KEY (Mappls World)."
                    if mappls
                    else (
                        "Connected via TOMTOM_API_KEY (TomTom Traffic)."
                        if tomtom
                        else (
                            f"Free fallback {'reachable' if osrm_ok else 'currently unreachable'}: using OSRM free-flow routing + Google Maps live traffic link. "
                            "Add MAPPLS_API_KEY or TOMTOM_API_KEY in .env for in-app live speeds."
                        )
                    )
                ),
            },
            {
                "name": "Live Hours & Status (Google Places)",
                "status": "connected" if gplaces else "fallback_active",
                "badge": hours_badge,
                "tone": hours_tone,
                "mode": "live_key" if gplaces else "fallback",
                "reachable": True,
                "fallback_provider": "Curated typical hours + official tourism portals",
                "env_vars": ["GOOGLE_PLACES_API_KEY"],
                "requires_key": False,
                "hint": (
                    "Connected via GOOGLE_PLACES_API_KEY (Google Places live hours)."
                    if gplaces
                    else "Free fallback active: curated typical hours + official tourism & Google Maps verification links. Add GOOGLE_PLACES_API_KEY in .env for real-time open/closed status."
                ),
            },
            {
                "name": "Live Events & Tickets",
                "status": "connected" if events_key else "fallback_active",
                "badge": events_badge,
                "tone": events_tone,
                "mode": "live_key" if events_key else "fallback",
                "reachable": True,
                "fallback_provider": "Seasonal festival calendar + live event search link",
                "env_vars": ["EVENTS_API_KEY"],
                "requires_key": False,
                "hint": (
                    "Connected via EVENTS_API_KEY; pairing with seasonal calendar & official event links."
                    if events_key
                    else "Free fallback active: curated seasonal festival estimates (previous years' data) + direct live event calendar link. Add EVENTS_API_KEY in .env for live ticket feeds."
                ),
            },
            {
                "name": "Hotel & Transport Bookings",
                "status": "fallback_active",
                "badge": "Official Portals",
                "tone": "fallback",
                "mode": "fallback",
                "reachable": True,
                "fallback_provider": "IRCTC, APSRTC, APTDC/TTD & official state tourism portals",
                "requires_key": False,
                "hint": "Links directly to official portals for live rates & safe booking — Yuora never claims to make unverified bookings.",
            },
        ],
    }


def fetch_json(url: str, timeout: float = 5.0, ttl: int = 900, headers: dict | None = None):
    """Cached HTTP GET returning parsed JSON or None on failure."""
    now = time.time()
    cached = _CACHE.get(url)
    if cached and cached[0] > now:
        return cached[1]
    req_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        _CACHE[url] = (now + ttl, data)
        return data
    except Exception:
        return None


def post_json(url: str, payload: dict, timeout: float = 12.0, headers: dict | None = None):
    req_headers = {
        "User-Agent": USER_AGENT,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if headers:
        req_headers.update(headers)
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=req_headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return r * (2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)))


def geocode_place(query: str) -> dict | None:
    """Resolve any place name worldwide using OpenStreetMap Nominatim."""
    q = (query or "").strip()
    if len(q) < 2:
        return None
    params = urllib.parse.urlencode(
        {"q": q, "format": "json", "addressdetails": "1", "limit": "1"}
    )
    raw = fetch_json(f"https://nominatim.openstreetmap.org/search?{params}", timeout=5.0, ttl=3600)
    if not raw or not isinstance(raw, list):
        return None
    item = raw[0]
    try:
        lat = float(item["lat"])
        lon = float(item["lon"])
    except (KeyError, ValueError, TypeError):
        return None
    addr = item.get("address") or {}
    name = (item.get("name") or item.get("display_name", "").split(",")[0]).strip()
    region = addr.get("state") or addr.get("county") or addr.get("city") or ""
    country = addr.get("country") or ""
    return {
        "name": name,
        "display_name": item.get("display_name", name),
        "region": region,
        "country": country,
        "lat": lat,
        "lon": lon,
        "source": "OpenStreetMap Nominatim",
    }


def suggest_places(query: str, curated_list: list[dict]) -> list[dict]:
    q = (query or "").strip()
    if len(q) < 2:
        return []
    ql = q.lower()
    results = []
    seen = set()
    for d in curated_list:
        hay = " ".join([d["name"], d.get("region", ""), d.get("country", "")] + d.get("aliases", [])).lower()
        if ql in hay:
            seen.add(d["name"].lower())
            results.append(
                {
                    "name": d["name"],
                    "subtitle": f"{d['region']}, {d['country']} · Curated guide",
                    "source": "curated",
                }
            )
    if len(results) < 6:
        params = urllib.parse.urlencode(
            {"q": q, "format": "json", "addressdetails": "1", "limit": "5"}
        )
        raw = fetch_json(f"https://nominatim.openstreetmap.org/search?{params}", timeout=4.0, ttl=3600) or []
        for item in raw:
            addr = item.get("address") or {}
            title = (item.get("name") or item.get("display_name", "").split(",")[0]).strip()
            if not title or title.lower() in seen:
                continue
            seen.add(title.lower())
            reg = addr.get("state") or addr.get("county") or addr.get("city") or ""
            ctry = addr.get("country") or ""
            sub = ", ".join(p for p in [reg, ctry] if p) or "Live place search"
            results.append({"name": title, "subtitle": f"{sub} · OpenStreetMap", "source": "live"})
    return results[:8]


WMO_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Light snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate showers",
    82: "Heavy showers",
    95: "Thunderstorm",
}


def fetch_weather(lat: float, lon: float) -> dict:
    """Fetch current weather + 7-day forecast from Open-Meteo (keyless)."""
    params = urllib.parse.urlencode(
        {
            "latitude": f"{lat:.4f}",
            "longitude": f"{lon:.4f}",
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto",
            "forecast_days": "7",
        }
    )
    data = fetch_json(f"https://api.open-meteo.com/v1/forecast?{params}", timeout=5.5, ttl=900)
    if not data or "current" not in data:
        return {
            "available": False,
            "source": "Open-Meteo",
            "note": "Live weather could not be retrieved right now. Please check a local forecast before travelling.",
        }
    cur = data.get("current") or {}
    daily = data.get("daily") or {}
    code = int(cur.get("weather_code", 0) or 0)
    forecast = []
    dates = daily.get("time") or []
    for i, dt in enumerate(dates):
        dc = int((daily.get("weather_code") or [0])[i] or 0) if i < len(daily.get("weather_code") or []) else 0
        forecast.append(
            {
                "date": dt,
                "condition": WMO_DESCRIPTIONS.get(dc, "Variable"),
                "temp_max": (daily.get("temperature_2m_max") or [None])[i] if i < len(daily.get("temperature_2m_max") or []) else None,
                "temp_min": (daily.get("temperature_2m_min") or [None])[i] if i < len(daily.get("temperature_2m_min") or []) else None,
                "rain_prob": (daily.get("precipitation_probability_max") or [None])[i] if i < len(daily.get("precipitation_probability_max") or []) else None,
            }
        )
    return {
        "available": True,
        "source": "Open-Meteo (Live)",
        "fetched_at": utc_now_iso(),
        "timezone": data.get("timezone"),
        "current": {
            "temp_c": cur.get("temperature_2m"),
            "feels_like_c": cur.get("apparent_temperature"),
            "humidity_pct": cur.get("relative_humidity_2m"),
            "wind_kmh": cur.get("wind_speed_10m"),
            "condition": WMO_DESCRIPTIONS.get(code, "Variable"),
        },
        "forecast_7day": forecast,
    }


def fetch_wiki_summary(title: str) -> dict | None:
    """Fetch concise summary & lead thumbnail from Wikipedia REST API."""
    if not title:
        return None
    slug = urllib.parse.quote(title.strip().replace(" ", "_"))
    data = fetch_json(
        f"https://en.wikipedia.org/api/rest_v1/page/summary/{slug}",
        timeout=5.0,
        ttl=86400,
    )
    if not data or data.get("type") == "https://mediawiki.org/wiki/HyperSwitch/errors/not_found":
        return None
    return {
        "title": data.get("title", title),
        "extract": data.get("extract", ""),
        "thumbnail": (data.get("thumbnail") or {}).get("source"),
        "page_url": ((data.get("content_urls") or {}).get("desktop") or {}).get("page"),
        "source": "Wikipedia",
    }


def fetch_nearby_wiki_attractions(lat: float, lon: float, limit: int = 6) -> list[dict]:
    """Discover real nearby attractions via Wikipedia GeoSearch (for uncurated places)."""
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "list": "geosearch",
            "gscoord": f"{lat:.4f}|{lon:.4f}",
            "gsradius": "10000",
            "gslimit": str(limit),
            "format": "json",
        }
    )
    data = fetch_json(f"https://en.wikipedia.org/w/api.php?{params}", timeout=5.0, ttl=86400)
    items = (((data or {}).get("query") or {}).get("geosearch")) or []
    out = []
    for it in items:
        title = it.get("title")
        if not title:
            continue
        out.append(
            {
                "name": title,
                "category": "Nearby landmark",
                "description": f"Located approximately {round((it.get('dist') or 0) / 1000, 1)} km from the destination center (via Wikipedia GeoSearch).",
                "typical_hours": "Hours not verified live — confirm locally before visiting",
                "typical_duration": "1–2 hours",
                "fee_note": "Verify current entry fee on site",
            }
        )
    return out


def fetch_route_info(origin_name: str, dest_lat: float, dest_lon: float, dest_name: str) -> dict | None:
    """Compute driving distance via OSRM if reachable; fallback to honest straight-line estimate."""
    if not origin_name:
        return None
    geo = geocode_place(origin_name)
    if not geo:
        return {
            "available": False,
            "origin": origin_name,
            "destination": dest_name,
            "note": f"Could not geocode starting location '{origin_name}' right now. Check the spelling or try a city name.",
        }
    olat, olon = geo["lat"], geo["lon"]
    straight = haversine_km(olat, olon, dest_lat, dest_lon)
    # Cross-ocean / very long routes skip OSRM road lookup
    if straight > 3500:
        est_flight_h = round(straight / 780 + 1.5, 1)
        return {
            "available": True,
            "mode": "air_estimate",
            "origin": geo["name"],
            "destination": dest_name,
            "distance_km": round(straight),
            "duration_label": f"~{est_flight_h} hrs flight (approx.)",
            "source": "Great-circle distance estimate",
            "note": "Long-distance route — flight timing is an approximate geometric estimate. Live fares & schedules are not connected.",
        }
    url = f"https://router.project-osrm.org/route/v1/driving/{olon:.4f},{olat:.4f};{dest_lon:.4f},{dest_lat:.4f}?overview=false"
    data = fetch_json(url, timeout=5.5, ttl=3600)
    routes = (data or {}).get("routes") or []
    if routes:
        r0 = routes[0]
        dist_km = round(r0.get("distance", 0) / 1000)
        dur_min = round(r0.get("duration", 0) / 60)
        hrs, mins = divmod(dur_min, 60)
        dur_label = f"{hrs} hr {mins} min" if hrs else f"{mins} min"
        return {
            "available": True,
            "mode": "driving",
            "origin": geo["name"],
            "destination": dest_name,
            "distance_km": dist_km,
            "duration_label": dur_label,
            "source": "OSRM Road Routing (without live traffic)",
            "note": "Driving estimate does NOT include live traffic delays or road closures.",
        }
    road_est = round(straight * 1.25)
    est_hrs = round(road_est / 55, 1)
    return {
        "available": True,
        "mode": "road_estimate",
        "origin": geo["name"],
        "destination": dest_name,
        "distance_km": road_est,
        "duration_label": f"~{est_hrs} hrs (approx.)",
        "source": "Geometric estimate (OSRM unreachable)",
        "note": "Live road routing was unavailable; distance uses a rough geometric estimate without live traffic.",
    }


def fetch_json_with_status(url: str, timeout: float = 5.5, headers: dict | None = None) -> tuple[object | None, int | None, str | None]:
    """Uncached HTTP GET returning (json_data, http_status, error_message)."""
    req_headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            return data, resp.status, None
    except urllib.error.HTTPError as err:
        return None, err.code, f"HTTP {err.code}: {err.reason}"
    except Exception as err:
        return None, None, str(err)


def _extract_mappls_samples(payload: object) -> list[dict]:
    """Extract road/grid traffic sample items from a Mappls World TrafficFlow JSON payload."""
    if not isinstance(payload, dict):
        return []
    for key in ("samples", "segments", "features", "items", "data", "results"):
        val = payload.get(key)
        if isinstance(val, list):
            out = []
            for item in val:
                if isinstance(item, dict):
                    props = item.get("properties") if isinstance(item.get("properties"), dict) else item
                    out.append(props)
            return out
    return []


def _num(val) -> float | None:
    try:
        return float(val) if val is not None else None
    except (TypeError, ValueError):
        return None


def fetch_mappls_traffic_flow(dest_lat: float, dest_lon: float, dest_name: str, maps_url: str) -> dict:
    """Connect to Mappls World Live Traffic Flow API: GET /v1/live/traffic/flow.

    Docs: https://developers.mappls.world/reference/op/get-live-traffic-flow
    Auth header: X-Mappls-Key: <MAPPLS_API_KEY>
    Honesty rule: explicitly marks Mappls typical-traffic fallback (`estimated: true` /
    `status: "estimated"`) as Estimated rather than measured live traffic.
    """
    api_key = os.environ.get("MAPPLS_API_KEY", "").strip()
    base_url = os.environ.get("MAPPLS_BASE_URL", "https://api.mappls.world").rstrip("/")
    # Keep bbox compact (~0.16° wide, well under Mappls 3° max side limit): minLng,minLat,maxLng,maxLat
    delta = 0.08
    min_lng = max(-180.0, dest_lon - delta)
    min_lat = max(-90.0, dest_lat - delta)
    max_lng = min(180.0, dest_lon + delta)
    max_lat = min(90.0, dest_lat + delta)
    bbox = f"{min_lng:.4f},{min_lat:.4f},{max_lng:.4f},{max_lat:.4f}"

    params = urllib.parse.urlencode({"bbox": bbox, "limit": "100"})
    url = f"{base_url}/v1/live/traffic/flow?{params}"

    # Cache successful responses briefly (120s) to avoid hammering quota
    cache_key = f"mappls:{url}"
    now = time.time()
    cached = _CACHE.get(cache_key)
    if cached and cached[0] > now:
        return cached[1]

    data, status_code, err = fetch_json_with_status(
        url,
        timeout=6.0,
        headers={"X-Mappls-Key": api_key},
    )
    if data is None or not isinstance(data, dict):
        return {
            "available": False,
            "provider": "Mappls World",
            "source": f"Mappls error ({status_code or 'network'})",
            "maps_url": maps_url,
            "note": (
                f"Mappls Live Traffic Flow request failed ({err or 'unreachable'}). "
                "Verify MAPPLS_API_KEY in .env has traffic scope, or open live Google Maps below."
            ),
        }

    samples = _extract_mappls_samples(data)
    speeds = []
    free_speeds = []
    congestion_vals = []
    for s in samples:
        spd = _num(s.get("speedKmh") or s.get("speed_kmh") or s.get("currentSpeed") or s.get("speed"))
        if spd is not None and spd >= 0:
            speeds.append(spd)
        fspd = _num(s.get("freeFlowSpeedKmh") or s.get("freeFlowSpeed") or s.get("free_flow_speed"))
        if fspd is not None and fspd > 0:
            free_speeds.append(fspd)
        cong = _num(s.get("congestion") or s.get("congestionRatio") or s.get("jamFactor"))
        if cong is not None:
            congestion_vals.append(cong)

    avg_speed = round(sum(speeds) / len(speeds), 1) if speeds else None
    avg_free = round(sum(free_speeds) / len(free_speeds), 1) if free_speeds else None
    is_estimated = bool(data.get("estimated")) or str(data.get("status", "")).lower() == "estimated" or str(data.get("source", "")).lower() == "model"

    if avg_speed is not None and avg_free:
        ratio = avg_speed / avg_free
        level = "Smooth" if ratio >= 0.8 else ("Moderate" if ratio >= 0.55 else "Heavy Congestion")
    elif congestion_vals:
        avg_c = sum(congestion_vals) / len(congestion_vals)
        level = "Smooth" if avg_c < 0.35 else ("Moderate" if avg_c < 0.65 else "Heavy Congestion")
    elif avg_speed is not None:
        level = "Smooth" if avg_speed >= 35 else ("Moderate" if avg_speed >= 20 else "Slow Traffic")
    else:
        level = "Data Returned"

    status_label = "Estimated · Mappls Model" if is_estimated else "Live · Mappls World"
    note = (
        f"{'Typical-traffic model estimate (no direct sensor coverage in viewport)' if is_estimated else 'Measured live traffic flow'} "
        f"from Mappls World for {dest_name} ({len(samples)} sample{'s' if len(samples) != 1 else ''})."
    )
    if avg_speed is not None and avg_free:
        note += f" Avg {avg_speed} km/h vs {avg_free} km/h free-flow."
    elif avg_speed is not None:
        note += f" Avg speed {avg_speed} km/h."

    result = {
        "available": True,
        "provider": "Mappls World",
        "source": status_label,
        "status": "estimated" if is_estimated else "live",
        "estimated": is_estimated,
        "sample_count": len(samples),
        "level": level,
        "current_speed_kmh": avg_speed,
        "free_flow_speed_kmh": avg_free,
        "bbox": bbox,
        "maps_url": maps_url,
        "note": note,
        "fetched_at": utc_now_iso(),
    }
    _CACHE[cache_key] = (now + 120, result)
    return result


def fetch_live_traffic(
    dest_lat: float | None,
    dest_lon: float | None,
    dest_name: str,
    origin_name: str | None = None,
) -> dict:
    """Fetch real live traffic via Mappls World (primary) or TomTom (fallback); else return direct live map link."""
    if origin_name:
        maps_url = (
            "https://www.google.com/maps/dir/?api=1"
            f"&origin={urllib.parse.quote(origin_name)}"
            f"&destination={urllib.parse.quote(dest_name)}"
            "&travelmode=driving"
        )
    else:
        maps_url = f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(dest_name)}"

    if os.environ.get("MAPPLS_API_KEY", "").strip() and dest_lat is not None and dest_lon is not None:
        return fetch_mappls_traffic_flow(dest_lat, dest_lon, dest_name, maps_url)

    tomtom_key = os.environ.get("TOMTOM_API_KEY", "").strip()
    if tomtom_key and dest_lat is not None and dest_lon is not None:
        params = urllib.parse.urlencode({"point": f"{dest_lat:.4f},{dest_lon:.4f}", "key": tomtom_key})
        data = fetch_json(
            f"https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json?{params}",
            timeout=5.5,
            ttl=180,
        )
        seg = (data or {}).get("flowSegmentData")
        if seg:
            cur_spd = seg.get("currentSpeed")
            free_spd = seg.get("freeFlowSpeed")
            ratio = (cur_spd / free_spd) if (cur_spd and free_spd) else 1.0
            level = "Smooth" if ratio >= 0.8 else ("Moderate" if ratio >= 0.55 else "Heavy Congestion")
            return {
                "available": True,
                "provider": "TomTom",
                "source": "Live · TomTom Traffic",
                "status": "live",
                "estimated": False,
                "level": level,
                "current_speed_kmh": cur_spd,
                "free_flow_speed_kmh": free_spd,
                "maps_url": maps_url,
                "note": f"Local road flow near {dest_name}: {cur_spd} km/h vs {free_spd} km/h free-flow.",
                "fetched_at": utc_now_iso(),
            }

    return {
        "available": False,
        "provider": "OSRM + Google Maps Fallback",
        "source": "Fallback Active",
        "fallback_active": True,
        "fallback_mode": "osrm_maps_link",
        "maps_url": maps_url,
        "note": (
            "Fallback active: using OSRM free-flow routing + direct Google Maps live traffic link below. "
            "No delays are guessed. Add MAPPLS_API_KEY or TOMTOM_API_KEY in .env for in-app live speeds."
        ),
    }


def fetch_live_place_hours(dest_name: str, attractions: list[dict]) -> dict:
    """Fetch real live open/closed status via Google Places API if GOOGLE_PLACES_API_KEY is configured."""
    gkey = os.environ.get("GOOGLE_PLACES_API_KEY", "").strip()
    if gkey and attractions:
        verified = []
        for a in attractions[:3]:
            name = a.get("name", "")
            resp = post_json(
                "https://places.googleapis.com/v1/places:searchText",
                {"textQuery": f"{name}, {dest_name}", "maxResultCount": 1},
                timeout=5.0,
                headers={
                    "X-Goog-Api-Key": gkey,
                    "X-Goog-FieldMask": "places.displayName,places.regularOpeningHours,places.currentOpeningHours,places.priceLevel,places.googleMapsUri",
                },
            )
            places = (resp or {}).get("places") or []
            if places:
                p = places[0]
                cur = p.get("currentOpeningHours") or p.get("regularOpeningHours") or {}
                verified.append(
                    {
                        "name": name,
                        "open_now": cur.get("openNow"),
                        "weekday_text": (cur.get("weekdayDescriptions") or [])[:2],
                        "maps_url": p.get("googleMapsUri"),
                    }
                )
        if verified:
            return {
                "available": True,
                "source": "Google Places (Live)",
                "verified_places": verified,
                "note": "Live opening status pulled from Google Places. Always confirm holiday exceptions.",
                "fetched_at": utc_now_iso(),
            }

    return {
        "available": False,
        "source": "Fallback Active",
        "fallback_active": True,
        "fallback_mode": "curated_hours_official_portals",
        "verified_places": [],
        "note": (
            "Fallback active: showing curated typical hours & official verification portals below — no bookings are made here. "
            "Add GOOGLE_PLACES_API_KEY in .env to enable real-time open/closed status."
        ),
    }


def transcribe_audio_optional(audio_bytes: bytes, mime_type: str = "audio/webm", lang: str = "en") -> dict:
    """Transcribe recorded audio via Gemini or OpenAI when API keys are set in .env."""
    import base64

    if not audio_bytes:
        return {"ok": False, "error": "Empty audio recording."}

    lang_name = {"en": "English", "hi": "Hindi", "te": "Telugu"}.get(lang, "English")

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if gemini_key:
        model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash").strip()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={urllib.parse.quote(gemini_key)}"
        b64 = base64.b64encode(audio_bytes).decode("ascii")
        resp = post_json(
            url,
            {
                "contents": [
                    {
                        "role": "user",
                        "parts": [
                            {"text": f"Transcribe the spoken audio accurately in its original language (likely {lang_name}, English, Hindi, or Telugu). Output ONLY the plain transcript text."},
                            {"inline_data": {"mime_type": mime_type.split(";")[0] or "audio/webm", "data": b64}},
                        ],
                    }
                ],
                "generationConfig": {"temperature": 0.0, "maxOutputTokens": 400},
            },
            timeout=25.0,
        )
        try:
            text = resp["candidates"][0]["content"]["parts"][0]["text"].strip()
            if text:
                return {"ok": True, "text": text, "provider": "gemini"}
        except Exception:
            pass

    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if openai_key:
        base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        boundary = "----YuoraAudioBoundary7MA4YWxkTrZu0gW"
        ext = "webm" if "webm" in mime_type else ("ogg" if "ogg" in mime_type else "wav")
        parts = [
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\nwhisper-1\r\n".encode("utf-8"),
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"speech.{ext}\"\r\nContent-Type: {mime_type.split(';')[0]}\r\n\r\n".encode("utf-8"),
            audio_bytes,
            f"\r\n--{boundary}--\r\n".encode("utf-8"),
        ]
        body = b"".join(parts)
        req = urllib.request.Request(
            f"{base_url}/audio/transcriptions",
            data=body,
            headers={
                "User-Agent": USER_AGENT,
                "Authorization": f"Bearer {openai_key}",
                "Content-Type": f"multipart/form-data; boundary={boundary}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25.0) as resp:
                parsed = json.loads(resp.read().decode("utf-8", errors="replace"))
            text = (parsed.get("text") or "").strip()
            if text:
                return {"ok": True, "text": text, "provider": "openai_whisper"}
        except Exception:
            pass

    return {
        "ok": False,
        "error": "No backend transcription key configured (set GEMINI_API_KEY or OPENAI_API_KEY in .env to transcribe inside embedded preview windows).",
    }


def optional_llm_reply(system_prompt: str, user_message: str) -> str | None:
    """Optionally polish or answer using Gemini or OpenAI when API keys are set in .env."""
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if gemini_key:
        model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash").strip()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={urllib.parse.quote(gemini_key)}"
        resp = post_json(
            url,
            {
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_message}]}],
                "generationConfig": {"temperature": 0.6, "maxOutputTokens": 260},
            },
            timeout=10.0,
        )
        try:
            text = resp["candidates"][0]["content"]["parts"][0]["text"].strip()
            if text:
                return text
        except Exception:
            pass

    openai_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if openai_key:
        base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini").strip()
        resp = post_json(
            f"{base_url}/chat/completions",
            {
                "model": model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "temperature": 0.6,
                "max_tokens": 260,
            },
            timeout=10.0,
            headers={"Authorization": f"Bearer {openai_key}"},
        )
        try:
            text = resp["choices"][0]["message"]["content"].strip()
            if text:
                return text
        except Exception:
            pass

    return None
