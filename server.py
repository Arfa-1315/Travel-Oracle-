#!/usr/bin/env python3
"""Travel Oracle — Yuora: Zero-dependency Python HTTP server & Multilingual AI Guide API.

Run:
    python server.py
Open:
    http://127.0.0.1:3000
"""

import json
import mimetypes
import os
import sys
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_TTS_CACHE: dict[tuple[str, str], tuple[float, bytes]] = {}

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = ROOT_DIR
_BLOCKED_PREFIXES = ("data/", "engine/", "tests/", "__pycache__/", ".")
_BLOCKED_EXTS = (".py", ".pyc", ".env", ".example", ".md")

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from data.destinations import CURATED_DESTINATIONS, list_destination_cards
from engine.live_tools import get_api_config_status, load_dotenv, suggest_places, transcribe_audio_optional, utc_now_iso
from engine.yuora_brain import (
    OPENING_GREETING,
    QUICK_CHIPS,
    SLOT_ORDER,
    build_itinerary,
    build_live_snapshot,
    process_chat_turn,
    resolve_destination_profile,
)

load_dotenv(os.path.join(ROOT_DIR, ".env"))

PORT = int(os.environ.get("PORT", "3000"))
HOST = os.environ.get("HOST", "127.0.0.1")

mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")


class YuoraHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        sys.stdout.write(f"[TravelOracle·Yuora] {self.address_string()} - {format % args}\n")
        sys.stdout.flush()

    def _send_json(self, status: int, payload: dict):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return {}
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        try:
            data = json.loads(raw)
            return data if isinstance(data, dict) else {}
        except json.JSONDecodeError:
            return {}

    def _serve_static(self, rel_path: str):
        if not rel_path or rel_path == "/":
            rel_path = "/index.html"
        safe = os.path.normpath(rel_path.lstrip("/")).replace("\\", "/")
        if (
            safe.startswith("..")
            or any(safe.startswith(p) for p in _BLOCKED_PREFIXES)
            or safe.lower().endswith(_BLOCKED_EXTS)
            or os.path.basename(safe).startswith(".")
        ):
            self._send_json(403, {"ok": False, "error": "Forbidden"})
            return
        full = os.path.join(PUBLIC_DIR, safe)
        if os.path.isdir(full):
            full = os.path.join(full, "index.html")
        if not os.path.isfile(full):
            if "." not in os.path.basename(safe):
                full = os.path.join(PUBLIC_DIR, "index.html")
            else:
                self._send_json(404, {"ok": False, "error": "File not found"})
                return
        ctype, _ = mimetypes.guess_type(full)
        if not ctype:
            ctype = "application/octet-stream"
        try:
            with open(full, "rb") as fh:
                content = fh.read()
            self.send_response(200)
            hdr = f"{ctype}; charset=utf-8" if (ctype.startswith("text/") or "javascript" in ctype or ctype == "image/svg+xml") else ctype
            self.send_header("Content-Type", hdr)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(content)
        except OSError:
            self._send_json(500, {"ok": False, "error": "Unable to read static asset"})

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == "/api/health":
            self._send_json(200, {
                "ok": True,
                "assistant": "Yuora",
                "service": "Travel Oracle",
                "motto": "Explore More. Discover Deeper. Travel Smarter.",
                "time": utc_now_iso(),
                **get_api_config_status(check_health=False),
            })
            return

        if path == "/api/config-status":
            self._send_json(200, {"ok": True, "time": utc_now_iso(), **get_api_config_status(check_health=True)})
            return

        if path == "/api/destinations":
            cards = list_destination_cards()
            self._send_json(200, {"ok": True, "count": len(cards), "destinations": cards})
            return

        if path == "/api/initial":
            lang = (qs.get("lang") or ["en"])[0].strip().lower()
            if lang not in ("en", "hi", "te"):
                lang = "en"
            greeting = OPENING_GREETING[lang]
            self._send_json(200, {
                "ok": True,
                "language": lang,
                "greeting": greeting,
                "spoken_text": greeting,
                "slot_order": SLOT_ORDER,
                "next_slot": "destination",
                "quick_chips": QUICK_CHIPS["destination"][lang],
                "motto": "Explore More. Discover Deeper. Travel Smarter.",
            })
            return

        if path == "/api/suggest":
            q = (qs.get("q") or [""])[0].strip()
            self._send_json(200, {"ok": True, "suggestions": suggest_places(q, CURATED_DESTINATIONS)})
            return

        if path == "/api/tts":
            lang_raw = (qs.get("lang") or ["en-IN"])[0].strip()
            lang_map = {"en": "en-IN", "en-in": "en-IN", "hi": "hi", "hi-in": "hi", "te": "te", "te-in": "te"}
            tl = lang_map.get(lang_raw.lower(), "en-IN")
            text = (qs.get("q") or [""])[0].strip()[:200]
            if not text:
                self._send_json(400, {"ok": False, "error": "Missing query parameter 'q'"})
                return
            cache_key = (tl, text)
            now = time.time()
            cached = _TTS_CACHE.get(cache_key)
            if cached and cached[0] > now:
                audio = cached[1]
            else:
                tts_url = (
                    "https://translate.googleapis.com/translate_tts?ie=UTF-8&client=tw-ob"
                    f"&tl={urllib.parse.quote(tl)}&q={urllib.parse.quote(text)}"
                )
                try:
                    req = urllib.request.Request(tts_url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=8.0) as resp:
                        audio = resp.read()
                    if not audio:
                        self._send_json(502, {"ok": False, "error": "Empty TTS audio response"})
                        return
                    if len(_TTS_CACHE) > 200:
                        _TTS_CACHE.clear()
                    _TTS_CACHE[cache_key] = (now + 3600, audio)
                except Exception as err:
                    self._send_json(502, {"ok": False, "error": f"TTS proxy failed: {err}"})
                    return
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Content-Length", str(len(audio)))
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            self.wfile.write(audio)
            return

        self._serve_static(path)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        body = self._read_json()

        if path == "/api/chat":
            msg = (body.get("message") or "").strip()
            if not msg:
                self._send_json(400, {"ok": False, "error": "Message is required"})
                return
            lang = (body.get("language") or "en").strip().lower()
            if lang not in ("en", "hi", "te"):
                lang = "en"
            state = body.get("trip_state") if isinstance(body.get("trip_state"), dict) else {}
            res = process_chat_turn(message=msg, trip_state=state, language_pref=lang)
            self._send_json(200, {"ok": True, **res})
            return

        if path == "/api/itinerary":
            state = body.get("trip_state") if isinstance(body.get("trip_state"), dict) else {}
            lang = (body.get("language") or "en").strip().lower()
            if lang not in ("en", "hi", "te"):
                lang = "en"
            dest = (body.get("destination") or state.get("destination") or "").strip()
            if not dest:
                self._send_json(400, {"ok": False, "error": "Destination is required"})
                return
            state["destination"] = dest
            profile, _ = resolve_destination_profile(dest, state.get("destination_id"))
            state["destination"] = profile["name"]
            state["destination_id"] = profile["id"]
            live = build_live_snapshot(profile, state)
            itin = build_itinerary(state, profile, live, lang)
            self._send_json(200, {
                "ok": True,
                "trip_state": state,
                "destination_profile": profile,
                "live_data": live,
                "itinerary": itin,
            })
            return

        if path == "/api/live":
            state = body.get("trip_state") if isinstance(body.get("trip_state"), dict) else {}
            dest = (body.get("destination") or state.get("destination") or "").strip()
            if not dest:
                self._send_json(400, {"ok": False, "error": "Destination is required"})
                return
            profile, _ = resolve_destination_profile(dest, state.get("destination_id"))
            live = build_live_snapshot(profile, state)
            self._send_json(200, {"ok": True, "destination_profile": profile, "live_data": live})
            return

        if path == "/api/transcribe":
            import base64
            b64 = (body.get("audio_base64") or "").strip()
            mime = (body.get("mime_type") or "audio/webm").strip()
            lang = (body.get("language") or "en").strip().lower()
            if not b64:
                self._send_json(400, {"ok": False, "error": "audio_base64 is required"})
                return
            try:
                audio_bytes = base64.b64decode(b64)
            except Exception:
                self._send_json(400, {"ok": False, "error": "Invalid base64 audio"})
                return
            res = transcribe_audio_optional(audio_bytes, mime_type=mime, lang=lang)
            self._send_json(200 if res.get("ok") else 400, res)
            return

        if path == "/api/voice-log":
            ev = str(body.get("event") or "unknown")[:40]
            code = str(body.get("code") or "")[:60]
            lived = body.get("lived_ms")
            locale = str(body.get("locale") or "")[:20]
            ua = str(body.get("ua") or "")[:140]
            sys.stdout.write(f"[VoiceDiag] event={ev} code={code} lived_ms={lived} locale={locale} ua={ua}\n")
            sys.stdout.flush()
            self._send_json(200, {"ok": True})
            return

        self._send_json(404, {"ok": False, "error": "Unknown API endpoint"})


def main():
    server = ThreadingHTTPServer((HOST, PORT), YuoraHandler)
    print(f"\nTravel Oracle — Yuora running at http://{HOST}:{PORT}")
    print('Motto: "Explore More. Discover Deeper. Travel Smarter."')
    print("Press Ctrl+C to stop.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Travel Oracle — Yuora.")
        server.server_close()


if __name__ == "__main__":
    main()
