/* Multilingual Web Speech API controller — Manual Toggle Continuous Listening
 * - Tap the Yuora Circle (or Mic button) ONCE to start listening.
 * - Keeps listening across pauses, silence, and browser auto-restarts until
 *   you tap the circle (or Mic button) AGAIN to stop & send your full thought.
 * - Never calls getUserMedia right before SpeechRecognition (avoids Windows /
 *   Bluetooth mic-busy race conditions).
 */
(function () {
  const LANG_LOCALES = {
    en: "en-IN",
    hi: "hi-IN",
    te: "te-IN",
  };

  const LANG_FALLBACK_LOCALES = {
    en: ["en-IN", "en-US", "en-GB"],
    hi: ["hi-IN", "en-IN"],
    te: ["te-IN", "en-IN"],
  };

  class YuoraVoice {
    constructor({ onState, onTranscript, onInterim, onNotice, onElapsed }) {
      this.onState = onState || (() => {});
      this.onTranscript = onTranscript || (() => {});
      this.onInterim = onInterim || (() => {});
      this.onNotice = onNotice || (() => {});
      this.onElapsed = onElapsed || (() => {});

      this.recognition = null;
      this.listening = false;        // true while an active user toggle session is open
      this._sessionActive = false;   // single source of truth for manual toggle
      this._userStopped = true;
      this.speaking = false;
      this.autoSpeak = true;
      this.lang = "en";

      this._voicesLoaded = false;
      this._cachedVoices = [];
      this._audio = null;
      this._ttsChunks = [];
      this._ttsAborted = false;
      this._startTimer = null;
      this._speakTimer = null;
      this._flushTimer = null;
      this._restartTimer = null;
      this._silenceTimer = null;
      this._silenceAutoSendMs = 3000; // Auto-send 3 seconds after user finishes speaking
      this._elapsedTimer = null;
      this._sessionStartMs = 0;

      this._localeRetryIdx = 0;
      this._accumulated = "";
      this._sessionFinal = "";
      this._lastInterim = "";
      this._flushed = false;
      this._fastFailCount = 0;
      this._lastRecStartMs = 0;
      this._startRetryCount = 0;

      const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      this.sttSupported = Boolean(SR);
      this.ttsSupported = "speechSynthesis" in window;
      this.isEmbeddedPreview = /Antigravity\/|Electron\//i.test(navigator.userAgent || "");
      this.serverTranscribeReady = false;
      this._mediaRecorder = null;
      this._mediaStream = null;
      this._audioChunks = [];
      this._recordingMode = "stt"; // "stt" | "mediarecorder"
      this._minListenMs = 60000;   // keep timer open at least 1 minute when using MediaRecorder mode

      // Check whether backend has GEMINI_API_KEY / OPENAI_API_KEY for embedded-preview voice transcription
      fetch("/api/health")
        .then((r) => r.json())
        .then((d) => {
          this.serverTranscribeReady = Boolean(d && (d.gemini_configured || d.openai_configured));
        })
        .catch(() => {});

      if (this.ttsSupported) {
        const loadVoices = () => {
          try {
            const v = window.speechSynthesis.getVoices() || [];
            if (v.length) {
              this._cachedVoices = v;
              this._voicesLoaded = true;
            }
          } catch (_) {}
        };
        loadVoices();
        if (typeof window.speechSynthesis.addEventListener === "function") {
          window.speechSynthesis.addEventListener("voiceschanged", loadVoices);
        } else {
          window.speechSynthesis.onvoiceschanged = loadVoices;
        }
      }
    }

    setLanguage(lang) {
      this.lang = ["en", "hi", "te"].includes(lang) ? lang : "en";
      this._localeRetryIdx = 0;
    }

    setAutoSpeak(enabled) {
      this.autoSpeak = Boolean(enabled);
      if (!this.autoSpeak) this.stopSpeaking();
    }

    _clearTimers() {
      for (const k of ["_startTimer", "_flushTimer", "_restartTimer", "_silenceTimer"]) {
        if (this[k]) {
          clearTimeout(this[k]);
          this[k] = null;
        }
      }
      if (this._elapsedTimer) {
        clearInterval(this._elapsedTimer);
        this._elapsedTimer = null;
      }
    }

    _resetSilenceTimer() {
      if (this._silenceTimer) {
        clearTimeout(this._silenceTimer);
        this._silenceTimer = null;
      }
      if (this._userStopped || !this._sessionActive) return;
      this._silenceTimer = setTimeout(() => {
        if (!this._userStopped && this._sessionActive && this._combineText()) {
          this._logEvent("silence_autosend_3s", this.lang, Date.now() - this._sessionStartMs);
          this.stopListening(true);
        }
      }, this._silenceAutoSendMs);
    }

    _startElapsedClock() {
      if (this._elapsedTimer) clearInterval(this._elapsedTimer);
      this._sessionStartMs = Date.now();
      this.onElapsed(0);
      this._elapsedTimer = setInterval(() => {
        if (!this._sessionActive) {
          clearInterval(this._elapsedTimer);
          this._elapsedTimer = null;
          return;
        }
        const secs = Math.floor((Date.now() - this._sessionStartMs) / 1000);
        this.onElapsed(secs);
      }, 500);
    }

    stopSpeaking() {
      this._ttsAborted = true;
      this._ttsChunks = [];
      if (this._speakTimer) {
        clearTimeout(this._speakTimer);
        this._speakTimer = null;
      }
      if (this._audio) {
        try {
          this._audio.pause();
          this._audio.src = "";
        } catch (_) {}
        this._audio = null;
      }
      if (this.ttsSupported) {
        try {
          window.speechSynthesis.cancel();
        } catch (_) {}
      }
      if (this.speaking) {
        this.speaking = false;
        this.onState(this._sessionActive ? "listening" : "idle");
      }
    }

    _combineText() {
      return [this._accumulated, this._sessionFinal, this._lastInterim]
        .filter(Boolean)
        .join(" ")
        .replace(/\s+/g, " ")
        .trim();
    }

    _flushAndSend() {
      if (this._flushed) return;
      this._flushed = true;
      const combined = this._combineText();
      this._clearTimers();
      this._sessionActive = false;
      this.listening = false;
      this._accumulated = "";
      this._sessionFinal = "";
      this._lastInterim = "";
      this.onElapsed(-1);
      this.onInterim("");
      this.onNotice("");
      this.onState(this.speaking ? "speaking" : "idle");
      if (combined) {
        this.onTranscript(combined);
      }
    }

    stopListening(sendTranscript = true) {
      this._userStopped = true;
      this._sessionActive = false;
      if (this._startTimer) {
        clearTimeout(this._startTimer);
        this._startTimer = null;
      }
      if (this._restartTimer) {
        clearTimeout(this._restartTimer);
        this._restartTimer = null;
      }
      if (this._silenceTimer) {
        clearTimeout(this._silenceTimer);
        this._silenceTimer = null;
      }
      if (this._elapsedTimer) {
        clearInterval(this._elapsedTimer);
        this._elapsedTimer = null;
      }

      if (this._recordingMode === "mediarecorder") {
        const mr = this._mediaRecorder;
        this._clearTimers();
        this.onElapsed(-1);
        if (!sendTranscript) {
          this._flushed = true;
          this._audioChunks = [];
          this._sessionActive = false;
          this.listening = false;
          if (mr && mr.state !== "inactive") {
            try { mr.stop(); } catch (_) {}
          }
          if (this._mediaStream) {
            this._mediaStream.getTracks().forEach((tr) => tr.stop());
            this._mediaStream = null;
          }
          this.onNotice("");
          this.onState(this.speaking ? "speaking" : "idle");
          return;
        }
        if (mr && mr.state !== "inactive") {
          try { mr.stop(); } catch (_) {}
        }
        return;
      }

      if (!sendTranscript) {
        this._flushed = true;
        this._accumulated = "";
        this._sessionFinal = "";
        this._lastInterim = "";
        this.listening = false;
        this.onElapsed(-1);
        this.onInterim("");
        this.onNotice("");
        if (this.recognition) {
          try {
            this.recognition.abort();
          } catch (_) {}
        }
        this.onState(this.speaking ? "speaking" : "idle");
        return;
      }

      if (this.recognition) {
        try {
          this.recognition.stop();
        } catch (_) {
          this._flushAndSend();
          return;
        }
        // Flush safely even if browser delays onend
        this._flushTimer = setTimeout(() => {
          this._flushAndSend();
        }, 500);
      } else {
        this._flushAndSend();
      }
    }

    getVoices() {
      if (!this.ttsSupported) return [];
      try {
        const live = window.speechSynthesis.getVoices() || [];
        if (live.length) {
          this._cachedVoices = live;
          this._voicesLoaded = true;
        }
      } catch (_) {}
      return this._cachedVoices;
    }

    _isLikelyFemaleVoice(voice) {
      const name = String((voice && voice.name) || "").toLowerCase();
      if (!name) return false;
      const maleHints = [
        "david", "mark", "ravi", "george", "prabhat", "madhur", "mohan",
        "richard", "daniel", "james", "guy", "ryan", "eric", "andrew",
        "brian", "christopher", "steffan", "roger", "male", "man", "hemant",
      ];
      if (maleHints.some((m) => name.includes(m))) return false;
      const femaleHints = [
        "female", "woman", "girl", "neerja", "heera", "swara", "shruti",
        "kalpana", "zira", "aria", "jenny", "michelle", "ava", "emma",
        "sonia", "libby", "hazel", "susan", "natasha", "clara", "samantha",
        "karen", "moira", "tessa", "veena", "lekha", "chitra", "ananya",
        "kavya", "priya", "sarah", "victoria", "fiona", "google हिन्दी",
        "google uk english female", "google us english",
      ];
      return femaleHints.some((f) => name.includes(f));
    }

    _pickVoice(lang) {
      const voices = this.getVoices();
      const locale = LANG_LOCALES[lang] || "en-IN";
      const prefix = locale.split("-")[0];

      const rank = (v) => {
        const vl = String(v.lang || "").toLowerCase();
        const vn = String(v.name || "").toLowerCase();
        let score = 0;

        // Language match
        if (vl === locale.toLowerCase()) score += 100;
        else if (vl.startsWith(prefix + "-")) score += 80;
        else if (vl === prefix) score += 70;
        else if (lang === "en" && vl.startsWith("en")) score += 50;
        else return -1;

        // Strongly prefer female / girl voices
        const maleHints = [
          "david", "mark", "ravi", "george", "prabhat", "madhur", "mohan",
          "richard", "daniel", "james", "guy", "ryan", "eric", "andrew",
          "brian", "christopher", "steffan", "roger", "male", "hemant",
        ];
        if (this._isLikelyFemaleVoice(v)) score += 60;
        else if (maleHints.some((m) => vn.includes(m))) score -= 45;

        // Prefer natural / neural / Google voices for warmth
        if (vn.includes("natural") || vn.includes("neural") || vn.includes("online")) score += 20;
        if (vn.includes("neerja") || vn.includes("swara") || vn.includes("shruti")) score += 25;
        if (vn.includes("google")) score += 12;
        return score;
      };

      let best = null;
      let bestScore = -1;
      for (const v of voices) {
        const s = rank(v);
        if (s > bestScore) {
          bestScore = s;
          best = v;
        }
      }
      // For English, fall back to any best-ranked English female voice across locales
      if (lang === "en" && best && !this._isLikelyFemaleVoice(best)) {
        const anyEnFemale = voices.find(
          (v) => String(v.lang || "").toLowerCase().startsWith("en") && this._isLikelyFemaleVoice(v)
        );
        if (anyEnFemale) return anyEnFemale;
      }
      return best;
    }

    _chunkTextForTts(text, maxLen = 170) {
      const clean = String(text || "").replace(/\s+/g, " ").trim();
      if (!clean) return [];
      const rawParts = clean.split(/(?<=[.!?।,;:—])\s+/);
      const chunks = [];
      let cur = "";
      for (const part of rawParts) {
        if (!part) continue;
        if ((cur + " " + part).trim().length <= maxLen) {
          cur = (cur + " " + part).trim();
        } else {
          if (cur) chunks.push(cur);
          if (part.length <= maxLen) {
            cur = part;
          } else {
            // Word-split extra-long phrases safely
            let sub = "";
            for (const w of part.split(" ")) {
              if ((sub + " " + w).trim().length <= maxLen) {
                sub = (sub + " " + w).trim();
              } else {
                if (sub) chunks.push(sub);
                sub = w.slice(0, maxLen);
              }
            }
            cur = sub;
          }
        }
      }
      if (cur) chunks.push(cur);
      return chunks;
    }

    _playBackendTts(text, lang) {
      const chunks = this._chunkTextForTts(text, 170);
      if (!chunks.length) return;
      this._ttsAborted = false;
      this._ttsChunks = chunks;

      const playNext = () => {
        if (this._ttsAborted || this._sessionActive || !this._ttsChunks.length) {
          this.speaking = false;
          this._audio = null;
          this.onState(this._sessionActive ? "listening" : "idle");
          return;
        }
        const chunk = this._ttsChunks.shift();
        const ttsLang = lang === "en" ? "en-IN" : lang;
        const url = `/api/tts?lang=${encodeURIComponent(ttsLang)}&q=${encodeURIComponent(chunk)}`;
        const audio = new Audio(url);
        this._audio = audio;
        audio.onplay = () => {
          this.speaking = true;
          this.onNotice("");
          this.onState("speaking");
        };
        audio.onended = () => {
          playNext();
        };
        audio.onerror = () => {
          this.speaking = false;
          this._audio = null;
          this._ttsChunks = [];
          this.onState(this._sessionActive ? "listening" : "idle");
          const msg = {
            te: "తెలుగు వాయిస్ ప్లే చేయలేకపోయాము. Microsoft Edge వాడండి (అందులో Shruti తెలుగు వాయిస్ ఉంటుంది) లేదా Windows Settings → Time & Language → Speech లో తెలుగు ప్యాక్ ఇన్‌స్టాల్ చేయండి.",
            hi: "हिंदी आवाज़ चलाने में समस्या आई। Microsoft Edge आज़माएँ या Windows में हिंदी Speech पैक इंस्टॉल करें।",
            en: "Could not play voice audio. Click ▶ Listen to retry.",
          }[lang];
          this.onNotice(msg);
        };
        audio.play().catch(() => {
          this.speaking = false;
          this._audio = null;
          this._ttsChunks = [];
          this.onState(this._sessionActive ? "listening" : "idle");
          this.onNotice("Browser paused audio autoplay — click ▶ Listen on Yuora's message to hear it.");
        });
      };

      playNext();
    }

    speak(text, force = false) {
      if (!text || (!this.autoSpeak && !force)) return;
      // Never speak over the user while their mic circle is toggled ON
      if (this._sessionActive) return;

      this.stopSpeaking();
      this._ttsAborted = false;

      const doSpeak = () => {
        if (this._sessionActive || this._ttsAborted) return;

        // Detect actual language of the reply text so Telugu/Hindi script ALWAYS uses matching voice
        let targetLang = this.lang;
        if (/[\u0c00-\u0c7f]/.test(text)) targetLang = "te";
        else if (/[\u0900-\u097f]/.test(text)) targetLang = "hi";

        const voice = this.ttsSupported ? this._pickVoice(targetLang) : null;
        const voiceLang = voice ? String(voice.lang || "").toLowerCase() : "";
        const hasNativeIndianEnglish =
          targetLang === "en" &&
          Boolean(voice) &&
          voiceLang === "en-in" &&
          this._isLikelyFemaleVoice(voice);
        const hasNativeRegional =
          (targetLang === "te" || targetLang === "hi") &&
          Boolean(voice) &&
          voiceLang.startsWith(targetLang);

        // Key fix: Chrome on Windows usually lacks en-IN (Indian English), Telugu (te-IN),
        // and Hindi (hi-IN) female OS voices. Use our backend /api/tts natural female voice
        // so English ALWAYS sounds Indian English (en-IN), and Telugu/Hindi ALWAYS speak aloud!
        if (!hasNativeIndianEnglish && !hasNativeRegional) {
          this._playBackendTts(text, targetLang);
          return;
        }

        if (!this.ttsSupported) {
          this._playBackendTts(text, targetLang);
          return;
        }

        const utter = new SpeechSynthesisUtterance(text);
        utter.lang = (voice && voice.lang) || LANG_LOCALES[targetLang] || "en-IN";
        if (voice) utter.voice = voice;
        const isFemale = voice ? this._isLikelyFemaleVoice(voice) : false;
        utter.rate = targetLang === "en" ? 0.99 : 0.94;
        // Natural warm female tone (gentle lift only if OS fell back to a non-female voice)
        utter.pitch = isFemale ? 1.05 : 1.18;

        utter.onstart = () => {
          this.speaking = true;
          this.onState("speaking");
        };
        utter.onend = () => {
          this.speaking = false;
          this.onState(this._sessionActive ? "listening" : "idle");
        };
        utter.onerror = (ev) => {
          this.speaking = false;
          this.onState(this._sessionActive ? "listening" : "idle");
          if (ev && ev.error && ev.error !== "interrupted" && ev.error !== "canceled") {
            this._playBackendTts(text, targetLang);
          }
        };

        try {
          if (window.speechSynthesis.paused) {
            window.speechSynthesis.resume();
          }
          window.speechSynthesis.speak(utter);
        } catch (_) {
          this._playBackendTts(text, targetLang);
        }
      };

      this._speakTimer = setTimeout(doSpeak, 60);
    }

    async _startMediaRecorder() {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.MediaRecorder) {
        this._userStopped = true;
        this._sessionActive = false;
        this.listening = false;
        this._clearTimers();
        this.onElapsed(-1);
        this.onState("idle");
        this.onNotice(
          "This embedded preview window blocks browser speech recognition (error: network at 1.4s). Open http://127.0.0.1:3000 directly in Google Chrome or Microsoft Edge for unlimited continuous voice."
        );
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        if (this._userStopped || !this._sessionActive) {
          stream.getTracks().forEach((tr) => tr.stop());
          return;
        }
        this._mediaStream = stream;
        this._audioChunks = [];
        const mr = new MediaRecorder(stream);
        this._mediaRecorder = mr;
        this._recordingMode = "mediarecorder";

        mr.ondataavailable = (e) => {
          if (e.data && e.data.size > 0) this._audioChunks.push(e.data);
        };
        mr.onstop = async () => {
          if (this._mediaStream) {
            this._mediaStream.getTracks().forEach((tr) => tr.stop());
            this._mediaStream = null;
          }
          const chunks = this._audioChunks;
          this._audioChunks = [];
          this._sessionActive = false;
          this.listening = false;
          this._clearTimers();
          this.onElapsed(-1);
          if (!chunks.length || this._flushed) {
            this.onState("idle");
            return;
          }
          this.onState("thinking");
          this.onNotice("Transcribing your voice recording…");
          const blob = new Blob(chunks, { type: mr.mimeType || "audio/webm" });
          const reader = new FileReader();
          reader.onloadend = async () => {
            const dataUrl = String(reader.result || "");
            const b64 = dataUrl.includes(",") ? dataUrl.split(",", 2)[1] : "";
            try {
              const resp = await fetch("/api/transcribe", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                  audio_base64: b64,
                  mime_type: blob.type || "audio/webm",
                  language: this.lang,
                }),
              });
              const data = await resp.json();
              if (data.ok && data.text) {
                this.onNotice("");
                this.onState("idle");
                this.onTranscript(data.text);
              } else {
                this.onState("idle");
                this.onNotice(data.error || "Could not transcribe recording.");
              }
            } catch (_) {
              this.onState("idle");
              this.onNotice("Failed to send audio for transcription.");
            }
          };
          reader.readAsDataURL(blob);
        };

        mr.start(1000);
        this.onNotice("Recording continuously (1+ min supported). Tap the circle again when done.");
        this.onState("listening");
        this._logEvent("mediarecorder_start", mr.mimeType || "audio/webm", 0);
      } catch (err) {
        this._userStopped = true;
        this._sessionActive = false;
        this.listening = false;
        this._clearTimers();
        this.onElapsed(-1);
        this.onState("idle");
        this.onNotice(`Microphone access failed (${(err && err.name) || "error"}). Allow mic permission or open http://127.0.0.1:3000 in Chrome/Edge.`);
      }
    }

    _friendlyMicError(errCode) {
      if (errCode === "not-allowed" || errCode === "service-not-allowed") {
        return "Microphone permission is blocked. Click the lock/tune icon in your browser address bar, set Microphone to Allow, and tap the circle again.";
      }
      if (errCode === "audio-capture") {
        return "No working microphone was detected (or another app is using it). Check Windows Sound settings and tap the circle again.";
      }
      if (errCode === "network") {
        return "Antigravity's built-in preview window cannot connect to Google's Speech Recognition service (closed after 1.4s with 'network' error). Open http://127.0.0.1:3000 in Google Chrome or Microsoft Edge for unlimited continuous voice (1+ min), OR add GEMINI_API_KEY / OPENAI_API_KEY to .env to record & transcribe inside this window.";
      }
      if (errCode === "language-not-supported") {
        return `Speech recognition isn't available for ${this.lang.toUpperCase()} on this browser. Try English or Chrome/Edge.`;
      }
      return `Voice input issue (${errCode}). Open http://127.0.0.1:3000 in Chrome or Edge, or type your message below.`;
    }

    _logEvent(event, code = "", livedMs = null) {
      try {
        fetch("/api/voice-log", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            event,
            code,
            lived_ms: livedMs,
            locale: LANG_LOCALES[this.lang] || "en-IN",
            ua: navigator.userAgent || "",
          }),
        }).catch(() => {});
      } catch (_) {}
    }

    _beginRecognition(localeOverride = null) {
      if (this._userStopped || !this._sessionActive) return;

      const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      const rec = new SR();
      const candidates = LANG_FALLBACK_LOCALES[this.lang] || ["en-IN", "en-US"];
      const locale = localeOverride || candidates[Math.min(this._localeRetryIdx, candidates.length - 1)] || "en-US";
      rec.lang = locale;
      rec.interimResults = true;
      rec.maxAlternatives = 1;
      rec.continuous = true;

      let retriedLocale = false;
      let fatalError = false;
      this._sessionFinal = "";
      this._lastRecStartMs = Date.now();

      rec.onstart = () => {
        if (this._userStopped || !this._sessionActive) {
          try { rec.stop(); } catch (_) {}
          return;
        }
        this._startRetryCount = 0;
        this.listening = true;
        this.onNotice("");
        this.onState("listening");
        this._logEvent("onstart", locale, 0);
      };

      rec.onresult = (event) => {
        this._fastFailCount = 0; // real speech came through — reset fast-fail guard
        let interim = "";
        let finalizedNow = "";
        for (let i = 0; i < event.results.length; i++) {
          const item = event.results[i];
          const piece = (item && item[0] && item[0].transcript) || "";
          if (item && item.isFinal) {
            finalizedNow += piece + " ";
          } else {
            interim += piece;
          }
        }
        this._sessionFinal = finalizedNow.trim();
        this._lastInterim = interim.trim();
        const liveDisplay = this._combineText();
        if (liveDisplay) {
          this.onInterim(liveDisplay);
          // Restart the 3-second silence countdown on every new spoken word
          this._resetSilenceTimer();
        }
      };

      rec.onerror = (ev) => {
        const code = (ev && ev.error) || "unknown";
        this._logEvent("onerror", code, Date.now() - this._lastRecStartMs);
        // Silence & aborted errors NEVER end the user's speaking turn
        if (code === "no-speech" || code === "aborted") {
          return;
        }

        if (code === "language-not-supported" && this._localeRetryIdx + 1 < candidates.length) {
          this._localeRetryIdx += 1;
          retriedLocale = true;
          this._beginRecognition(candidates[this._localeRetryIdx]);
          return;
        }

        fatalError = true;
        this._userStopped = true;
        this._sessionActive = false;
        this.listening = false;
        this._clearTimers();
        this.onElapsed(-1);
        this.onState("idle");
        this.onNotice(this._friendlyMicError(code));
      };

      rec.onend = () => {
        if (retriedLocale) return;
        const livedMs = Date.now() - this._lastRecStartMs;
        this._logEvent("onend", this._userStopped ? "user_stopped" : (fatalError ? "after_fatal" : "auto_end"), livedMs);

        // Fold this sub-session's captured speech into the running transcript
        if (this._sessionFinal) {
          this._accumulated = [this._accumulated, this._sessionFinal].filter(Boolean).join(" ").replace(/\s+/g, " ").trim();
          this._sessionFinal = "";
        }

        if (this._userStopped || !this._sessionActive) {
          this._flushAndSend();
          return;
        }

        if (fatalError) {
          return;
        }

        // Preserve any trailing interim words when browser auto-restarts after a pause
        if (this._lastInterim) {
          this._accumulated = [this._accumulated, this._lastInterim].filter(Boolean).join(" ").replace(/\s+/g, " ").trim();
          this._lastInterim = "";
          this.onInterim(this._accumulated);
        }

        const livedMsCheck = Date.now() - this._lastRecStartMs;
        if (livedMsCheck < 600) {
          this._fastFailCount += 1;
          if (this._fastFailCount >= 6) {
            this._logEvent("fast_fail_stop", String(this._fastFailCount), livedMsCheck);
            this._userStopped = true;
            this._sessionActive = false;
            this.listening = false;
            this._clearTimers();
            this.onElapsed(-1);
            this.onState("idle");
            this.onNotice(
              "The browser kept closing the microphone automatically (~1s). Embedded preview windows often lack speech service access — open http://127.0.0.1:3000 directly in Google Chrome or Microsoft Edge."
            );
            return;
          }
        } else {
          this._fastFailCount = 0;
        }

        // Keep listening until the user presses the circle again!
        this.onState("listening");
        this._restartTimer = setTimeout(() => {
          if (!this._userStopped && this._sessionActive) {
            this._beginRecognition();
          }
        }, 250);
      };

      this.recognition = rec;
      try {
        rec.start();
      } catch (err) {
        if (this._userStopped || !this._sessionActive) return;
        // Retry briefly if browser reports InvalidStateError while releasing previous session
        if (this._startRetryCount < 3) {
          this._startRetryCount += 1;
          this._restartTimer = setTimeout(() => {
            if (!this._userStopped && this._sessionActive) {
              this._beginRecognition();
            }
          }, 300);
          return;
        }
        this._userStopped = true;
        this._sessionActive = false;
        this.listening = false;
        this._clearTimers();
        this.onElapsed(-1);
        this.onState("idle");
        this.onNotice(
          `Could not start microphone (${(err && err.name) || "error"}). Open http://127.0.0.1:3000 in Google Chrome or Edge and tap the circle again.`
        );
      }
    }

    startListening() {
      // Pressing the circle again ALWAYS stops the active turn & sends everything shared
      if (this._sessionActive) {
        this.stopListening(true);
        return;
      }

      const wasSpeaking = this.speaking;
      // Interrupt Yuora immediately if she's talking
      this.stopSpeaking();

      if (!window.isSecureContext && location.hostname !== "localhost" && location.hostname !== "127.0.0.1") {
        this.onNotice("Voice input requires HTTPS or http://127.0.0.1:3000 / http://localhost:3000.");
        return;
      }

      if (!this.sttSupported) {
        this.onNotice(
          "Your current browser or embedded preview window does not support Web Speech voice input. Open http://127.0.0.1:3000 in Google Chrome or Microsoft Edge to talk to Yuora."
        );
        return;
      }

      this._clearTimers();
      this._userStopped = false;
      this._sessionActive = true;
      this.listening = true;
      this._flushed = false;
      this._accumulated = "";
      this._sessionFinal = "";
      this._lastInterim = "";
      this._fastFailCount = 0;
      this._startRetryCount = 0;

      this.onNotice("");
      this.onState("listening");
      this._startElapsedClock();

      // If running inside Antigravity preview pane AND a backend transcription key is configured,
      // skip Web Speech API completely and use continuous MediaRecorder (supports 1+ min effortlessly!)
      if (this.isEmbeddedPreview && this.serverTranscribeReady) {
        this._startMediaRecorder();
        return;
      }

      this._recordingMode = "stt";
      // Brief delay only if we just interrupted TTS
      const delay = wasSpeaking ? 160 : 0;
      if (delay > 0) {
        this._startTimer = setTimeout(() => {
          this._beginRecognition();
        }, delay);
      } else {
        this._beginRecognition();
      }
    }

    getDiagnostics() {
      const chosen = this._pickVoice(this.lang);
      const voiceLang = chosen ? String(chosen.lang || "").toLowerCase() : "";
      const nativeMatch =
        this.lang === "en"
          ? Boolean(chosen) && voiceLang === "en-in" && this._isLikelyFemaleVoice(chosen)
          : Boolean(chosen) && voiceLang.startsWith(this.lang);
      return {
        sttSupported: this.sttSupported,
        ttsSupported: this.ttsSupported,
        secureContext: Boolean(window.isSecureContext),
        voiceCount: this.getVoices().length,
        hasLangVoice: nativeMatch,
        selectedVoiceName: nativeMatch
          ? `${chosen.name} (${chosen.lang})`
          : this.lang === "en"
              ? "Indian English Female (/api/tts · en-IN)"
              : `Cloud Female Voice (/api/tts · ${this.lang.toUpperCase()})`,
        selectedIsFemale: nativeMatch ? this._isLikelyFemaleVoice(chosen) : true,
        locale: LANG_LOCALES[this.lang] || "en-IN",
      };
    }
  }

  window.YuoraVoice = YuoraVoice;
})();
