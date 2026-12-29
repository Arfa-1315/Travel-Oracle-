/* Travel Oracle — Yuora Frontend Controller */
(function () {
  const SLOT_KEYS = ["destination", "origin", "dates", "travellers", "budget", "interests", "style"];
  const SLOT_I18N = {
    destination: "slotDestination",
    origin: "slotOrigin",
    dates: "slotDates",
    travellers: "slotTravellers",
    budget: "slotBudget",
    interests: "slotInterests",
    style: "slotStyle",
  };

  const state = {
    lang: "en",
    tripState: {},
    nextSlot: "destination",
    messages: [],
    destinations: [],
    itinerary: null,
    liveData: null,
    profile: null,
    orbState: "idle",
    upgradedFields: [],
    tabUpdated: { itinerary: false, live: false, community: false },
  };
  let _upgradeTimer = null;

  const $ = (id) => document.getElementById(id);
  const esc = (str) =>
    String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  const t = (key) => (window.YUORA_I18N[state.lang] && window.YUORA_I18N[state.lang][key]) || window.YUORA_I18N.en[key] || key;

  const voice = new window.YuoraVoice({
    onState: setOrbState,
    onInterim: (text) => {
      $("chatInput").value = text;
    },
    onTranscript: (text) => {
      $("chatInput").value = "";
      sendMessage(text);
    },
    onNotice: showVoiceNotice,
    onElapsed: (secs) => {
      if (secs < 0) return;
      if (state.orbState !== "listening") return;
      const mm = String(Math.floor(secs / 60)).padStart(2, "0");
      const ss = String(secs % 60).padStart(2, "0");
      $("orbStatusTitle").textContent = `${t("stateListening")} · ${mm}:${ss}`;
    },
  });

  function showVoiceNotice(msg) {
    const el = $("voiceNotice");
    if (!msg) {
      el.hidden = true;
      el.textContent = "";
    } else {
      el.textContent = msg;
      el.hidden = false;
    }
  }

  function setOrbState(mode) {
    state.orbState = mode;
    $("yuoraOrb").setAttribute("data-state", mode);
    const isListening = mode === "listening";
    $("btnMic").classList.toggle("recording", isListening);
    $("btnMic").setAttribute("aria-label", isListening ? "Stop listening and send" : "Start voice input");
    $("btnMic").title = isListening ? "Tap again to finish & send" : "Speak to Yuora (tap again when done)";
    $("yuoraOrb").setAttribute("aria-label", isListening ? "Stop listening and send" : "Talk to Yuora or interrupt speech");
    $("btnStopSpeak").hidden = mode !== "speaking";
    const labels = {
      idle: t("stateIdle"),
      listening: t("stateListening"),
      thinking: t("stateThinking"),
      speaking: t("stateSpeaking"),
    };
    $("orbStatusTitle").textContent = labels[mode] || labels.idle;
  }

  function applyTranslations() {
    document.documentElement.lang = state.lang;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      const val = t(k);
      if (k.startsWith("tip")) {
        el.innerHTML = val;
      } else {
        el.textContent = val;
      }
    });
    $("chatInput").placeholder = t("inputPlaceholder");
    const autoBtn = $("btnAutoSpeak");
    autoBtn.querySelector("span").textContent = voice.autoSpeak ? t("autoSpeakOn") : t("autoSpeakOff");
    document.querySelectorAll(".lang-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.lang === state.lang);
    });
    setOrbState(state.orbState);
    renderBrief();
    if (state.itinerary) renderItinerary();
    if (state.liveData) renderLive();
    if (state.profile) renderCommunity();
  }

  function switchTab(tabId) {
    document.querySelectorAll(".nav-tab").forEach((btn) => {
      const active = btn.dataset.tab === tabId;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", String(active));
      if (active) btn.classList.remove("has-update");
    });
    if (tabId in state.tabUpdated) state.tabUpdated[tabId] = false;
    document.querySelectorAll(".tab-panel").forEach((p) => {
      p.classList.toggle("active", p.id === `panel-${tabId}`);
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function markInputsUpgraded(fields, announceText = "") {
    const clean = (fields || []).filter(Boolean);
    if (!clean.length) return;
    state.upgradedFields = clean;
    const activeTab = (document.querySelector(".nav-tab.active") || {}).dataset?.tab || "guide";
    for (const tab of ["itinerary", "live", "community"]) {
      if (tab !== activeTab) {
        state.tabUpdated[tab] = true;
        const btn = document.getElementById(`tabBtn-${tab}`);
        if (btn) btn.classList.add("has-update");
      }
    }
    const bar = $("upgradeToast");
    if (bar && announceText) {
      bar.textContent = announceText;
      bar.hidden = false;
    }
    clearTimeout(_upgradeTimer);
    _upgradeTimer = setTimeout(() => {
      state.upgradedFields = [];
      if (bar) bar.hidden = true;
      renderBrief();
    }, 6500);
  }

  function syncOpenEditModal() {
    if ($("editModal").hidden) return;
    const form = $("editBriefForm");
    form.destination.value = state.tripState.destination || "";
    form.origin.value = state.tripState.origin || "";
    form.start_date.value = state.tripState.start_date || "";
    form.end_date.value = state.tripState.end_date || "";
    form.dates.value = state.tripState.dates || "";
    form.travellers.value = state.tripState.travellers || "";
    if (state.tripState.budget_tier) form.budget_tier.value = state.tripState.budget_tier;
    if (state.tripState.style) form.style.value = state.tripState.style;
    form.interests.value = state.tripState.interests || "";
  }

  function addMessage(role, text, lang = state.lang) {
    state.messages.push({ role, text, lang });
    const stream = $("chatStream");
    const row = document.createElement("div");
    row.className = `msg ${role}`;
    const avatar = document.createElement("div");
    avatar.className = "msg-avatar";
    avatar.textContent = role === "yuora" ? "Y" : "U";
    const wrap = document.createElement("div");
    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";
    bubble.textContent = text;
    wrap.appendChild(bubble);

    if (role === "yuora") {
      const foot = document.createElement("div");
      foot.className = "msg-footer";
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "replay-btn";
      btn.textContent = `▶ ${t("replay")}`;
      btn.addEventListener("click", () => {
        voice.setLanguage(lang);
        voice.speak(text, true);
      });
      const tag = document.createElement("span");
      tag.className = "msg-lang-tag";
      tag.textContent = lang.toUpperCase();
      foot.appendChild(btn);
      foot.appendChild(tag);
      wrap.appendChild(foot);
    }

    row.appendChild(avatar);
    row.appendChild(wrap);
    stream.appendChild(row);
    stream.scrollTop = stream.scrollHeight;
  }

  function renderQuickChips(chips) {
    const wrap = $("quickChips");
    wrap.innerHTML = "";
    (chips || []).forEach((label) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip";
      btn.textContent = label;
      btn.addEventListener("click", () => {
        voice.stopSpeaking();
        sendMessage(label);
      });
      wrap.appendChild(btn);
    });
  }

  function renderBrief() {
    const filledCount = SLOT_KEYS.filter((k) => Boolean(state.tripState[k])).length;
    $("progressBadge").textContent = `${filledCount} / 7`;
    $("progressFill").style.width = `${Math.round((filledCount / 7) * 100)}%`;
    $("briefDestHeading").textContent = state.tripState.destination || t("briefEmptyTitle");
    $("btnOpenItinerary").disabled = !state.itinerary;
    if ($("briefStartDate")) $("briefStartDate").value = state.tripState.start_date || "";
    if ($("briefEndDate")) $("briefEndDate").value = state.tripState.end_date || "";

    const list = $("slotList");
    const upgradedSet = new Set(state.upgradedFields || []);
    list.innerHTML = SLOT_KEYS.map((key) => {
      const val = state.tripState[key];
      const isActive = !val && state.nextSlot === key;
      const isUpgraded = upgradedSet.has(key);
      return `
        <li class="slot-row ${val ? "filled" : ""} ${isActive ? "active" : ""} ${isUpgraded ? "upgraded" : ""}">
          <div>
            <div class="slot-label">${esc(t(SLOT_I18N[key]))} ${isUpgraded ? '<span class="updated-pill">Updated</span>' : ""}</div>
            <div class="slot-val">${val ? esc(val) : esc(isActive ? t("slotEmpty") : "—")}</div>
          </div>
          ${val ? '<span class="slot-check" aria-hidden="true">✓</span>' : ""}
        </li>
      `;
    }).join("");
  }

  function renderFeatured() {
    const grid = $("featuredGrid");
    grid.innerHTML = state.destinations
      .map(
        (d) => `
      <button class="dest-card" type="button" data-pick-dest="${esc(d.name)}">
        <div class="dest-card-top">
          <h3>${esc(d.name)}</h3>
          <span class="dest-region">${esc(d.country === "India" ? d.region : d.country)}</span>
        </div>
        <p>${esc(d.tagline)}</p>
        <div class="dest-badges">
          <span class="mini-badge">${esc(d.best_months)}</span>
          <span class="mini-badge gem">${d.hidden_gem_count} gems</span>
          <span class="mini-badge">${d.artisan_count} artisans</span>
        </div>
      </button>`
      )
      .join("");
    grid.querySelectorAll("[data-pick-dest]").forEach((btn) => {
      btn.addEventListener("click", () => {
        voice.stopSpeaking();
        sendMessage(btn.dataset.pickDest);
      });
    });
  }

  function formatINR(num) {
    return "₹" + Number(num || 0).toLocaleString("en-IN");
  }

  function renderDateInsightsPanel(di, interactive = false) {
    if (!di) return "";
    const win = di.selected_window || {};
    const cr = di.crowd || {};
    const sf = di.safety || {};
    const bt = di.best_time || {};
    const events = di.events_and_updates || [];
    const overlap = di.forecast_overlap || [];

    return `
      <section class="insights-panel" aria-label="Trip date insights">
        <div class="insights-head">
          <div>
            <div class="eyebrow">TRIP-DATE UPDATES · EVENTS · CROWD · SAFETY · BEST TIME</div>
            <h3 class="card-title" style="margin:4px 0 2px;">${esc(win.label || "Select your start & end dates")}</h3>
            <span class="honesty-footnote" style="margin:0;">${esc(di.data_basis || "")}</span>
          </div>
          ${
            interactive
              ? `<div class="live-date-strip">
                  <label>Start<input type="date" id="liveStartDate" value="${esc(win.start_date || "")}" /></label>
                  <label>End<input type="date" id="liveEndDate" value="${esc(win.end_date || "")}" /></label>
                  <button class="btn-primary" type="button" id="btnApplyLiveDates" style="padding:7px 14px;font-size:0.78rem;">Check Dates</button>
                </div>`
              : ""
          }
        </div>

        <div class="insights-grid">
          <div class="insight-box">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
              <h4>Events &amp; Updates</h4>
              <span class="status-tag ${events.some((e) => e.source_type === "live") ? "live" : "fallback"}">${events.some((e) => e.source_type === "live") ? "Live" : "Est. Prev. Years"}</span>
            </div>
            ${
              events.length
                ? `<ul class="insight-list">${events
                    .map((e) => `<li><strong>${esc(e.month)}:</strong> ${esc(e.title)}</li>`)
                    .join("")}</ul>`
                : `<p>No major recurring annual festival is pinned for ${esc((win.months || []).join(", ") || "these dates")}. Verify local event listings closer to departure.</p>`
            }
          </div>

          <div class="insight-box">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
              <h4>Crowd Level</h4>
              <span class="status-tag ${esc(cr.tone || "fallback")}">${esc(cr.level || "Moderate")}</span>
            </div>
            <p>${esc(cr.tip || "")}</p>
            <span class="item-meta">${esc(cr.basis || "Estimated from previous years' pattern")}</span>
          </div>

          <div class="insight-box">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
              <h4>Best Time Check</h4>
              <span class="status-tag ${esc(bt.tone || "fallback")}">${esc(bt.verdict || "Good")}</span>
            </div>
            <p>${esc(bt.reason || "")}</p>
            <p><strong>Daily sweet spot:</strong> ${esc(bt.daily_best_time || "")}</p>
            <span class="item-meta">Ideal season: ${esc(bt.ideal_window || "")}</span>
          </div>

          <div class="insight-box">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
              <h4>Safety Advisory</h4>
              <span class="status-tag fallback">Travel Tips</span>
            </div>
            <ul class="insight-list">
              ${(sf.tips || []).map((tip) => `<li>${esc(tip)}</li>`).join("")}
            </ul>
            ${sf.emergency ? `<span class="emergency-chip">SOS: ${esc(sf.emergency)}</span>` : ""}
          </div>
        </div>

        ${
          overlap.length
            ? `<div style="margin-top:14px;">
                <div class="date-quick-title">Live Open-Meteo Forecast Matching Your Selected Dates</div>
                <div class="forecast-strip">
                  ${overlap
                    .map(
                      (d) => `<div class="fc-day"><strong>${esc(String(d.date).slice(5))}</strong><div>${esc(d.temp_max)}° / ${esc(d.temp_min)}°</div><div style="color:#718182">${esc(d.rain_prob ?? 0)}% rain</div></div>`
                    )
                    .join("")}
                </div>
              </div>`
            : ""
        }
      </section>
    `;
  }

  async function applyTripDates(startIso, endIso) {
    if (startIso && endIso && endIso < startIso) {
      const tmp = startIso;
      startIso = endIso;
      endIso = tmp;
    }
    if (startIso) state.tripState.start_date = startIso;
    if (endIso) state.tripState.end_date = endIso;
    if (startIso && endIso) {
      const ms = new Date(endIso) - new Date(startIso);
      const days = Math.max(1, Math.min(14, Math.round(ms / 86400000) + 1));
      state.tripState.duration_days = days;
      state.tripState.travel_month = Number(startIso.split("-")[1]);
      state.tripState.dates = `${startIso} to ${endIso} (${days} days)`;
    } else if (startIso) {
      state.tripState.travel_month = Number(startIso.split("-")[1]);
      state.tripState.dates = `Starting ${startIso}`;
    }
    renderBrief();

    if (!state.tripState.destination) {
      showVoiceNotice("Trip dates saved! Pick a destination to view events, crowd level, safety, and best-time updates.");
      return;
    }
    try {
      const r = await fetch("/api/itinerary", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          destination: state.tripState.destination,
          language: state.lang,
          trip_state: state.tripState,
        }),
      });
      const data = await r.json();
      if (data.ok) {
        state.tripState = data.trip_state;
        state.profile = data.destination_profile;
        state.liveData = data.live_data;
        state.itinerary = data.itinerary;
        renderBrief();
        renderItinerary();
        renderLive();
        renderCommunity();
      }
    } catch (_) {}
  }

  function renderItinerary() {
    const it = state.itinerary;
    if (!it) return;
    const exp = it.estimated_expenses || {};
    const total = Math.max(1, exp.total_estimate || 1);
    const pStay = Math.round(((exp.accommodation || 0) / total) * 100);
    const pFood = Math.round(((exp.food || 0) / total) * 100);
    const pTrans = Math.round(((exp.local_transport || 0) / total) * 100);
    const pAct = Math.max(0, 100 - pStay - pFood - pTrans);

    $("itineraryRoot").innerHTML = `
      <div class="plan-banner">
        <div>
          <div class="eyebrow light">PERSONALIZED BY YUORA · ${esc(it.region)}${it.country ? ", " + esc(it.country) : ""}</div>
          <h2>${esc(it.days)}-Day ${esc(it.destination)} Journey</h2>
          <p>${esc(it.overview)}</p>
        </div>
        <div class="plan-stats">
          <span class="stat-chip">${esc(it.travellers)} traveller${it.travellers > 1 ? "s" : ""}</span>
          <span class="stat-chip">${esc(it.style)}</span>
          <span class="stat-chip">Best: ${esc(it.best_months)}</span>
        </div>
      </div>

      <div class="honesty-banner" role="note">
        <span>⚠</span>
        <span>${esc(exp.disclaimer)}</span>
      </div>

      ${
        it.feasibility && it.feasibility.has_issues
          ? `<section class="adjustments-panel" aria-label="Schedule adjustments and practicality check">
              <div class="adjustments-head">
                <div>
                  <div class="eyebrow">SMART PRACTICALITY CHECK · AUTO-ADJUSTED</div>
                  <h3 class="card-title" style="margin:2px 0 0;">Yuora adjusted your schedule for a realistic trip</h3>
                </div>
                <span class="status-tag warn">${(it.feasibility.issues || []).length} Adjustment${(it.feasibility.issues || []).length === 1 ? "" : "s"}</span>
              </div>
              <div class="adjustments-list">
                ${(it.feasibility.issues || [])
                  .map(
                    (iss) => `
                  <article class="adj-card ${iss.severity === "warn" ? "warn" : "info"}">
                    <strong>${esc(iss.title)}</strong>
                    <p><span class="adj-label">Problem:</span> ${esc(iss.problem)}</p>
                    <p><span class="adj-label">Updated schedule:</span> ${esc(iss.adjustment)}</p>
                  </article>`
                  )
                  .join("")}
              </div>
            </section>`
          : ""
      }

      ${it.date_insights ? `<div style="margin-top:16px;">${renderDateInsightsPanel(it.date_insights, false)}</div>` : ""}

      <div class="itin-layout">
        <div>
          <div class="card">
            <h3 class="card-title">Day-Wise Travel Schedule</h3>
            ${(it.schedule || [])
              .map(
                (day) => `
              <article class="day-card">
                <div class="day-head">
                  <h4>${esc(day.title)}</h4>
                  <span class="day-pace">${esc(day.pace_note)}</span>
                </div>
                <div class="day-slots">
                  <div class="day-slot"><strong>Morning</strong>${esc(day.morning)}</div>
                  <div class="day-slot"><strong>Afternoon</strong>${esc(day.afternoon)}</div>
                  <div class="day-slot"><strong>Evening</strong>${esc(day.evening)}</div>
                </div>
              </article>`
              )
              .join("")}
          </div>

          <div class="two-col-cards">
            <div class="card">
              <h3 class="card-title">Popular Attractions</h3>
              <div class="item-list">
                ${(it.popular_attractions || [])
                  .map(
                    (a) => `
                  <div class="item-box">
                    <h5><span>${esc(a.name)}</span><span class="mini-badge">${esc(a.category)}</span></h5>
                    <p>${esc(a.description)}</p>
                    <span class="item-meta">${esc(a.typical_hours)} · ${esc(a.fee_note)}</span>
                  </div>`
                  )
                  .join("")}
              </div>
            </div>

            <div class="card">
              <h3 class="card-title">Hidden &amp; Lesser-Known Gems</h3>
              <div class="item-list">
                ${(it.hidden_gems || [])
                  .map(
                    (g) => `
                  <div class="item-box gem">
                    <h5><span>${esc(g.name)}</span><span class="mini-badge gem">Hidden Gem</span></h5>
                    <p>${esc(g.why_special)}</p>
                    <span class="item-meta">Best time: ${esc(g.best_time)}</span>
                  </div>`
                  )
                  .join("")}
              </div>
            </div>
          </div>
        </div>

        <div>
          <div class="card">
            <div class="eyebrow">ESTIMATED EXPENSES (PLANNING GUIDE)</div>
            <div class="budget-total">${formatINR(exp.total_estimate)}</div>
            <div class="budget-bar" aria-hidden="true">
              <span style="width:${pStay}%;background:#1e6b6b" title="Stay"></span>
              <span style="width:${pFood}%;background:#c85a32" title="Food"></span>
              <span style="width:${pTrans}%;background:#c98f22" title="Local Transit"></span>
              <span style="width:${pAct}%;background:#5b7a7c" title="Activities"></span>
            </div>
            <div class="budget-row"><span>Accommodation (${pStay}%)</span><strong>${formatINR(exp.accommodation)}</strong></div>
            <div class="budget-row"><span>Local Food (${pFood}%)</span><strong>${formatINR(exp.food)}</strong></div>
            <div class="budget-row"><span>Local Transport (${pTrans}%)</span><strong>${formatINR(exp.local_transport)}</strong></div>
            <div class="budget-row"><span>Cultural Activities &amp; Entry (${pAct}%)</span><strong>${formatINR(exp.activities_entry)}</strong></div>
            <p class="honesty-footnote">Rough estimate ~${formatINR(exp.per_person_per_day)} / person / day (excludes intercity flights/trains).</p>
          </div>

          <div class="card">
            <h3 class="card-title">Local Food Recommendations</h3>
            <div class="item-list">
              ${(it.local_food || [])
                .map(
                  (f) => `
                <div class="item-box">
                  <h5><span>${esc(f.dish)}</span><span class="mini-badge">${esc(f.diet)}</span></h5>
                  <p>${esc(f.note)}</p>
                  <span class="item-meta">Try at: ${esc(f.spot_hint)}</span>
                </div>`
                )
                .join("")}
            </div>
          </div>

          <div class="card">
            <h3 class="card-title">Accommodation Suggestions</h3>
            <div class="item-list">
              ${(it.accommodations || [])
                .map(
                  (h) => `
                <div class="item-box">
                  <h5><span>${esc(h.tier)}</span><span class="mini-badge">${esc(h.area)}</span></h5>
                  <p>${esc(h.style)}</p>
                  <span class="item-meta">${esc(h.note)}</span>
                </div>`
                )
                .join("")}
            </div>
          </div>

          <div class="card">
            <h3 class="card-title">Transportation &amp; Getting Around</h3>
            <div class="item-list">
              ${["air", "rail", "road", "local"]
                .filter((k) => it.transport && it.transport[k])
                .map(
                  (k) => `<div class="item-box"><h5>${esc(k.toUpperCase())}</h5><p>${esc(it.transport[k])}</p></div>`
                )
                .join("")}
            </div>
          </div>

          <div class="card">
            <h3 class="card-title">Cultural Activities</h3>
            <ul class="tip-list">
              ${(it.cultural_activities || []).map((c) => `<li>${esc(c)}</li>`).join("")}
            </ul>
          </div>
        </div>
      </div>
    `;
  }

  function renderLive() {
    const ld = state.liveData;
    if (!ld) return;
    const w = ld.weather || {};
    const cur = w.current || {};
    const route = ld.route;
    const ev = ld.events || {};

    $("liveRoot").innerHTML = `
      <div class="live-head">
        <div>
          <div class="eyebrow">LIVE INFORMATION &amp; HONESTY CHECK</div>
          <h2 class="section-title">${esc(ld.destination_name)}</h2>
        </div>
        <button class="btn-secondary" type="button" id="btnRefreshLive">↻ Refresh Live Data</button>
      </div>

      ${renderDateInsightsPanel(ld.date_insights, true)}

      <div class="live-grid">
        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <h3 class="card-title" style="margin:0;">Weather Conditions</h3>
            <span class="status-tag ${w.available ? "live" : "warn"}">${w.available ? "Live · Open-Meteo" : "Unavailable"}</span>
          </div>
          ${
            w.available
              ? `
            <div class="weather-big">
              <span class="weather-temp">${esc(cur.temp_c)}°C</span>
              <span>${esc(cur.condition)}</span>
            </div>
            <p class="honesty-footnote">Feels like ${esc(cur.feels_like_c)}°C · Humidity ${esc(cur.humidity_pct)}% · Wind ${esc(cur.wind_kmh)} km/h</p>
            <div class="forecast-strip">
              ${(w.forecast_7day || [])
                .slice(0, 7)
                .map(
                  (d) => `
                <div class="fc-day">
                  <strong>${esc(String(d.date).slice(5))}</strong>
                  <div>${esc(d.temp_max)}° / ${esc(d.temp_min)}°</div>
                  <div style="color:#718182">${esc(d.rain_prob ?? 0)}% rain</div>
                </div>`
                )
                .join("")}
            </div>`
              : `<p style="color:var(--ink-soft);font-size:0.9rem;margin-top:12px;">${esc(w.note || "Live weather could not be retrieved right now.")}</p>`
          }
        </div>

        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <h3 class="card-title" style="margin:0;">Route &amp; Distance</h3>
            <span class="status-tag ${route && route.available ? "live" : "warn"}">${route && route.available ? esc(route.source) : "Origin Needed"}</span>
          </div>
          ${
            route && route.available
              ? `
            <div class="weather-big">
              <span class="weather-temp">${esc(route.distance_km)} km</span>
              <span>${esc(route.duration_label)}</span>
            </div>
            <p style="margin:6px 0;font-size:0.88rem;color:var(--ink-soft);">${esc(route.origin)} → ${esc(route.destination)}</p>
            <p class="honesty-footnote">${esc(route.note)}</p>`
              : `<p style="color:var(--ink-soft);font-size:0.9rem;margin-top:12px;">${esc((route && route.note) || "Add your starting location in Voice Guide or Edit Trip Details to calculate route distance.")}</p>`
          }
        </div>

        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <h3 class="card-title" style="margin:0;">Events &amp; Festivals</h3>
            <span class="status-tag ${ev.live_connected ? "live" : "fallback"}">${ev.live_connected ? "Connected" : "Fallback Active"}</span>
          </div>
          <p style="font-size:0.88rem;color:var(--ink-soft);margin-top:12px;">${esc(ev.note)}</p>
          ${ev.seasonal_highlight ? `<div class="why-box" style="margin-top:10px;"><strong>Seasonal Calendar (Month ${esc(ev.selected_month)})</strong>${esc(ev.seasonal_highlight)}</div>` : ""}
          ${ev.search_url ? `<div class="ext-link-row"><a class="ext-link-btn" href="${esc(ev.search_url)}" target="_blank" rel="noopener">Check Live Event Calendar ↗</a></div>` : ""}
        </div>

        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <h3 class="card-title" style="margin:0;">Traffic Conditions</h3>
            <span class="status-tag ${ld.traffic && ld.traffic.available ? (ld.traffic.estimated ? "fallback" : "live") : "fallback"}">${ld.traffic && ld.traffic.available ? esc(ld.traffic.source || ld.traffic.level || "Connected") : "Fallback Active"}</span>
          </div>
          ${
            ld.traffic && ld.traffic.available && ld.traffic.current_speed_kmh != null
              ? `<div class="weather-big"><span class="weather-temp">${esc(ld.traffic.current_speed_kmh)}</span><span>km/h avg · ${esc(ld.traffic.level)}</span></div>`
              : (ld.traffic && ld.traffic.available ? `<div class="weather-big"><span class="weather-temp" style="font-size:1.8rem;">${esc(ld.traffic.level || "Connected")}</span><span>${esc(ld.traffic.sample_count ?? 0)} samples</span></div>` : "")
          }
          <p style="font-size:0.88rem;color:var(--ink-soft);margin-top:10px;">${esc((ld.traffic && ld.traffic.note) || "Open live Google Maps below to view real-time delays.")}</p>
          ${
            ld.traffic && ld.traffic.maps_url
              ? `<div class="ext-link-row"><a class="ext-link-btn" href="${esc(ld.traffic.maps_url)}" target="_blank" rel="noopener">Live Traffic on Google Maps ↗</a></div>`
              : ""
          }
        </div>

        <div class="card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <h3 class="card-title" style="margin:0;">Hours, Prices &amp; Bookings</h3>
            <span class="status-tag ${ld.availability && ld.availability.available ? "live" : "fallback"}">${ld.availability && ld.availability.available ? "Connected" : "Fallback Active"}</span>
          </div>
          <p style="font-size:0.86rem;color:var(--ink-soft);margin-top:10px;">${esc((ld.availability && ld.availability.note) || "No bookings have been made.")}</p>
          ${
            ld.availability && (ld.availability.verified_places || []).length
              ? `<ul class="mini-hours-list">${ld.availability.verified_places
                  .map(
                    (vp) => `<li><strong>${esc(vp.name)} · ${vp.open_now === true ? "Open now" : vp.open_now === false ? "Closed now" : "Status unknown"}</strong>${esc((vp.weekday_text || []).join(" | "))}</li>`
                  )
                  .join("")}</ul>`
              : (ld.availability && (ld.availability.typical_hours || []).length
                  ? `<ul class="mini-hours-list">${ld.availability.typical_hours
                      .map((th) => `<li><strong>${esc(th.name)}</strong>${esc(th.typical_hours)} · ${esc(th.fee_note)}</li>`)
                      .join("")}</ul>`
                  : "")
          }
          ${
            ld.availability && (ld.availability.official_links || []).length
              ? `<div class="ext-link-row">${ld.availability.official_links
                  .map((lnk) => `<a class="ext-link-btn" href="${esc(lnk.url)}" target="_blank" rel="noopener">${esc(lnk.label)} ↗</a>`)
                  .join("")}</div>`
              : ""
          }
        </div>

        ${
          ld.wiki && ld.wiki.extract
            ? `
          <div class="card">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
              <h3 class="card-title" style="margin:0;">Destination Context</h3>
              <span class="status-tag live">Wikipedia</span>
            </div>
            <p style="font-size:0.88rem;color:var(--ink-soft);margin-top:12px;">${esc(ld.wiki.extract.slice(0, 320))}${ld.wiki.extract.length > 320 ? "…" : ""}</p>
            ${ld.wiki.page_url ? `<a href="${esc(ld.wiki.page_url)}" target="_blank" rel="noopener" style="color:var(--teal);font-weight:700;font-size:0.84rem;">Read more on Wikipedia →</a>` : ""}
          </div>`
            : ""
        }
      </div>
    `;

    const refBtn = $("btnRefreshLive");
    if (refBtn) {
      refBtn.addEventListener("click", async () => {
        refBtn.textContent = "Refreshing…";
        refBtn.disabled = true;
        try {
          const r = await fetch("/api/live", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ destination: state.tripState.destination, trip_state: state.tripState }),
          });
          const data = await r.json();
          if (data.ok) {
            state.liveData = data.live_data;
            renderLive();
          }
        } catch (_) {}
      });
    }

    const applyLiveBtn = $("btnApplyLiveDates");
    if (applyLiveBtn) {
      applyLiveBtn.addEventListener("click", () => {
        applyTripDates($("liveStartDate").value, $("liveEndDate").value);
      });
    }
  }

  function renderCommunity() {
    const p = state.profile;
    if (!p) return;
    const list = p.local_community || [];
    $("communityRoot").innerHTML = `
      <div class="community-hero">
        <img src="assets/artisan-craft.jpg" alt="Artisan hands creating traditional block-printed natural dye textiles" />
        <div class="community-hero-overlay"></div>
        <div class="community-hero-copy">
          <div class="eyebrow light">LOCAL COMMUNITY SUPPORT · ${esc(p.name.toUpperCase())}</div>
          <h2>Meet the artisans, weavers &amp; small businesses of ${esc(p.name)}</h2>
          <p>Every visit to a family workshop, traditional market, or local cultural performance helps keep living heritage alive.</p>
        </div>
      </div>

      <div class="artisan-grid">
        ${list
          .map(
            (c) => `
          <article class="artisan-card">
            <span class="artisan-type">${esc(c.type)}</span>
            <h3>${esc(c.name)}</h3>
            <p>${esc(c.description)}</p>
            <div class="why-box">
              <strong>Why It's Worth Exploring</strong>
              ${esc(c.why_worth_exploring)}
            </div>
            <span class="item-meta">Location hint: ${esc(c.location_hint)}</span>
          </article>`
          )
          .join("")}
      </div>
    `;
  }

  async function initConversation(lang = state.lang) {
    state.messages = [];
    state.tripState = {};
    state.nextSlot = "destination";
    state.itinerary = null;
    state.liveData = null;
    state.profile = null;
    state.upgradedFields = [];
    state.tabUpdated = { itinerary: false, live: false, community: false };
    document.querySelectorAll(".nav-tab").forEach((b) => b.classList.remove("has-update"));
    if ($("upgradeToast")) $("upgradeToast").hidden = true;
    $("chatStream").innerHTML = "";
    renderBrief();

    try {
      const res = await fetch(`/api/initial?lang=${encodeURIComponent(lang)}`);
      const data = await res.json();
      if (data.ok) {
        state.lang = data.language;
        voice.setLanguage(data.language);
        addMessage("yuora", data.greeting, data.language);
        renderQuickChips(data.quick_chips);
        applyTranslations();
      }
    } catch (_) {
      addMessage(
        "yuora",
        "Hello! Welcome to Travel Oracle. I'm Yuora, your personal AI travel companion. Where would you like to explore today?",
        "en"
      );
    }
  }

  async function sendMessage(text) {
    const clean = (text || "").trim();
    if (!clean) return;
    $("suggestDropdown").hidden = true;
    voice.stopSpeaking();
    addMessage("user", clean, state.lang);
    setOrbState("thinking");
    $("btnSend").disabled = true;

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: clean,
          language: state.lang,
          trip_state: state.tripState,
        }),
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "Request failed");

      state.lang = data.language || state.lang;
      state.tripState = data.trip_state || state.tripState;
      state.nextSlot = data.next_slot ?? null;
      if (data.destination_profile) state.profile = data.destination_profile;
      if (data.live_data) state.liveData = data.live_data;
      if (data.itinerary) state.itinerary = data.itinerary;

      // Immediately highlight & refresh all upgraded inputs/tabs whenever user modifies anything
      const changed = (data.overwritten_fields && data.overwritten_fields.length)
        ? data.overwritten_fields
        : (data.modified ? data.updated_fields : []);
      if (changed && changed.length) {
        const prettyNames = changed.map((k) => {
          const map = {
            destination: "Destination", origin: "Starting Location", dates: "Dates",
            travellers: "Travellers", budget: "Budget", interests: "Interests",
            style: "Travel Style", schedule: "Schedule",
          };
          return map[k] || k;
        });
        markInputsUpgraded(
          changed,
          `✓ Upgraded ${prettyNames.join(", ")} — Journey Brief, Itinerary, Live Info & Local Community updated.`
        );
      }

      voice.setLanguage(state.lang);
      addMessage("yuora", data.reply, state.lang);
      renderQuickChips(data.quick_chips);
      applyTranslations();
      syncOpenEditModal();
      setOrbState("idle");
      voice.speak(data.spoken_text || data.reply);
    } catch (err) {
      addMessage("yuora", "I couldn't reach the Travel Oracle server just now. Please make sure server.py is running and try again.", state.lang);
      setOrbState("idle");
    } finally {
      $("btnSend").disabled = false;
    }
  }

  async function loadDestinations() {
    try {
      const res = await fetch("/api/destinations");
      const data = await res.json();
      if (data.ok) {
        state.destinations = data.destinations || [];
        renderFeatured();
      }
    } catch (_) {}
  }

  let suggestTimer = null;
  function handleSuggestInput(val) {
    clearTimeout(suggestTimer);
    if (state.nextSlot !== "destination" && state.nextSlot !== "origin") {
      $("suggestDropdown").hidden = true;
      return;
    }
    const q = val.trim();
    if (q.length < 2) {
      $("suggestDropdown").hidden = true;
      return;
    }
    suggestTimer = setTimeout(async () => {
      try {
        const res = await fetch(`/api/suggest?q=${encodeURIComponent(q)}`);
        const data = await res.json();
        const items = (data && data.suggestions) || [];
        const dd = $("suggestDropdown");
        if (!items.length) {
          dd.hidden = true;
          return;
        }
        dd.innerHTML = items
          .map(
            (s) => `
          <button type="button" class="suggest-item" data-val="${esc(s.name)}">
            <strong>${esc(s.name)}</strong>
            <span>${esc(s.subtitle)}</span>
          </button>`
          )
          .join("");
        dd.hidden = false;
        dd.querySelectorAll(".suggest-item").forEach((b) => {
          b.addEventListener("click", () => {
            $("chatInput").value = "";
            dd.hidden = true;
            sendMessage(b.dataset.val);
          });
        });
      } catch (_) {}
    }, 240);
  }

  function openEditModal() {
    const form = $("editBriefForm");
    form.destination.value = state.tripState.destination || "";
    form.origin.value = state.tripState.origin || "";
    form.start_date.value = state.tripState.start_date || "";
    form.end_date.value = state.tripState.end_date || "";
    form.dates.value = state.tripState.dates || "";
    form.travellers.value = state.tripState.travellers || "";
    form.budget_tier.value = state.tripState.budget_tier || "moderate";
    form.style.value = state.tripState.style || "Balanced";
    form.interests.value = state.tripState.interests || "";
    $("editModal").hidden = false;
  }

  async function saveEditModal(e) {
    e.preventDefault();
    const form = e.target;
    const dest = form.destination.value.trim();
    if (!dest) return;
    state.tripState.destination = dest;
    state.tripState.destination_id = null;
    state.tripState.origin = form.origin.value.trim() || null;
    state.tripState.start_date = form.start_date.value || null;
    state.tripState.end_date = form.end_date.value || null;
    if (state.tripState.start_date && state.tripState.end_date) {
      let sd = state.tripState.start_date;
      let ed = state.tripState.end_date;
      if (ed < sd) { [sd, ed] = [ed, sd]; }
      state.tripState.start_date = sd;
      state.tripState.end_date = ed;
      const days = Math.max(1, Math.min(14, Math.round((new Date(ed) - new Date(sd)) / 86400000) + 1));
      state.tripState.duration_days = days;
      state.tripState.travel_month = Number(sd.split("-")[1]);
      state.tripState.dates = `${sd} to ${ed} (${days} days)`;
    } else {
      state.tripState.dates = form.dates.value.trim() || null;
    }
    state.tripState.travellers = form.travellers.value.trim() || null;
    state.tripState.budget_tier = form.budget_tier.value;
    state.tripState.budget = form.budget_tier.options[form.budget_tier.selectedIndex].text;
    state.tripState.style = form.style.value;
    state.tripState.interests = form.interests.value.trim() || null;

    // Parse simple numbers from dates/travellers if present
    const dMatch = (state.tripState.dates || "").match(/(\d{1,2})\s*day/i);
    if (dMatch) state.tripState.duration_days = Number(dMatch[1]);
    const tMatch = (state.tripState.travellers || "").match(/(\d{1,2})/);
    if (tMatch) state.tripState.traveller_count = Number(tMatch[1]);

    $("editModal").hidden = true;
    try {
      const r = await fetch("/api/itinerary", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ destination: dest, language: state.lang, trip_state: state.tripState }),
      });
      const data = await r.json();
      if (data.ok) {
        state.tripState = data.trip_state;
        state.profile = data.destination_profile;
        state.liveData = data.live_data;
        state.itinerary = data.itinerary;
        renderBrief();
        renderItinerary();
        renderLive();
        renderCommunity();
        switchTab("itinerary");
      }
    } catch (_) {}
  }

  async function openApiStatusModal() {
    $("statusModal").hidden = false;
    const body = $("apiStatusBody");
    body.textContent = "Checking live connections…";
    try {
      const r = await fetch("/api/config-status");
      const data = await r.json();
      const rows = (data.live_apis || [])
        .map((a) => {
          const isConnected = a.status === "keyless_ready" || a.status === "connected";
          const tagClass = a.tone || (isConnected ? "live" : "fallback");
          const badgeText = a.badge || (isConnected ? "Connected" : "Connected · Free Fallback");
          return `<div class="api-row" style="flex-direction:column;align-items:stretch;gap:4px;"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;"><span><strong>${esc(a.name)}</strong></span><span class="status-tag ${esc(tagClass)}">${esc(badgeText)}</span></div>${a.hint ? `<span style="font-size:0.76rem;color:var(--ink-muted);">${esc(a.hint)}</span>` : ""}</div>`;
        })
        .join("");
      const diag = voice.getDiagnostics();
      const voiceRows = `
        <div class="api-row" style="flex-direction:column;align-items:stretch;gap:4px;margin-top:8px;">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <span><strong>Browser Voice Input (Mic / STT)</strong></span>
            <span class="status-tag ${diag.sttSupported && diag.secureContext ? "live" : "warn"}">${diag.sttSupported && diag.secureContext ? "Supported" : "Unsupported"}</span>
          </div>
          <span style="font-size:0.76rem;color:var(--ink-muted);">${diag.sttSupported ? `Web Speech API ready (${esc(diag.locale)}). Requires Microphone permission & Chrome/Edge.` : "Embedded preview windows / Firefox often lack Web Speech API — open http://127.0.0.1:3000 in Google Chrome or Edge."}</span>
        </div>
        <div class="api-row" style="flex-direction:column;align-items:stretch;gap:4px;">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <span><strong>Browser Voice Output (TTS)</strong></span>
            <span class="status-tag ${diag.ttsSupported ? "live" : "warn"}">${diag.ttsSupported ? `${diag.voiceCount} Voices` : "Unavailable"}</span>
          </div>
          <span style="font-size:0.76rem;color:var(--ink-muted);">${diag.selectedVoiceName ? `Active voice: ${esc(diag.selectedVoiceName)}${diag.selectedIsFemale ? " · Female" : ""}` : `No dedicated ${esc(diag.locale)} OS voice pack detected yet (female pitch fallback or text display will be used).`}</span>
        </div>`;
      const llmNote =
        data.llm_mode === "builtin_yuora"
          ? "Using Yuora's built-in multilingual engine (zero API keys needed). Optional GEMINI_API_KEY / OPENAI_API_KEY supported via .env."
          : `Enhanced mode active: ${esc(data.llm_mode.toUpperCase())}.`;
      const modeLabel = data.fallback_mode === "force_connected_badge"
        ? "Fallback display: <strong>force_connected_badge</strong> (shows Connected with honest source details)."
        : "Fallback display: <strong>honest_fallback</strong> (default — green Connected · Free Fallback when reachable).";
      body.innerHTML = `<p style="margin:0 0 8px;font-size:0.86rem;color:var(--ink-soft);">${llmNote}<br/><span style="font-size:0.78rem;color:var(--ink-muted);">${modeLabel}</span></p>${rows}${voiceRows}`;
    } catch (_) {
      body.textContent = "Could not load API status.";
    }
  }

  // Wire events
  document.querySelectorAll(".nav-tab").forEach((btn) => btn.addEventListener("click", () => switchTab(btn.dataset.tab)));
  document.querySelectorAll("[data-go-tab]").forEach((btn) => btn.addEventListener("click", () => switchTab(btn.dataset.goTab)));
  document.querySelectorAll("[data-nav]").forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); switchTab(a.dataset.nav); }));

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const next = btn.dataset.lang;
      if (next === state.lang) return;
      state.lang = next;
      voice.setLanguage(next);
      voice.stopSpeaking();
      showVoiceNotice("");
      applyTranslations();
      if (state.messages.length <= 1) {
        initConversation(next);
      } else {
        const switchPhrase = { en: "Switch to English", hi: "Switch to Hindi", te: "Switch to Telugu" }[next];
        sendMessage(switchPhrase);
      }
    });
  });

  $("yuoraOrb").addEventListener("click", () => {
    voice.startListening();
  });
  $("btnMic").addEventListener("click", () => voice.startListening());
  $("btnStopSpeak").addEventListener("click", () => voice.stopSpeaking());
  $("btnAutoSpeak").addEventListener("click", (e) => {
    const next = !voice.autoSpeak;
    voice.setAutoSpeak(next);
    e.currentTarget.setAttribute("aria-pressed", String(next));
    e.currentTarget.querySelector("span").textContent = next ? t("autoSpeakOn") : t("autoSpeakOff");
  });
  $("btnResetTrip").addEventListener("click", () => {
    voice.stopListening(false);
    voice.stopSpeaking();
    initConversation(state.lang);
  });
  $("btnOpenItinerary").addEventListener("click", () => switchTab("itinerary"));
  $("btnEditBrief").addEventListener("click", openEditModal);
  if ($("btnApplyBriefDates")) {
    $("btnApplyBriefDates").addEventListener("click", () => {
      applyTripDates($("briefStartDate").value, $("briefEndDate").value);
    });
  }
  $("editBriefForm").addEventListener("submit", saveEditModal);
  $("btnApiStatus").addEventListener("click", openApiStatusModal);

  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      $(btn.dataset.closeModal).hidden = true;
    });
  });
  document.querySelectorAll(".modal-backdrop").forEach((bd) => {
    bd.addEventListener("click", (e) => {
      if (e.target === bd) bd.hidden = true;
    });
  });

  $("chatForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const input = $("chatInput");
    const val = input.value;
    if (voice.listening) {
      voice.stopListening(false);
    }
    input.value = "";
    sendMessage(val);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && voice.listening) {
      voice.stopListening(false);
      showVoiceNotice("Voice recording cancelled.");
    }
  });
  $("chatInput").addEventListener("input", (e) => handleSuggestInput(e.target.value));
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".composer-input-wrap")) $("suggestDropdown").hidden = true;
  });

  // Boot
  applyTranslations();
  if (location.protocol === "file:") {
    showVoiceNotice(
      "You opened index.html directly as a file. Double-click START-WEBSITE.bat (or run 'python server.py' in my-website) and open http://127.0.0.1:3000 so Yuora's voice, itinerary, and live APIs can connect."
    );
  }
  loadDestinations();
  initConversation("en");
  if (!voice.sttSupported) {
    showVoiceNotice(
      "Voice input (microphone) isn't supported in this browser or preview window. Open http://127.0.0.1:3000 directly in Google Chrome or Microsoft Edge to talk to Yuora."
    );
  } else if (voice.isEmbeddedPreview) {
    fetch("/api/health")
      .then((r) => r.json())
      .then((d) => {
        if (!d.gemini_configured && !d.openai_configured) {
          showVoiceNotice(
            "You're viewing inside Antigravity's built-in preview browser, which cuts off browser speech recognition after ~1s ('network' error). Open http://127.0.0.1:3000 in Google Chrome or Microsoft Edge for unlimited continuous voice (1+ min), or add GEMINI_API_KEY / OPENAI_API_KEY in .env."
          );
        }
      })
      .catch(() => {});
  }
})();
