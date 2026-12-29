# Travel Oracle — Yuora

> *"Explore More. Discover Deeper. Travel Smarter."*

A warm, multilingual **AI Voice Travel Guide** web app powered by zero-dependency Python 3 + modern HTML/CSS/JS.

## Features
- **Yuora Voice Sanctuary**: Animated voice orb (Idle / Listening / Thinking / Speaking), Web Speech API voice input (`en-IN`, `hi-IN`, `te-IN`), natural interruption (barge-in), and concise voice output.
- **Natural 7-Step Trip Intake**: Opens with Yuora's exact greeting and gathers destination, starting location, travel dates, travellers, budget, cultural interests, and travel style — **one question at a time**.
- **Personalized Itinerary**: Day-wise schedule, popular attractions, hidden gems, local food, accommodation suggestions, transport options, cultural activities, and rough expense estimates.
- **Truthful Live Info**: Live weather & 7-day forecast (Open-Meteo), road distance/duration (OSRM + Nominatim), Wikipedia summaries — and explicit transparency when traffic, live events, or booking availability feeds are not connected.
- **Local Community Support**: Highlights traditional handicraft makers, local artists, handmade products, small businesses, cultural workshops, and traditional markets — with *"Why It's Worth Exploring"* stories.
- **Multilingual**: Seamless switching and detection across **English**, **हिन्दी (Hindi)**, and **తెలుగు (Telugu)**.
- **Zero external dependencies**: Uses only Python standard library out of the box; optional `.env` support for Gemini or OpenAI API keys.

## Quick Start
```powershell
python server.py
```
Open `http://127.0.0.1:3000` in Chrome or Edge (recommended for Web Speech API voice support).

## Tests
```powershell
python -m unittest discover -s tests -v
```
