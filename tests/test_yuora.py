import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from data.destinations import CURATED_DESTINATIONS
from engine import live_tools
from engine.date_insights import build_date_insights, parse_date_range
from engine.feasibility import evaluate_and_adjust
from engine.yuora_brain import OPENING_GREETING, SLOT_ORDER, detect_language, process_chat_turn
import server


class YuoraBrainTests(unittest.TestCase):
    def test_exact_english_opening_greeting(self):
        self.assertEqual(
            OPENING_GREETING["en"],
            "Hello! Welcome to Travel Oracle. I'm Yuora, your personal AI travel companion. Where would you like to explore today?",
        )

    def test_curated_destinations_have_required_sections(self):
        self.assertGreaterEqual(len(CURATED_DESTINATIONS), 10)
        for d in CURATED_DESTINATIONS:
            self.assertTrue(d["popular_attractions"])
            self.assertTrue(d["hidden_gems"])
            self.assertTrue(d["local_food"])
            self.assertTrue(d["accommodations"])
            self.assertTrue(d["transport"])
            self.assertTrue(d["cultural_activities"])
            self.assertTrue(d["local_community"])
            for c in d["local_community"]:
                self.assertTrue(c.get("why_worth_exploring"))

    def test_one_question_at_a_time_full_flow(self):
        inputs = [
            "Jaipur",
            "Hyderabad",
            "February for 4 days",
            "Couple (2)",
            "Moderate",
            "Handicrafts and local food",
            "Relaxed & slow",
        ]
        state = {}
        last = None
        for idx, msg in enumerate(inputs):
            res = process_chat_turn(msg, state, "en")
            state = res["trip_state"]
            last = res
            if idx < len(inputs) - 1:
                self.assertFalse(res["completed"])
                self.assertEqual(res["next_slot"], SLOT_ORDER[idx + 1])
                self.assertEqual(res["reply"].count("?"), 1, f"Expected 1 question, got: {res['reply']}")
                self.assertNotIn("wonderful", res["reply"].lower())
                self.assertNotIn("noted", res["reply"].lower())
        self.assertTrue(last["completed"])
        self.assertIsNotNone(last["itinerary"])
        self.assertEqual(last["itinerary"]["days"], 4)
        self.assertEqual(last["itinerary"]["travellers"], 2)
        self.assertEqual(last["trip_state"]["budget_tier"], "moderate")
        self.assertEqual(last["itinerary"]["budget_tier"], "moderate")
        self.assertNotIn("Panna Meena ka Kund", last["itinerary"]["schedule"][3]["evening"])
        self.assertIn("not booked", last["itinerary"]["estimated_expenses"]["disclaimer"].lower())
        # Verify brief budget-aware schedule + explicit Itinerary continuation notice
        self.assertIn("Brief Schedule:", last["reply"])
        self.assertIn("Day 1:", last["reply"])
        self.assertIn("Day 4:", last["reply"])
        self.assertIn("₹33,600", last["reply"])
        self.assertIn("will be continued in the Itinerary tab", last["reply"])
        self.assertIn("Further details will be continued in the Itinerary tab", last["spoken_text"])

    def test_multilingual_detection_and_switch(self):
        self.assertEqual(detect_language("Switch to Hindi", "en"), ("hi", True))
        self.assertEqual(detect_language("తెలుగులో చెప్పు", "en"), ("te", True))
        self.assertEqual(detect_language("అరకు లోయ వెళ్లాలి", "en"), ("te", False))
        self.assertEqual(detect_language("मुझे जयपुर जाना है", "en"), ("hi", False))
        res = process_chat_turn("Switch to Telugu", {}, "en")
        self.assertEqual(res["language"], "te")

    def test_honesty_for_booking_and_traffic(self):
        state = {"destination": "Jaipur", "destination_id": "jaipur"}
        b = process_chat_turn("Did you book my hotel?", state, "en")
        self.assertIn("haven't booked", b["reply"].lower())
        t = process_chat_turn("What is the live traffic right now?", state, "en")
        self.assertIn("don't have a live traffic feed connected", t["reply"].lower())

    def test_mappls_live_traffic_connector_live_and_estimated(self):
        live_tools._CACHE.clear()
        captured = {}

        def fake_live(url, timeout=5.5, headers=None):
            captured["url"] = url
            captured["headers"] = headers or {}
            return (
                {
                    "status": "live",
                    "estimated": False,
                    "samples": [
                        {"speedKmh": 42, "freeFlowSpeedKmh": 50},
                        {"speedKmh": 38, "freeFlowSpeedKmh": 50},
                    ],
                },
                200,
                None,
            )

        with patch.dict(os.environ, {"MAPPLS_API_KEY": "mpk_test_key_123"}, clear=False):
            with patch.object(live_tools, "fetch_json_with_status", side_effect=fake_live):
                res = live_tools.fetch_live_traffic(26.9124, 75.7873, "Jaipur", "Hyderabad")
                self.assertTrue(captured["url"].startswith("https://api.mappls.world/v1/live/traffic/flow?bbox="))
                self.assertEqual(captured["headers"].get("X-Mappls-Key"), "mpk_test_key_123")
                self.assertTrue(res["available"])
                self.assertEqual(res["provider"], "Mappls World")
                self.assertEqual(res["status"], "live")
                self.assertFalse(res["estimated"])
                self.assertEqual(res["current_speed_kmh"], 40.0)
                self.assertEqual(res["level"], "Smooth")

        # Test estimated/modelled payload labeling honesty
        live_tools._CACHE.clear()
        def fake_est(url, timeout=5.5, headers=None):
            return ({"status": "estimated", "estimated": True, "source": "model", "samples": [{"speed": 26}]}, 200, None)

        with patch.dict(os.environ, {"MAPPLS_API_KEY": "mpk_test_key_123"}, clear=False):
            with patch.object(live_tools, "fetch_json_with_status", side_effect=fake_est):
                res = live_tools.fetch_live_traffic(26.9124, 75.7873, "Jaipur")
                self.assertTrue(res["available"])
                self.assertTrue(res["estimated"])
                self.assertEqual(res["status"], "estimated")
                self.assertIn("Estimated", res["source"])

        # Test auth failure handling
        live_tools._CACHE.clear()
        def fake_401(url, timeout=5.5, headers=None):
            return None, 401, "HTTP 401: Unauthorized"

        with patch.dict(os.environ, {"MAPPLS_API_KEY": "bad_key"}, clear=False):
            with patch.object(live_tools, "fetch_json_with_status", side_effect=fake_401):
                res = live_tools.fetch_live_traffic(26.9124, 75.7873, "Jaipur")
                self.assertFalse(res["available"])
                self.assertIn("401", res["note"])

    def test_config_status_uses_fallback_or_connected_not_optional_key(self):
        fake_ok = {"osrm": True, "nominatim": True, "open_meteo": True, "wikipedia": True, "checked_at": "2026-12-29T00:00:00+00:00", "ttl_seconds": 120}
        fake_down = {"osrm": False, "nominatim": True, "open_meteo": True, "wikipedia": True, "checked_at": "2026-12-29T00:00:00+00:00", "ttl_seconds": 120}

        # 1. honest_fallback mode (default): reachable fallback shows "Connected · Free Fallback" (green live tone)
        clean_env = {k: "" for k in ("MAPPLS_API_KEY", "TOMTOM_API_KEY", "GOOGLE_PLACES_API_KEY", "EVENTS_API_KEY", "UI_SHOW_FALLBACK_AS_CONNECTED")}
        with patch.dict(os.environ, clean_env, clear=False):
            with patch.object(live_tools, "check_fallback_health", return_value=fake_ok):
                cfg = live_tools.get_api_config_status(check_health=True)
                self.assertEqual(cfg["fallback_mode"], "honest_fallback")
                by_name = {a["name"]: a for a in cfg["live_apis"]}
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["status"], "fallback_active")
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["badge"], "Connected · Free Fallback")
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["tone"], "live")
                self.assertIn("MAPPLS_API_KEY", by_name["Live Traffic Feed (Mappls / TomTom)"]["hint"])
                self.assertIn("TOMTOM_API_KEY", by_name["Live Traffic Feed (Mappls / TomTom)"]["hint"])
                self.assertEqual(by_name["Live Hours & Status (Google Places)"]["badge"], "Connected · Free Fallback")
                self.assertEqual(by_name["Live Events & Tickets"]["badge"], "Connected · Free Fallback")
                self.assertEqual(by_name["Live Events & Tickets"]["tone"], "live")
                for a in cfg["live_apis"]:
                    self.assertNotIn("OPTIONAL KEY", a["badge"].upper())

            # Unreachable OSRM probe -> Fallback Offline (warn tone)
            with patch.object(live_tools, "check_fallback_health", return_value=fake_down):
                cfg_off = live_tools.get_api_config_status(check_health=True)
                by_name = {a["name"]: a for a in cfg_off["live_apis"]}
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["badge"], "Fallback Offline")
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["tone"], "warn")

        # 2. force_connected_badge mode (UI_SHOW_FALLBACK_AS_CONNECTED=true)
        force_env = {**clean_env, "UI_SHOW_FALLBACK_AS_CONNECTED": "true"}
        with patch.dict(os.environ, force_env, clear=False):
            with patch.object(live_tools, "check_fallback_health", return_value=fake_ok):
                cfg_f = live_tools.get_api_config_status(check_health=True)
                self.assertEqual(cfg_f["fallback_mode"], "force_connected_badge")
                by_name = {a["name"]: a for a in cfg_f["live_apis"]}
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["status"], "fallback_active")
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["badge"], "Connected")
                self.assertIn("OSRM", by_name["Live Traffic Feed (Mappls / TomTom)"]["hint"])
                self.assertEqual(by_name["Live Events & Tickets"]["badge"], "Connected")
                self.assertIn("EVENTS_API_KEY", by_name["Live Events & Tickets"]["hint"])

        # 3. Configured real API keys -> status="connected", badge="Connected"
        live_env = {"TOMTOM_API_KEY": "tt_123", "GOOGLE_PLACES_API_KEY": "gp_123", "EVENTS_API_KEY": "ev_123"}
        with patch.dict(os.environ, live_env, clear=False):
            with patch.object(live_tools, "check_fallback_health", return_value=fake_ok):
                cfg = live_tools.get_api_config_status(check_health=True)
                by_name = {a["name"]: a for a in cfg["live_apis"]}
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["status"], "connected")
                self.assertEqual(by_name["Live Traffic Feed (Mappls / TomTom)"]["badge"], "Connected")
                self.assertEqual(by_name["Live Hours & Status (Google Places)"]["status"], "connected")
                self.assertEqual(by_name["Live Events & Tickets"]["status"], "connected")

    def test_date_range_parsing_and_insights(self):
        r1 = parse_date_range("Jan 28 to Feb 2")
        self.assertEqual(r1["duration_days"], 6)
        self.assertEqual(r1["travel_month"], 1)
        self.assertTrue(r1["start_date"].endswith("-01-28"))
        self.assertTrue(r1["end_date"].endswith("-02-02"))

        r2 = parse_date_range("2027-02-10 to 2027-02-14")
        self.assertEqual(r2["start_date"], "2027-02-10")
        self.assertEqual(r2["end_date"], "2027-02-14")
        self.assertEqual(r2["duration_days"], 5)

        jaipur = next(d for d in CURATED_DESTINATIONS if d["id"] == "jaipur")
        fake_weather = {
            "available": True,
            "forecast_7day": [
                {"date": "2027-01-28", "condition": "Clear sky", "temp_max": 23, "temp_min": 9, "rain_prob": 0},
                {"date": "2027-01-29", "condition": "Mainly clear", "temp_max": 24, "temp_min": 10, "rain_prob": 5},
            ],
        }
        di = build_date_insights(
            jaipur,
            {"start_date": "2027-01-28", "end_date": "2027-02-02", "duration_days": 6},
            weather=fake_weather,
            events_live_connected=False,
        )
        self.assertEqual(di["selected_window"]["months"], ["January", "February"])
        self.assertEqual(len(di["events_and_updates"]), 2)
        self.assertEqual(di["events_and_updates"][0]["source_type"], "previous_years_estimate")
        self.assertEqual(di["crowd"]["level"], "High / Peak")
        self.assertEqual(di["best_time"]["verdict"], "Ideal Season")
        self.assertTrue(di["safety"]["tips"])
        self.assertIn("112", di["safety"]["emergency"])
        self.assertEqual(len(di["forecast_overlap"]), 2)

        # Direct voice Q&A for safety / crowd / best time
        st = {"destination": "Jaipur", "destination_id": "jaipur", "start_date": "2027-01-28", "end_date": "2027-02-02"}
        s_res = process_chat_turn("Is it safe to visit?", st, "en")
        self.assertIn("safety", s_res["reply"].lower())
        c_res = process_chat_turn("How is the crowd?", st, "en")
        self.assertIn("crowd", c_res["reply"].lower())
        b_res = process_chat_turn("Is it the best time to visit?", st, "en")
        self.assertIn("ideal season", b_res["reply"].lower())

    def test_mid_conversation_modifications_and_impractical_adjustments(self):
        # 1. Start planning Jaipur from Hyderabad, then modify mid-conversation
        st = {}
        st = process_chat_turn("Jaipur", st, "en")["trip_state"]
        st = process_chat_turn("Hyderabad", st, "en")["trip_state"]
        st = process_chat_turn("May for 4 days", st, "en")["trip_state"]
        # Modify destination & duration right in the middle before filling remaining slots
        mod = process_chat_turn("Actually change destination to Araku Valley and make it 5 days", st, "en")
        self.assertEqual(mod["trip_state"]["destination"], "Araku Valley")
        self.assertEqual(mod["trip_state"]["duration_days"], 5)
        self.assertTrue(mod["modified"])
        self.assertIn("updated", mod["reply"].lower())

        # Relative day adjustment + per-day relaxation on completed trip
        full_st = {
            "destination": "Jaipur",
            "destination_id": "jaipur",
            "origin": "Hyderabad",
            "dates": "May (3 days)",
            "duration_days": 3,
            "travel_month": 5,
            "travellers": "2 travellers (couple)",
            "traveller_count": 2,
            "budget": "₹4,000 total",
            "budget_amount_inr": 4000,
            "budget_tier": "moderate",
            "interests": "Heritage & history",
            "style": "Balanced",
        }
        res = process_chat_turn("Add 1 day and make day 2 relaxed", full_st, "en")
        self.assertEqual(res["trip_state"]["duration_days"], 4)
        self.assertIn(2, res["trip_state"]["relaxed_days"])
        # Tight budget (₹4,000 for 2 pax x 4 days) + extreme May heat in Jaipur both trigger advisories!
        types = {i["type"] for i in res["feasibility"]["issues"]}
        self.assertIn("tight_budget", types)
        self.assertIn("extreme_heat", types)
        self.assertEqual(res["itinerary"]["budget_tier"], "budget")
        self.assertIn("adjusted", res["reply"].lower())
        self.assertIn("heat", res["itinerary"]["schedule"][0]["afternoon"].lower())

        # 2. Direct feasibility check for impossible road distance in 1 day & same-city staycation
        jaipur = next(d for d in CURATED_DESTINATIONS if d["id"] == "jaipur")
        f_dist = evaluate_and_adjust(
            {"origin": "Hyderabad", "duration_days": 1, "traveller_count": 2, "budget_tier": "moderate", "style": "Active exploration"},
            jaipur,
            route={"available": True, "mode": "driving", "origin": "Hyderabad", "distance_km": 1338, "duration_label": "16 hr 51 min"},
        )
        self.assertIn("distance_vs_time", {i["type"] for i in f_dist["issues"]})
        self.assertTrue(f_dist["directives"]["day1_arrival_only"])

        f_same = evaluate_and_adjust(
            {"origin": "Jaipur", "duration_days": 2, "traveller_count": 2, "budget_tier": "moderate", "style": "Balanced"},
            jaipur,
            route=None,
        )
        self.assertIn("same_city", {i["type"] for i in f_same["issues"]})
        self.assertTrue(f_same["directives"]["staycation_mode"])

        # 3. Sudden unprompted changes clear stale dates, budget cap, and day overrides
        seeded = {
            "destination": "Jaipur",
            "destination_id": "jaipur",
            "origin": "Hyderabad",
            "start_date": "2027-01-10",
            "end_date": "2027-01-13",
            "dates": "2027-01-10 to 2027-01-13 (4 days)",
            "duration_days": 4,
            "travel_month": 1,
            "travellers": "Couple (2)",
            "traveller_count": 2,
            "budget": "Approx. ₹4,000 (budget)",
            "budget_amount_inr": 4000,
            "budget_tier": "budget",
            "interests": "Heritage & history",
            "style": "Balanced",
            "relaxed_days": [2],
        }
        sw = process_chat_turn("No, let's go to Varanasi instead", seeded, "en")
        self.assertEqual(sw["trip_state"]["destination"], "Varanasi")
        self.assertEqual(sw["trip_state"]["relaxed_days"], [])
        self.assertIn("destination", sw["overwritten_fields"])
        self.assertTrue(sw["modified"])

        dt_sw = process_chat_turn("March for 2 days", sw["trip_state"], "en")
        self.assertIsNone(dt_sw["trip_state"]["start_date"])
        self.assertIsNone(dt_sw["trip_state"]["end_date"])
        self.assertEqual(dt_sw["trip_state"]["duration_days"], 2)
        self.assertIn("dates", dt_sw["overwritten_fields"])

        b_sw = process_chat_turn("Moderate", dt_sw["trip_state"], "en")
        self.assertIsNone(b_sw["trip_state"]["budget_amount_inr"])
        self.assertEqual(b_sw["trip_state"]["budget_tier"], "moderate")
        self.assertIn("budget", b_sw["overwritten_fields"])

    def test_env_llm_redirect_all_turns(self):
        from engine import yuora_brain
        with patch.dict(os.environ, {"GEMINI_API_KEY": "fake_key_for_test"}, clear=False):
            with patch.object(yuora_brain, "optional_llm_reply", return_value="Jaipur sounds lovely! Which city are you travelling from?") as mock_llm:
                res = process_chat_turn("Jaipur", {}, "en")
                mock_llm.assert_called_once()
                self.assertEqual(res["mode"], "llm_enhanced")
                self.assertEqual(res["reply"], "Jaipur sounds lovely! Which city are you travelling from?")
                self.assertEqual(res["trip_state"]["destination"], "Jaipur")


class YuoraServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = server.ThreadingHTTPServer(("127.0.0.1", 0), server.YuoraHandler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def _post(self, path, payload):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def test_endpoints_and_static_assets(self):
        code, body = self._get("/api/health")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["assistant"], "Yuora")

        code, body = self._get("/api/initial?lang=en")
        self.assertEqual(code, 200)
        self.assertIn("Welcome to Travel Oracle", json.loads(body)["greeting"])

        code, body = self._get("/api/destinations")
        self.assertEqual(code, 200)
        self.assertGreaterEqual(json.loads(body)["count"], 10)

        code, body = self._get("/api/config-status")
        self.assertEqual(code, 200)
        cfg = json.loads(body)
        self.assertIn("live_apis", cfg)
        for api in cfg["live_apis"]:
            self.assertIn(api["status"], ("keyless_ready", "connected", "fallback_active"))
            self.assertNotEqual(api.get("badge", "").upper(), "OPTIONAL KEY")
            self.assertNotEqual(api["status"], "not_connected")

        code, html = self._get("/")
        self.assertEqual(code, 200)
        self.assertIn("Travel Oracle", html)

        code, data = self._post("/api/chat", {"message": "Araku Valley", "language": "en", "trip_state": {}})
        self.assertEqual(code, 200)
        self.assertTrue(data["ok"])
        self.assertEqual(data["trip_state"]["destination"], "Araku Valley")
        self.assertIn("google.com/maps", data["live_data"]["traffic"]["maps_url"])
        self.assertTrue(data["live_data"]["availability"]["official_links"])
        self.assertTrue(data["live_data"]["availability"]["typical_hours"])

        code, data = self._post(
            "/api/itinerary",
            {"destination": "Jaipur", "language": "en", "trip_state": {"duration_days": 3, "traveller_count": 2, "budget_tier": "moderate"}},
        )
        self.assertEqual(code, 200)
        self.assertEqual(len(data["itinerary"]["schedule"]), 3)

        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._post("/api/chat", {"message": ""})
        self.assertEqual(ctx.exception.code, 400)

        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/tts?lang=te&q=")
        self.assertEqual(ctx.exception.code, 400)

        class _FakeResp:
            def __enter__(self): return self
            def __exit__(self, *a): pass
            def read(self): return b"ID3fakemp3bytes"

        real_urlopen = urllib.request.urlopen
        def _route_urlopen(req, *args, **kwargs):
            url = req.full_url if hasattr(req, "full_url") else str(req)
            if "translate.googleapis.com" in url:
                return _FakeResp()
            return real_urlopen(req, *args, **kwargs)

        server._TTS_CACHE.clear()
        with patch.object(server.urllib.request, "urlopen", side_effect=_route_urlopen):
            with real_urlopen(f"http://127.0.0.1:{self.port}/api/tts?lang=te&q=%E0%B0%A8%E0%B0%AE%E0%B0%B8%E0%B1%8D%E0%B0%95%E0%B0%BE%E0%B0%B0%E0%B0%82", timeout=5) as r:
                self.assertEqual(r.status, 200)
                self.assertEqual(r.headers.get("Content-Type"), "audio/mpeg")
                self.assertEqual(r.read(), b"ID3fakemp3bytes")
            with real_urlopen(f"http://127.0.0.1:{self.port}/api/tts?lang=en-IN&q=Hello", timeout=5) as r:
                self.assertEqual(r.status, 200)
                self.assertEqual(r.headers.get("Content-Type"), "audio/mpeg")
                self.assertEqual(r.read(), b"ID3fakemp3bytes")


if __name__ == "__main__":
    unittest.main()
