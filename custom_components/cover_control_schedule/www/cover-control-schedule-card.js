/*
 * Cover Control & Schedule – Lovelace-Karten
 *   custom:cover-control-schedule-card      eine Jalousie (Positions-Taster, Zeitplan)
 *   custom:cover-control-schedule-hub-card  Zentrale für mehrere Jalousien
 *
 * Optik angelehnt an "prism-shutter" aus dem Prism Dashboard (BangerTech, MIT License).
 * Die Karte baut ihr DOM nur einmal auf und ändert danach nur Text, Klassen und Breiten:
 * Taster flackern nicht und Klicks gehen nicht verloren.
 */
(() => {
  const DOMAIN = "cover_control_schedule";
  const VERSION = "2026.12.22";

  // ------------------------------------------------------------------ Texte
  const TEXTS = {
    de: {
      closed: "Geschlossen", open: "Offen", open_pct: "% offen", opening: "Öffnet …", closing: "Schließt …",
      unavailable: "Nicht erreichbar", automation: "Automatik", schedule: "Zeitplan",
      opens_at: "öffnet {t}", closes_at: "schließt {t}", auto_on: "Automatik aktiv", auto_off: "Automatik aus",
      profile: "Profil", active: "aktiv", activate: "Aktivieren", mode: "Modus",
      modes: { weekdays_weekend: "Werktage + Wochenende", weekdays_sat_sun: "Mo–Fr + Sa + So", mon_sat_sun: "Mo–Sa + So", daily: "Täglich", custom: "Eigener Wochenplan" },
      cell_hint: "Symbol antippen: Uhrzeit → Sonne → Helligkeit", unchanged: "unverändert", tomorrow: "morgen",
      contact_open: "offen", contact_closed: "geschlossen",
      lux_hub_hint: "Lux-Schwelle in der Jalousie-Karte",
      free_today: "Heute frei ({n}): Plan von {d}", from_calendar: "Kalender", special_days: "Nächste besondere Tage",
      tomorrow_cap: "Morgen", applies: "Es gilt", edit_profile: "Profil bearbeiten",
      close: "Schließen", all_profiles: "alle Profile", backup: "Sichern & Laden", export: "Profile exportieren", import: "Profile importieren",
      backup_hint: "Export speichert alle Profile der ausgewählten Jalousien als Datei. Import liest sie für die ausgewählten Jalousien wieder ein.",
      confirm_title: "Wirklich überschreiben?", overwrite: "Überschreiben",
      confirm_mode: "Der Zeitplan-Modus „{m}“ wird bei {n} Jalousien gesetzt:\n{list}",
      confirm_copy: "{what} von „{src}“ überschreibt die Zeitpläne von {n} Jalousien:\n{list}",
      confirm_times: "Die Zeiten werden bei {n} Jalousien überschrieben:\n{list}",
      confirm_import: "Die Profile von {n} Jalousien werden mit der Sicherung überschrieben:\n{list}",
      import_error: "Die Datei ist keine Sicherung von Cover Control & Schedule.", import_none: "In der Datei steht keine der ausgewählten Jalousien.", applies_now: "gilt gerade", calendar_based: "Kalenderbasiert",
      calendar_based_hint: "Steht ein Termin in einem Kalender der Zentrale (Urlaub, Ferien, Feiertag), gilt das zugehörige Profil, sonst „{p}“.",
      fixed_hint: "Festes Profil: Kalender werden ignoriert.",
      auto_on_hint: "An – die Jalousie fährt nach diesem Zeitplan", auto_off_hint: "Aus – der Zeitplan fährt die Jalousie nicht",
      trig_open_sun: "Sonnenaufgang", trig_close_sun: "Sonnenuntergang",
      groups: { wd: "Mo–Fr", we: "Sa–So", sa: "Samstag", ms: "Mo–Sa", su: "Sonntag", all: "Täglich",
        d0: "Montag", d1: "Dienstag", d2: "Mittwoch", d3: "Donnerstag", d4: "Freitag", d5: "Samstag", d6: "Sonntag" },
      days_short: ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
      open_ev: "Öffnen", close_ev: "Schließen", trig_time: "Uhrzeit", trig_sun: "Sonne", trig_lux: "Helligkeit",
      position: "Position", offset: "Versatz", latest: "spätestens", earliest: "frühestens",
      from: "ab", until: "bis", threshold: "Schwelle", save: "Speichern", saved: "Gespeichert",
      discard: "Verwerfen", today: "Heute", week: "Wochenübersicht", new_profile: "Neues Profil",
      rename: "Umbenennen", delete: "Löschen", period: "Zeitraum", period_none: "kein Zeitraum",
      name: "Name", ok: "OK", cancel: "Abbrechen", remove_period: "Zeitraum entfernen",
      contacts_open: "{c} offen", close_waits: "Schließen wartet", vent: "Lüftungsposition {p} %",
      sun_hint: "Sonnenauf-/-untergang ± Versatz, frühestens/spätestens wie unten",
      lux_hint: "Fährt, sobald die Helligkeit {d} Min. über/unter der Schwelle liegt",
      col_open_time: "Öffnen", col_close_time: "Schließen", col_open_from: "Öffnen ab", col_close_until: "Schließen bis",
      unsaved: "Nicht gespeicherte Änderungen", no_schedule: "Für diese Jalousie ist kein Zeitplan eingerichtet.",
      del_confirm: "Profil „{p}“ löschen?", base_hint: "Grundprofil", run_open: "Jetzt öffnen", run_close: "Jetzt schließen",
      hub_title: "Jalousien-Zentrale", covers: "Jalousien", all: "Alle", none: "Keine", selected: "{n} von {m} ausgewählt",
      move: "Fahren", profiles: "Profile", apply: "Übernehmen", week_plan: "Wochenplan", plan_of: "Plan von",
      to: "Nach", active_profile: "Aktives Profil", new_profile_dots: "Neues Profil …", copy: "In Auswahl kopieren",
      set_slot: "Zeiten für alle setzen", set: "Setzen", result_skipped: "übersprungen", tap_hint: "Tippen: Profil wählen · Lange drücken: Zeitraum, Umbenennen, Löschen",
      nothing_selected: "Keine Jalousie ausgewählt.", new_in_selected: "Neues Profil in Auswahl",
      on: "Ein", off: "Aus", auto_count: "{n}/{m} an",
      settings: "Einstellungen", settings_loading: "Einstellungen werden geladen …", settings_saved: "Gespeichert – die Einstellungen werden übernommen.",
      settings_error: "Fehler", settings_denied: "Keine Berechtigung für die Einstellungen.", settings_confirm: "Rückfrage",
    },
    en: {
      closed: "Closed", open: "Open", open_pct: "% open", opening: "Opening …", closing: "Closing …",
      unavailable: "Unavailable", automation: "Automation", schedule: "Schedule",
      opens_at: "opens {t}", closes_at: "closes {t}", auto_on: "Automation on", auto_off: "Automation off",
      profile: "Profile", active: "active", activate: "Activate", mode: "Mode",
      modes: { weekdays_weekend: "Weekdays + weekend", weekdays_sat_sun: "Mon–Fri + Sat + Sun", mon_sat_sun: "Mon–Sat + Sun", daily: "Daily", custom: "Custom week plan" },
      cell_hint: "Tap the icon: time → sun → illuminance", unchanged: "unchanged", tomorrow: "tomorrow",
      contact_open: "open", contact_closed: "closed",
      lux_hub_hint: "lux threshold in the cover card",
      free_today: "Day off today ({n}): plan of {d}", from_calendar: "calendar", special_days: "Next special days",
      tomorrow_cap: "Tomorrow", applies: "Applies", edit_profile: "Edit profile",
      close: "Close", all_profiles: "all profiles", backup: "Backup & restore", export: "Export profiles", import: "Import profiles",
      backup_hint: "Export saves all profiles of the selected covers to a file. Import reads them back for the selected covers.",
      confirm_title: "Really overwrite?", overwrite: "Overwrite",
      confirm_mode: "Schedule mode “{m}” will be set for {n} covers:\n{list}",
      confirm_copy: "{what} of “{src}” overwrites the schedules of {n} covers:\n{list}",
      confirm_times: "The times of {n} covers will be overwritten:\n{list}",
      confirm_import: "The profiles of {n} covers will be overwritten with the backup:\n{list}",
      import_error: "This file is not a Cover Control & Schedule backup.", import_none: "The file contains none of the selected covers.", applies_now: "applies now", calendar_based: "Calendar-based",
      calendar_based_hint: "If a hub calendar has an event (vacation, school holidays, public holiday), its profile applies, otherwise “{p}”.",
      fixed_hint: "Fixed profile: calendars are ignored.",
      auto_on_hint: "On – the cover moves on this schedule", auto_off_hint: "Off – the schedule does not move the cover",
      trig_open_sun: "Sunrise", trig_close_sun: "Sunset",
      groups: { wd: "Mon–Fri", we: "Sat–Sun", sa: "Saturday", ms: "Mon–Sat", su: "Sunday", all: "Daily",
        d0: "Monday", d1: "Tuesday", d2: "Wednesday", d3: "Thursday", d4: "Friday", d5: "Saturday", d6: "Sunday" },
      days_short: ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"],
      open_ev: "Open", close_ev: "Close", trig_time: "Time", trig_sun: "Sun", trig_lux: "Illuminance",
      position: "Position", offset: "Offset", latest: "at the latest", earliest: "at the earliest",
      from: "from", until: "until", threshold: "Threshold", save: "Save", saved: "Saved",
      discard: "Discard", today: "Today", week: "Week overview", new_profile: "New profile",
      rename: "Rename", delete: "Delete", period: "Period", period_none: "no period",
      name: "Name", ok: "OK", cancel: "Cancel", remove_period: "Remove period",
      contacts_open: "{c} open", close_waits: "closing waits", vent: "Vent position {p} %",
      sun_hint: "Sunrise/sunset ± offset, earliest/latest as below",
      lux_hint: "Moves once illuminance stays above/below the threshold for {d} min",
      col_open_time: "Open", col_close_time: "Close", col_open_from: "Open from", col_close_until: "Close until",
      unsaved: "Unsaved changes", no_schedule: "This cover has no schedule set up.",
      del_confirm: "Delete profile “{p}”?", base_hint: "Base profile", run_open: "Open now", run_close: "Close now",
      hub_title: "Cover hub", covers: "Covers", all: "All", none: "None", selected: "{n} of {m} selected",
      move: "Move", profiles: "Profiles", apply: "Apply", week_plan: "Week plan", plan_of: "Plan of",
      to: "To", active_profile: "Active profile", new_profile_dots: "New profile …", copy: "Copy to selection",
      set_slot: "Set times for all", set: "Set", result_skipped: "skipped", tap_hint: "Tap: select profile · Long press: period, rename, delete",
      nothing_selected: "No cover selected.", new_in_selected: "New profile in selection",
      on: "On", off: "Off", auto_count: "{n}/{m} on",
      settings: "Settings", settings_loading: "Loading settings …", settings_saved: "Saved – the settings are being applied.",
      settings_error: "Error", settings_denied: "No permission for the settings.", settings_confirm: "Question",
    },
  };
  const GROUPS = {
    weekdays_weekend: ["wd", "we"], weekdays_sat_sun: ["wd", "sa", "su"], mon_sat_sun: ["ms", "su"], daily: ["all"],
    custom: ["d0", "d1", "d2", "d3", "d4", "d5", "d6"],
  };
  const GROUP_ICONS = {
    wd: "mdi:briefcase-outline", we: "mdi:sofa-outline", sa: "mdi:cart-outline", ms: "mdi:calendar-week", su: "mdi:sofa-outline",
    all: "mdi:calendar-today", d0: "mdi:alpha-m-circle-outline", d1: "mdi:alpha-d-circle-outline",
    d2: "mdi:alpha-m-circle-outline", d3: "mdi:alpha-d-circle-outline", d4: "mdi:alpha-f-circle-outline",
    d5: "mdi:alpha-s-circle-outline", d6: "mdi:alpha-s-circle-outline",
  };

  const lang = (hass) => ((hass?.locale?.language || hass?.language || "en").startsWith("de") ? "de" : "en");
  const txt = (hass) => TEXTS[lang(hass)];
  const fmt = (s, vars) => String(s).replace(/\{(\w+)\}/g, (_, k) => (vars[k] ?? ""));
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const clone = (o) => JSON.parse(JSON.stringify(o));
  const toMin = (hhmm) => { const [h, m] = String(hhmm || "0:0").split(":").map(Number); return (h || 0) * 60 + (m || 0); };

  /** Doppelte Gerätenamen wie "Jakob Jalousie Jakob Jalousie" kürzen. */
  function cleanName(name) {
    const s = String(name || "").trim();
    const words = s.split(/\s+/);
    if (words.length % 2 === 0) {
      const half = words.length / 2;
      if (words.slice(0, half).join(" ") === words.slice(half).join(" ")) return words.slice(0, half).join(" ");
    }
    return s;
  }

  function findSchedule(hass, cover) {
    if (!hass || !cover) return null;
    for (const [id, st] of Object.entries(hass.states)) {
      if (id.startsWith("sensor.") && st.attributes?.cover_entity === cover && st.attributes?.profiles) return st;
    }
    return null;
  }
  function findHub(hass) {
    if (!hass) return null;
    for (const [id, st] of Object.entries(hass.states)) {
      if (id.startsWith("sensor.") && st.attributes?.cover_control_schedule_hub) return st;
    }
    return null;
  }
  // Linien-Symbole für Fenster und Türen, übernommen aus der ezaiot-Thermostat-Karte (PZ_CONTACT_SVG)
  const CONTACT_SVG = {
    window: '<rect x="3.5" y="3.5" width="17" height="17" rx="1.5"/><path d="M12 3.5v17M3.5 12h17"/>',
    window_open: '<rect x="3.5" y="3.5" width="17" height="17" rx="1.5" opacity=".45"/><path d="M3.5 3.5 12 1.8v20.4l-8.5-1.7z" fill="currentColor" fill-opacity=".18"/><path d="M7.75 2.65v18.7M3.5 12H12"/>',
    door: '<path d="M6.5 20.5V5a1.5 1.5 0 0 1 1.5-1.5h8A1.5 1.5 0 0 1 17.5 5v15.5M4 20.5h16"/><circle cx="14.6" cy="12.5" r=".6" fill="currentColor"/>',
    door_open: '<path d="M6.5 20.5V5a1.5 1.5 0 0 1 1.5-1.5h8A1.5 1.5 0 0 1 17.5 5v15.5M4 20.5h16" opacity=".45"/><path d="M6.5 3.5 13.5 1.8v20.4l-7-1.7z" fill="currentColor" fill-opacity=".18"/><circle cx="11.6" cy="12.3" r=".6" fill="currentColor"/>',
  };
  /** Benutzerrechte nach dem gemeinsamen Standard: <prefix>_visible_users + <prefix>_visible_mode (only/except).
   *  Keine Auswahl = alle. In der Editor-Vorschau sehen Admins immer alles. */
  function canSee(cfg, hass, prefix, preview) {
    const p = prefix ? `${prefix}_` : "";
    const users = cfg?.[`${p}visible_users`] || [];
    if (!users.length || !hass?.user) return true;
    if (preview && hass.user.is_admin) return true;
    const inList = users.includes(hass.user.id);
    return (cfg[`${p}visible_mode`] || "only") === "except" ? !inList : inList;
  }
  /** Hell? "prism_light" immer, "prism_auto" (Standard) folgt dem Hell-/Dunkelmodus von Home Assistant. */
  const isLight = (style, hass) => style === "prism_light" || ((style || "prism_auto") === "prism_auto" && hass?.themes?.darkMode === false);
  const STYLE_FIELD = { name: "card_style", selector: { select: { mode: "dropdown", options: [
    { value: "prism_auto", label: "Automatisch (folgt Home Assistant)" },
    { value: "prism", label: "Dunkel" },
    { value: "prism_light", label: "Hell" },
  ] } } };

  // Farben im Karten-Editor (Farbwähler, gespeichert als [r, g, b]); leer = Standard
  // Farben im Karten-Editor: Quelle Standard (blau/weiß), Zentrale (global) oder eigene Farben
  const COLOR_FIELDS = [
    { name: "color_mode", selector: { select: { mode: "dropdown", options: [
      { value: "global", label: "Wie Zentrale (globale Farben)" },
      { value: "default", label: "Standard (Symbole blau, Text weiß)" },
      { value: "custom", label: "Eigene Farben (unten)" },
    ] } } },
    { type: "grid", name: "", schema: [
      { name: "icon_color", selector: { color_rgb: {} } },
      { name: "text_color", selector: { color_rgb: {} } },
    ] },
  ];
  const rgb = (c) => (Array.isArray(c) && c.length === 3 ? `rgb(${c.map(Number).join(",")})` : typeof c === "string" && c ? c : null);
  /** Farbquelle: „custom“ = eigene Farben, „default“ = Standard, sonst (Standard) die globalen Farben der Zentrale.
   *  Ältere Karten mit eigenen Farben, aber ohne color_mode, bleiben bei ihren Farben. */
  function applyColors(el, cfg, hass) {
    const mode = cfg?.color_mode || (cfg?.icon_color || cfg?.text_color ? "custom" : "global");
    let ic = null, tx = null;
    if (mode === "custom") { ic = rgb(cfg.icon_color); tx = rgb(cfg.text_color); }
    else if (mode === "global") { const a = findHub(hass)?.attributes || {}; ic = rgb(a.icon_color); tx = rgb(a.text_color); }
    for (const v of ["--pz-blue", "--pz-blue-ink", "--pz-blue-2", "--pz-icon"]) ic ? el.style.setProperty(v, ic) : el.style.removeProperty(v);
    tx ? el.style.setProperty("--pz-text", tx) : el.style.removeProperty("--pz-text");
  }

  function allSchedules(hass) {
    const out = [];
    if (!hass) return out;
    for (const [id, st] of Object.entries(hass.states)) {
      if (id.startsWith("sensor.") && st.attributes?.cover_entity && st.attributes?.profiles) out.push(st);
    }
    return out;
  }
  function coverPos(st) {
    if (!st) return 0;
    const p = st.attributes?.current_position;
    if (p !== undefined && p !== null) return Number(p);
    return st.state === "open" ? 100 : 0;
  }
  async function callWithResponse(hass, service, data) {
    try {
      const res = await hass.callWS({ type: "call_service", domain: DOMAIN, service, service_data: data, return_response: true });
      return res?.response || {};
    } catch (e) {
      // Ältere Dienste ohne Antwort
      if (String(e?.message || e).includes("response")) { await hass.callService(DOMAIN, service, data); return {}; }
      throw e;
    }
  }

  // ------------------------------------------------------------------ Einstellungen in der Karte
  // Gemeinsamer Benutzerrechte-Standard: Admins und die Benutzer aus „Wer darf Einstellungen ändern“
  // (Optionen der Zentrale) sehen das Zahnrad. Die Integration prüft bei jedem Speichern selbst.
  const _allowCache = new Map();
  /** target: "hub" oder die cover.*-Entität. Ergebnis 5 Minuten zwischengespeichert. */
  function settingsAllowed(hass, target) {
    if (!hass?.user || !target) return Promise.resolve(false);
    const key = `${hass.user.id}|${target}`;
    const hit = _allowCache.get(key);
    if (hit && Date.now() - hit.at < 300000) return hit.p;
    const msg = { type: `${DOMAIN}/settings/get`, schema: false, ...(target === "hub" ? { hub: true } : { entity_id: target }) };
    const p = hass.callWS(msg).then((r) => !!r?.allowed, () => false);
    _allowCache.set(key, { at: Date.now(), p });
    return p;
  }

  /** ha-form ist für Nicht-Admins nicht immer geladen; über einen Karten-Editor nachladen. */
  async function ensureHaForm() {
    if (customElements.get("ha-form")) return;
    try {
      const helpers = await window.loadCardHelpers?.();
      const card = await helpers?.createCardElement({ type: "entities", entities: [] });
      await card?.constructor?.getConfigElement?.();
    } catch (e) { /* weiter unten warten */ }
    await Promise.race([customElements.whenDefined("ha-form"), new Promise((r) => setTimeout(r, 6000))]);
  }

  /** Startwerte wie im Optionen-Dialog von Home Assistant (default, sonst suggested_value). */
  function formData(schema) {
    const data = {};
    for (const f of schema || []) {
      if (f.type === "expandable") data[f.name] = formData(f.schema);
      else if (f.default !== undefined) data[f.name] = f.default;
      else if (f.description?.suggested_value !== undefined) data[f.name] = f.description.suggested_value;
    }
    return data;
  }

  class CcsSettingsDialog extends HTMLElement {
    open(hass, target, title) {
      this._hass = hass;
      this._target = target;
      this._title = title;
      this.attachShadow({ mode: "open" });
      const t = txt(hass);
      this.shadowRoot.innerHTML = `<style>
        :host { position: fixed; inset: 0; z-index: 10001; display: flex; align-items: center; justify-content: center;
          padding: 16px; box-sizing: border-box; background: rgba(0, 0, 0, 0.55); }
        .dlg { width: 100%; max-width: 620px; max-height: calc(100vh - 32px); display: flex; flex-direction: column; box-sizing: border-box;
          border-radius: 24px; overflow: hidden; color: var(--primary-text-color);
          background: var(--ha-card-background, var(--card-background-color, #1c1c1e)); border: 1px solid var(--divider-color);
          box-shadow: 0 24px 60px -12px rgba(0, 0, 0, 0.7); font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif); }
        .head { display: flex; align-items: center; gap: 12px; padding: 16px 18px; border-bottom: 1px solid var(--divider-color); }
        .head ha-icon { color: var(--primary-color); }
        .head .tt { flex: 1; min-width: 0; }
        .head .t1 { font-size: 1.15rem; font-weight: 600; }
        .head .t2 { font-size: 0.85rem; color: var(--secondary-text-color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .x { cursor: pointer; padding: 6px; border-radius: 50%; display: flex; }
        .x:hover { background: color-mix(in srgb, var(--primary-text-color) 8%, transparent); }
        .body { padding: 8px 18px 16px; overflow-y: auto; flex: 1; }
        .desc { color: var(--secondary-text-color); font-size: 0.9rem; margin: 8px 0 12px; white-space: pre-line; }
        .msg { margin: 10px 0 0; padding: 10px 12px; border-radius: 12px; font-size: 0.92rem; white-space: pre-line; }
        .msg.err { color: var(--error-color, #db4437); background: color-mix(in srgb, var(--error-color, #db4437) 12%, transparent); }
        .msg.ok { color: var(--success-color, #43a047); background: color-mix(in srgb, var(--success-color, #43a047) 12%, transparent); }
        .msg.ask { background: color-mix(in srgb, var(--primary-color) 10%, transparent); }
        .foot { display: flex; gap: 10px; justify-content: flex-end; flex-wrap: wrap; padding: 12px 18px; border-top: 1px solid var(--divider-color); }
        button { font: inherit; font-weight: 500; cursor: pointer; border-radius: 12px; padding: 9px 16px; border: 1px solid var(--divider-color);
          background: none; color: var(--primary-text-color); }
        button.primary { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); }
        button:disabled { opacity: 0.5; cursor: default; }
      </style>
      <div class="dlg" role="dialog" aria-modal="true">
        <div class="head"><ha-icon icon="mdi:cog"></ha-icon>
          <div class="tt"><div class="t1">${esc(t.settings)}</div><div class="t2">${esc(title || "")}</div></div>
          <div class="x" data-act="close" title="${esc(t.close)}"><ha-icon icon="mdi:close"></ha-icon></div></div>
        <div class="body"><div class="desc">${esc(t.settings_loading)}</div></div>
        <div class="foot">${target !== "hub" ? `<button data-act="wizard" style="margin-right:auto">☀ ${esc(wtxt(hass).title)}</button>` : ""}<button data-act="close">${esc(t.cancel)}</button><button class="primary" data-act="save" disabled>${esc(t.save)}</button></div>
      </div>`;
      this._body = this.shadowRoot.querySelector(".body");
      this._save = this.shadowRoot.querySelector('[data-act="save"]');
      this.shadowRoot.addEventListener("click", (e) => {
        if (e.target === this) return;
        const el = e.composedPath().find((n) => n.dataset?.act);
        if (!el) return;
        if (el.dataset.act === "close") this.close();
        else if (el.dataset.act === "save") this._submit();
        else if (el.dataset.act === "choice") this._submit(el.dataset.choice);
        else if (el.dataset.act === "wizard") { this.close(); openShadeWizard(this._hass, this._target, this._title); }
      });
      this.addEventListener("click", (e) => { if (e.composedPath()[0] === this) this.close(); });
      this._onKey = (e) => { if (e.key === "Escape") this.close(); };
      window.addEventListener("keydown", this._onKey);
      // Innerhalb von <home-assistant> einhängen: neuere Eingabefelder holen Übersetzungen und
      // Entitäten über den Kontext der App, den es außerhalb (document.body) nicht gibt.
      (document.querySelector("home-assistant")?.shadowRoot || document.body).appendChild(this);
      this._load();
    }

    close() {
      window.removeEventListener("keydown", this._onKey);
      this.remove();
    }

    _msg() { return { ...(this._target === "hub" ? { hub: true } : { entity_id: this._target }) }; }

    _l(key, vars) {
      const k = `component.${DOMAIN}.options.step.${this._step}.${key}`;
      const s = (this._loc && this._loc(k, vars)) || this._hass.localize?.(k, vars) || "";
      return s && s !== k ? s : "";
    }

    async _load() {
      const t = txt(this._hass);
      try {
        await ensureHaForm();
        let loc = null;
        try {
          loc = await this._hass.loadBackendTranslation?.("options", DOMAIN);
          loc = (await this._hass.loadBackendTranslation?.("selector", DOMAIN)) || loc;
        } catch (e) { /* ohne Übersetzung: Feldnamen */ }
        this._loc = loc;
        const res = await this._hass.callWS({ type: `${DOMAIN}/settings/get`, ...this._msg() });
        if (!res.allowed) { this._body.innerHTML = `<div class="msg err">${esc(t.settings_denied)}</div>`; return; }
        this._step = res.step_id;
        this._schema = res.data_schema || [];
        this._sectionOf = {};
        for (const f of this._schema) if (f.type === "expandable") for (const g of f.schema || []) this._sectionOf[g.name] = f.name;
        this._data = formData(this._schema);
        const desc = this._l("description");
        this._body.innerHTML = desc ? `<div class="desc"></div>` : "";
        if (desc) this._body.querySelector(".desc").textContent = desc;
        const form = document.createElement("ha-form");
        form.hass = this._hass;
        form.schema = this._schema;
        form.data = this._data;
        form.computeLabel = (s) => {
          if (s.type === "expandable") return this._l(`sections.${s.name}.name`) || s.name;
          const sec = this._sectionOf[s.name];
          return (sec ? this._l(`sections.${sec}.data.${s.name}`) : this._l(`data.${s.name}`)) || s.name;
        };
        form.computeHelper = (s) => {
          if (s.type === "expandable") return this._l(`sections.${s.name}.description`);
          const sec = this._sectionOf[s.name];
          return sec ? this._l(`sections.${sec}.data_description.${s.name}`) : this._l(`data_description.${s.name}`);
        };
        form.localizeValue = (key) => {
          const k = `component.${DOMAIN}.selector.${key}`;
          const s = (this._loc && this._loc(k)) || this._hass.localize?.(k) || "";
          return s && s !== k ? s : "";
        };
        form.addEventListener("value-changed", (e) => { this._data = e.detail.value; form.data = this._data; });
        this._form = form;
        this._body.appendChild(form);
        this._note = document.createElement("div");
        this._body.appendChild(this._note);
        this._save.disabled = false;
      } catch (e) {
        this._body.innerHTML = `<div class="msg err">${esc(t.settings_error)}: ${esc(e?.message || e)}</div>`;
      }
    }

    _show(cls, html) { this._note.className = cls ? `msg ${cls}` : ""; this._note.innerHTML = html; }

    async _submit(choice) {
      const t = txt(this._hass);
      this._save.disabled = true;
      try {
        const res = await this._hass.callWS({ type: `${DOMAIN}/settings/set`, ...this._msg(), data: this._data, ...(choice ? { choice } : {}) });
        if (res.result === "saved") {
          this._show("ok", esc(t.settings_saved));
          setTimeout(() => this.close(), 900);
          return;
        }
        if (res.result === "confirm") {
          // Rückfrage des Optionen-Dialogs (z. B. Kalender-Regeln weichen von der Zentrale ab)
          const step = this._step;
          this._step = res.step_id;
          const text = this._l("description", res.placeholders) || this._l("title") || t.settings_confirm;
          const buttons = (res.menu_options || []).map((o) => `<button data-act="choice" data-choice="${esc(o)}">${esc(this._l(`menu_options.${o}`) || o)}</button>`).join(" ");
          this._step = step;
          this._show("ask", `<div style="margin-bottom:10px">${esc(text)}</div><div style="display:flex;gap:8px;flex-wrap:wrap">${buttons}</div>`);
          return;
        }
        if (res.result === "errors") {
          const errs = Object.entries(res.errors || {}).map(([k, v]) => `${k}: ${v}`).join("\n");
          this._show("err", esc(errs || t.settings_error));
        }
      } catch (e) {
        this._show("err", `${esc(t.settings_error)}: ${esc(e?.message || e)}`);
      } finally {
        if (this.isConnected) this._save.disabled = false;
      }
    }
  }
  if (!customElements.get("ccs-settings-dialog")) customElements.define("ccs-settings-dialog", CcsSettingsDialog);
  const openSettings = (hass, target, title) => document.createElement("ccs-settings-dialog").open(hass, target, title);

  // ------------------------------------------------------------------ Beschattungs-Assistent
  // Zwei Wege, frei wählbar: „Sonne antippen“ (Messpunkte an ein paar Tagen) und „Foto mit Kompass“
  // (Sonnenbahnen im Kamerabild, Horizontlinie nachtippen). Der Assistent fährt nie eine Jalousie;
  // „Übernehmen“ schreibt nur die Beschattungs-Optionen.
  const WTEXTS = {
    de: {
      title: "Beschattungs-Assistent",
      intro: "Wie möchtest du die Beschattung einrichten? Der Assistent fährt keine Jalousie. Er schlägt Werte vor, die du prüfen, ändern und übernehmen kannst.",
      m_teach: "Sonne antippen",
      m_teach_d: "An ein paar Tagen antippen, wann die Sonne anfängt und aufhört, aufs Fenster zu scheinen. Daraus ergeben sich Sonnenbereich und größte Sonnenhöhe (z. B. Dachüberstand). Ohne Handy-Sensoren.",
      m_photo: "Foto mit Kompass",
      m_photo_d: "Handy aus dem Fenster halten: Das Bild zeigt die Sonnenbahnen, du tippst die Kante zum Himmel nach (Dächer, Bäume). Braucht eine HTTPS-Adresse und ein Handy mit Kompass.",
      current: "Aktuell", cur_line: "Fenster {az}° · Bereich {from}°–{to}° · Sonnenhöhe {emin}°–{emax}°",
      horizon_n: "Horizontlinie: {n} Punkte", horizon_none: "Keine Horizontlinie", horizon_del: "Horizontlinie entfernen",
      shade_on: "Beschattung ist eingeschaltet.", shade_off: "Beschattung ist ausgeschaltet.",
      back: "Zurück", close: "Schließen",
      sun_now: "Sonne jetzt: Richtung {az}°, Höhe {el}°", sun_down: "Die Sonne steht gerade unter dem Horizont.",
      t_in: "Sonne scheint jetzt herein", t_out: "Sonne ist jetzt weg", in_s: "herein", out_s: "weg",
      teach_hint: "Am genauesten wird es, wenn du tippst, sobald die Sonne anfängt oder aufhört, aufs Fenster zu scheinen – an verschiedenen Tagen und Tageszeiten. Gespeichert wird der Sonnenstand aus Home Assistant.",
      points: "Messungen", no_points: "Noch keine Messungen.", clear_all: "Alle löschen", clear_q: "Alle Messungen löschen?",
      suggestion: "Vorschlag", basis: "Aus {n} Messungen an {d} Tagen.", no_sugg: "Noch kein Vorschlag – erst Messungen sammeln.",
      sugg_note: "Ein Bereich ändert sich erst, wenn es dort Messungen gibt: links durch „herein“, rechts durch „weg“, die größte Höhe durch „weg“ und „herein“ am selben Tag (z. B. Dachüberstand mittags).",
      f_az: "Fensterrichtung (°)", f_left: "Bereich links (°)", f_right: "Bereich rechts (°)", f_emin: "Sonnenhöhe min. (°)", f_emax: "Sonnenhöhe max. (°)",
      f_shade: "Beschattung einschalten", f_horizon: "Horizontlinie mit {n} Punkten übernehmen",
      apply: "Übernehmen", applied: "Übernommen – die Jalousie lädt die Einstellungen neu.", error: "Fehler",
      no_https: "Kamera und Kompass gibt der Browser nur über eine HTTPS-Adresse frei. Öffne Home Assistant über deine HTTPS-Adresse und starte den Assistenten dort.",
      no_cam: "Der Browser stellt hier keine Kamera bereit.", cam_error: "Kamera nicht verfügbar",
      photo_steps: "1. Handy senkrecht halten, Kamera gerade aus dem Fenster.\n2. „Aufnehmen“.\n3. Ist die Sonne im Bild: „Sonne antippen“ und auf die Sonne tippen – das gleicht den Kompass ab.\n4. „Horizont tippen“: von links nach rechts auf die Kante zum Himmel tippen (Dächer, Bäume).\n5. Für mehr Blickwinkel ein weiteres Foto nach links oder rechts gedreht aufnehmen.",
      start_cam: "Kamera starten", capture: "Aufnehmen", more: "Weiteres Foto", mode_h: "Horizont tippen", mode_s: "Sonne antippen", undo: "Letzten Punkt entfernen",
      fov: "Bildwinkel", heading: "Blickrichtung {h}° · Neigung {p}°", no_compass: "Kein Kompass gefunden – bitte im Foto die Sonne antippen.",
      calibrated: "Abgeglichen: Richtung {dh}°, Neigung {dp}°", sun_hidden: "Die Sonne stand beim Foto unter dem Horizont.", tap_sun: "Jetzt auf die Sonne im Bild tippen.",
      legend: "Gelb: Sonnenbahn heute (mit Uhrzeit) · Orange: 21. Juni · Blau: 21. Dezember · Weiß gestrichelt: Horizontlinie · Kreis: Sonne",
      photo_sugg: "Die Fensterrichtung kommt aus dem ersten Foto, die Horizontlinie aus deinen Punkten. Sonnenbereich und -höhe bleiben, wie sie sind.",
    },
    en: {
      title: "Shading assistant",
      intro: "How do you want to set up shading? The assistant never moves a cover. It suggests values you can check, change and apply.",
      m_teach: "Tap the sun",
      m_teach_d: "On a few days, tap when the sun starts and stops shining on the window. This gives the sun range and the highest sun elevation (e.g. roof overhang). No phone sensors needed.",
      m_photo: "Photo with compass",
      m_photo_d: "Hold the phone out of the window: the picture shows the sun paths and you tap along the edge of the sky (roofs, trees). Needs an HTTPS address and a phone with a compass.",
      current: "Current", cur_line: "Window {az}° · range {from}°–{to}° · sun elevation {emin}°–{emax}°",
      horizon_n: "Horizon line: {n} points", horizon_none: "No horizon line", horizon_del: "Remove horizon line",
      shade_on: "Shading is on.", shade_off: "Shading is off.",
      back: "Back", close: "Close",
      sun_now: "Sun now: direction {az}°, elevation {el}°", sun_down: "The sun is below the horizon right now.",
      t_in: "Sun is shining in now", t_out: "Sun is gone now", in_s: "in", out_s: "gone",
      teach_hint: "Most accurate when you tap as soon as the sun starts or stops shining on the window – on different days and at different times. The sun position from Home Assistant is stored.",
      points: "Measurements", no_points: "No measurements yet.", clear_all: "Delete all", clear_q: "Delete all measurements?",
      suggestion: "Suggestion", basis: "From {n} measurements on {d} days.", no_sugg: "No suggestion yet – collect measurements first.",
      sugg_note: "A limit only changes once there are measurements for it: left via “in”, right via “gone”, the highest elevation via “gone” and “in” on the same day (e.g. roof overhang at noon).",
      f_az: "Window direction (°)", f_left: "Range left (°)", f_right: "Range right (°)", f_emin: "Sun elevation min. (°)", f_emax: "Sun elevation max. (°)",
      f_shade: "Turn shading on", f_horizon: "Apply horizon line with {n} points",
      apply: "Apply", applied: "Applied – the cover is reloading its settings.", error: "Error",
      no_https: "The browser only allows camera and compass on an HTTPS address. Open Home Assistant via your HTTPS address and start the assistant there.",
      no_cam: "The browser does not provide a camera here.", cam_error: "Camera not available",
      photo_steps: "1. Hold the phone upright, camera straight out of the window.\n2. “Capture”.\n3. If the sun is in the picture: “Tap the sun” and tap it – this corrects the compass.\n4. “Tap horizon”: tap from left to right along the edge of the sky (roofs, trees).\n5. For a wider view add another photo turned left or right.",
      start_cam: "Start camera", capture: "Capture", more: "Another photo", mode_h: "Tap horizon", mode_s: "Tap the sun", undo: "Remove last point",
      fov: "Field of view", heading: "Direction {h}° · tilt {p}°", no_compass: "No compass found – please tap the sun in the photo.",
      calibrated: "Corrected: direction {dh}°, tilt {dp}°", sun_hidden: "The sun was below the horizon when the photo was taken.", tap_sun: "Now tap the sun in the picture.",
      legend: "Yellow: sun path today (with time) · orange: 21 June · blue: 21 December · white dashed: horizon line · circle: sun",
      photo_sugg: "The window direction comes from the first photo, the horizon line from your points. Sun range and elevation stay as they are.",
    },
  };
  const wtxt = (hass) => WTEXTS[lang(hass)];
  const RAD = Math.PI / 180;
  const norm360 = (a) => ((a % 360) + 360) % 360;
  const adiff = (a, b) => ((a - b + 540) % 360) - 180;
  const clampI = (v, lo, hi) => Math.min(hi, Math.max(lo, Math.round(v)));

  /** Sonnenstand: Richtung ab Nord im Uhrzeigersinn und Höhe (mit Refraktion), auf etwa 0,3° genau. */
  function sunPos(date, lat, lon) {
    const n = date.getTime() / 86400000 + 2440587.5 - 2451545.0;
    const L = norm360(280.46 + 0.9856474 * n);
    const g = norm360(357.528 + 0.9856003 * n) * RAD;
    const lam = (L + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * RAD;
    const eps = (23.439 - 0.0000004 * n) * RAD;
    const ra = Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam));
    const dec = Math.asin(Math.sin(eps) * Math.sin(lam));
    const ha = norm360(280.46061837 + 360.98564736629 * n + lon) * RAD - ra;
    const la = lat * RAD;
    let el = Math.asin(Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos(ha)) / RAD;
    const az = Math.atan2(-Math.sin(ha), Math.tan(dec) * Math.cos(la) - Math.sin(la) * Math.cos(ha)) / RAD;
    if (el > -1) el += 1.02 / Math.tan((el + 10.3 / (el + 5.11)) * RAD) / 60;
    return { az: norm360(az), el };
  }

  /** Vorschlag aus den Messpunkten „herein“/„weg“. Zwischen „herein“ und „weg“ am selben Tag schien
   *  die Sonne aufs Fenster, zwischen „weg“ und „herein“ nicht. Grenzen ändern sich nur mit Belegen. */
  function teachSuggest(points, cur, lat, lon) {
    if (!points?.length) return null;
    const byDay = {};
    for (const p of points) (byDay[String(p.t).slice(0, 10)] ||= []).push(p);
    const hits = [], misses = [];
    for (const list of Object.values(byDay)) {
      list.sort((a, b) => Date.parse(a.t) - Date.parse(b.t));
      list.forEach((p, i) => {
        hits.push({ az: p.az, el: p.el });
        const q = list[i + 1];
        if (!q) return;
        const into = p.kind === "in" && q.kind === "out" ? hits : p.kind === "out" && q.kind === "in" ? misses : null;
        if (!into) return;
        for (let t = Date.parse(p.t) + 300000; t < Date.parse(q.t); t += 300000) into.push(sunPos(new Date(t), lat, lon));
      });
    }
    let center = cur.azimuth;
    let ds = hits.map((h) => adiff(h.az, center));
    if (Math.max(...ds.map(Math.abs)) > 90) {
      center = norm360(center + (Math.min(...ds) + Math.max(...ds)) / 2);
      ds = hits.map((h) => adiff(h.az, center));
    }
    const dMin = Math.min(...ds), dMax = Math.max(...ds);
    const evIn = points.filter((p) => p.kind === "in").map((p) => adiff(p.az, center));
    const evOut = points.filter((p) => p.kind === "out").map((p) => adiff(p.az, center));
    const left = evIn.some((d) => d <= dMin + 1) ? clampI(Math.ceil(-dMin) + 2, 0, 90) : cur.left;
    const right = evOut.some((d) => d >= dMax - 1) ? clampI(Math.ceil(dMax) + 2, 0, 90) : cur.right;
    const elMax = Math.max(...hits.map((h) => h.el));
    const blockedHigh = misses.some((m) => m.el > elMax + 1 && adiff(m.az, center) >= -left && adiff(m.az, center) <= right);
    const emax = blockedHigh ? clampI(Math.ceil(elMax) + 2, cur.elev_min, 90) : cur.elev_max;
    return {
      azimuth: Math.round(norm360(center)), left, right, elev_min: cur.elev_min, elev_max: emax,
      n: points.length, days: Object.keys(byDay).length,
    };
  }

  class CcsShadeWizard extends HTMLElement {
    open(hass, entity, title) {
      this._hass = hass;
      this._entity = entity;
      this._page = "start";
      this._cal = { dh: 0, dp: 0 };
      this._fov = 66;
      this._photos = [];
      this._photo = null;
      this._taps = [];
      this._tapMode = "horizon";
      const w = wtxt(hass);
      this.attachShadow({ mode: "open" });
      this.shadowRoot.innerHTML = `<style>
        :host { position: fixed; inset: 0; z-index: 10002; display: flex; align-items: center; justify-content: center;
          padding: 12px; box-sizing: border-box; background: rgba(0, 0, 0, 0.55); }
        .dlg { width: 100%; max-width: 760px; max-height: calc(100vh - 24px); display: flex; flex-direction: column; box-sizing: border-box;
          border-radius: 24px; overflow: hidden; color: var(--primary-text-color);
          background: var(--ha-card-background, var(--card-background-color, #1c1c1e)); border: 1px solid var(--divider-color);
          box-shadow: 0 24px 60px -12px rgba(0, 0, 0, 0.7); font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif); }
        .head { display: flex; align-items: center; gap: 12px; padding: 14px 18px; border-bottom: 1px solid var(--divider-color); }
        .head ha-icon { color: var(--primary-color); }
        .head .tt { flex: 1; min-width: 0; }
        .head .t1 { font-size: 1.15rem; font-weight: 600; }
        .head .t2 { font-size: 0.85rem; color: var(--secondary-text-color); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        .x { cursor: pointer; padding: 6px; border-radius: 50%; display: flex; }
        .body { padding: 8px 18px 16px; overflow-y: auto; flex: 1; }
        .desc { color: var(--secondary-text-color); font-size: 0.9rem; margin: 8px 0 12px; white-space: pre-line; }
        .box { border: 1px solid var(--divider-color); border-radius: 14px; padding: 10px 12px; margin: 10px 0; font-size: 0.92rem; }
        .choice { display: flex; gap: 12px; align-items: flex-start; cursor: pointer; }
        .choice:hover { background: color-mix(in srgb, var(--primary-color) 8%, transparent); }
        .choice ha-icon { color: var(--primary-color); margin-top: 2px; }
        .ct { font-weight: 600; margin-bottom: 2px; }
        .cd { color: var(--secondary-text-color); font-size: 0.88rem; }
        h4 { margin: 16px 0 6px; font-size: 0.95rem; }
        .row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; margin: 8px 0; }
        .pts { font-size: 0.88rem; }
        .pt { display: flex; gap: 8px; align-items: center; padding: 3px 0; border-bottom: 1px solid color-mix(in srgb, var(--divider-color) 60%, transparent); }
        .pt span:first-child { flex: 1; }
        .del { cursor: pointer; color: var(--secondary-text-color); padding: 0 6px; }
        .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; }
        label.f { display: flex; flex-direction: column; font-size: 0.82rem; color: var(--secondary-text-color); gap: 3px; }
        input[type=number] { font: inherit; padding: 7px 9px; border-radius: 10px; border: 1px solid var(--divider-color);
          background: var(--secondary-background-color, transparent); color: var(--primary-text-color); }
        label.c { display: flex; gap: 8px; align-items: center; margin: 6px 0; font-size: 0.92rem; }
        .cv { text-align: center; margin: 8px 0; }
        .cv canvas { max-width: 100%; max-height: 58vh; border-radius: 12px; background: #000; touch-action: manipulation; }
        .stat, .legend { font-size: 0.84rem; color: var(--secondary-text-color); }
        .msg { margin: 10px 0 0; padding: 10px 12px; border-radius: 12px; font-size: 0.92rem; white-space: pre-line; }
        .msg.err { color: var(--error-color, #db4437); background: color-mix(in srgb, var(--error-color, #db4437) 12%, transparent); }
        .msg.ok { color: var(--success-color, #43a047); background: color-mix(in srgb, var(--success-color, #43a047) 12%, transparent); }
        .msg.info { background: color-mix(in srgb, var(--primary-color) 10%, transparent); }
        .foot { display: flex; gap: 10px; justify-content: flex-end; padding: 12px 18px; border-top: 1px solid var(--divider-color); }
        button { font: inherit; font-weight: 500; cursor: pointer; border-radius: 12px; padding: 8px 14px; border: 1px solid var(--divider-color);
          background: none; color: var(--primary-text-color); }
        button.primary, button.on { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); }
        button:disabled { opacity: 0.5; cursor: default; }
      </style>
      <div class="dlg" role="dialog" aria-modal="true">
        <div class="head"><ha-icon icon="mdi:sun-angle-outline"></ha-icon>
          <div class="tt"><div class="t1">${esc(w.title)}</div><div class="t2">${esc(title || "")}</div></div>
          <div class="x" data-act="close" title="${esc(w.close)}"><ha-icon icon="mdi:close"></ha-icon></div></div>
        <div class="body"><div class="desc">…</div></div>
        <div class="foot"></div>
      </div>`;
      this._body = this.shadowRoot.querySelector(".body");
      this._foot = this.shadowRoot.querySelector(".foot");
      this.shadowRoot.addEventListener("click", (e) => this._onClick(e));
      this.shadowRoot.addEventListener("input", (e) => this._onInput(e));
      this.addEventListener("click", (e) => { if (e.composedPath()[0] === this) this.close(); });
      this._onKey = (e) => { if (e.key === "Escape") this.close(); };
      window.addEventListener("keydown", this._onKey);
      (document.querySelector("home-assistant")?.shadowRoot || document.body).appendChild(this);
      this._timer = setInterval(() => { if (this._page === "teach") this._sunLine(); }, 30000);
      this._load();
    }

    close() {
      this._stopStream();
      this._stopOri();
      clearInterval(this._timer);
      window.removeEventListener("keydown", this._onKey);
      this.remove();
    }

    get _lat() { return this._hass.config?.latitude ?? 0; }
    get _lon() { return this._hass.config?.longitude ?? 0; }
    _ws(type, extra) { return this._hass.callWS({ type: `${DOMAIN}/shade/${type}`, entity_id: this._entity, ...(extra || {}) }); }

    async _load() {
      try {
        this._state = await this._ws("get");
        this._render();
      } catch (e) {
        this._body.innerHTML = `<div class="msg err">${esc(wtxt(this._hass).error)}: ${esc(e?.message || e)}</div>`;
      }
    }

    _render() {
      const w = wtxt(this._hass);
      const s = this._state;
      this._foot.innerHTML = this._page === "start"
        ? `<button data-act="close">${esc(w.close)}</button>`
        : `<button data-act="back">${esc(w.back)}</button>`;
      if (this._page === "start") {
        const hz = s.horizon?.length || 0;
        this._body.innerHTML = `<div class="desc">${esc(w.intro)}</div>
          <div class="box"><b>${esc(w.current)}</b><br>${esc(fmt(w.cur_line, {
            az: s.azimuth, from: norm360(s.azimuth - s.left), to: norm360(s.azimuth + s.right), emin: s.elev_min, emax: s.elev_max }))}
            <br>${esc(s.shade ? w.shade_on : w.shade_off)}
            <div class="row">${esc(hz ? fmt(w.horizon_n, { n: hz }) : w.horizon_none)}
              ${hz ? `<button data-act="del-horizon">${esc(w.horizon_del)}</button>` : ""}</div>
            <div class="note"></div></div>
          <div class="box choice" data-act="p-teach"><ha-icon icon="mdi:gesture-tap"></ha-icon>
            <div><div class="ct">${esc(w.m_teach)}</div><div class="cd">${esc(w.m_teach_d)}</div></div></div>
          <div class="box choice" data-act="p-photo"><ha-icon icon="mdi:camera-outline"></ha-icon>
            <div><div class="ct">${esc(w.m_photo)}</div><div class="cd">${esc(w.m_photo_d)}</div></div></div>`;
      } else if (this._page === "teach") {
        this._renderTeach();
      } else {
        this._renderPhoto();
      }
    }

    // ---------------------------------------------------------------- Sonne antippen
    _sunLine() {
      const el = this._body.querySelector(".sunnow");
      if (!el) return;
      const w = wtxt(this._hass);
      const s = sunPos(new Date(), this._lat, this._lon);
      const up = s.el > 0;
      el.textContent = up ? fmt(w.sun_now, { az: Math.round(s.az), el: Math.round(s.el) }) : w.sun_down;
      this._body.querySelectorAll('[data-act="t-in"],[data-act="t-out"]').forEach((b) => { b.disabled = !up; });
    }

    _renderTeach() {
      const w = wtxt(this._hass);
      const s = this._state;
      const pts = (s.teach || []).map((p, i) => ({ ...p, i })).reverse();
      const sugg = teachSuggest(s.teach, s, this._lat, this._lon);
      const when = (iso) => { const d = new Date(iso); return isNaN(d) ? iso : d.toLocaleString(this._hass.locale?.language || undefined, { dateStyle: "short", timeStyle: "short" }); };
      this._body.innerHTML = `
        <div class="box"><div class="sunnow"></div>
          <div class="row"><button class="primary" data-act="t-in">☀ ${esc(w.t_in)}</button><button data-act="t-out">${esc(w.t_out)}</button></div>
          <div class="desc">${esc(w.teach_hint)}</div></div>
        <h4>${esc(w.points)}</h4>
        <div class="pts">${pts.length ? pts.map((p) => `<div class="pt"><span>${esc(when(p.t))} · ${esc(p.kind === "in" ? w.in_s : w.out_s)}</span>
          <span>${esc(Math.round(p.az))}° / ${esc(Math.round(p.el))}°</span><span class="del" data-act="t-del" data-i="${p.i}">✕</span></div>`).join("")
          : esc(w.no_points)}</div>
        ${pts.length ? `<div class="row"><button data-act="t-clear">${esc(w.clear_all)}</button></div>` : ""}
        <h4>${esc(w.suggestion)}</h4>
        ${sugg ? `<div class="desc">${esc(fmt(w.basis, { n: sugg.n, d: sugg.days }))}\n${esc(w.sugg_note)}</div>${this._formHtml(sugg, null)}`
          : `<div class="desc">${esc(w.no_sugg)}</div>`}
        <div class="note"></div>`;
      this._sunLine();
    }

    _formHtml(v, horizonN) {
      const w = wtxt(this._hass);
      const f = (k, label, max) => `<label class="f">${esc(label)}<input type="number" min="0" max="${max}" step="1" data-f="${k}" value="${esc(v[k])}"></label>`;
      return `<div class="grid">${f("azimuth", w.f_az, 359)}${f("left", w.f_left, 90)}${f("right", w.f_right, 90)}${f("elev_min", w.f_emin, 90)}${f("elev_max", w.f_emax, 90)}</div>
        ${horizonN ? `<label class="c"><input type="checkbox" data-f="horizon" checked>${esc(fmt(w.f_horizon, { n: horizonN }))}</label>` : ""}
        <label class="c"><input type="checkbox" data-f="shade" ${this._state.shade ? "checked" : ""}>${esc(w.f_shade)}</label>
        <div class="row"><button class="primary" data-act="apply">${esc(w.apply)}</button></div>`;
    }

    _note(cls, text) {
      const n = this._body.querySelector(".note");
      if (!n) return;
      n.className = `note${cls ? ` msg ${cls}` : ""}`;
      n.textContent = text || "";
    }

    async _teach(kind, index) {
      try {
        this._state = await this._ws("teach", { kind, ...(index !== undefined ? { index } : {}) });
        this._renderTeach();
      } catch (e) {
        this._note("err", `${wtxt(this._hass).error}: ${e?.message || e}`);
      }
    }

    async _apply() {
      const w = wtxt(this._hass);
      const val = (k) => this._body.querySelector(`[data-f="${k}"]`);
      const msg = {};
      for (const k of ["azimuth", "left", "right", "elev_min", "elev_max"]) {
        const n = Number(val(k)?.value);
        if (Number.isFinite(n)) msg[k] = k === "azimuth" ? Math.round(norm360(n)) : clampI(n, 0, 90);
      }
      msg.shade = !!val("shade")?.checked;
      if (val("horizon")?.checked) msg.horizon = this._horizon().map((p) => [Math.round(p.az * 10) / 10, Math.round(Math.max(0, p.el) * 10) / 10]);
      const btn = this._body.querySelector('[data-act="apply"]');
      if (btn) btn.disabled = true;
      try {
        await this._ws("apply", msg);
        this._note("ok", w.applied);
        setTimeout(() => this._reload(), 1500);
      } catch (e) {
        this._note("err", `${w.error}: ${e?.message || e}`);
        if (btn) btn.disabled = false;
      }
    }

    /** Nach dem Übernehmen lädt der Eintrag neu; danach den neuen Stand holen. */
    async _reload(tries = 5) {
      try {
        this._state = await this._ws("get");
        if (this._page !== "photo") this._render();
      } catch (e) {
        if (tries > 0 && this.isConnected) setTimeout(() => this._reload(tries - 1), 1500);
      }
    }

    // ---------------------------------------------------------------- Foto mit Kompass
    _renderPhoto() {
      const w = wtxt(this._hass);
      if (!window.isSecureContext) { this._body.innerHTML = `<div class="msg info">${esc(w.no_https)}</div>`; return; }
      if (!navigator.mediaDevices?.getUserMedia) { this._body.innerHTML = `<div class="msg info">${esc(w.no_cam)}</div>`; return; }
      this._body.innerHTML = `<div class="desc">${esc(w.photo_steps)}</div>
        <div class="stat"></div>
        <div class="cv"><canvas width="640" height="480"></canvas></div>
        <div class="row ctl"></div>
        <div class="row"><label class="c">${esc(w.fov)} <input type="range" min="40" max="90" step="1" value="${this._fov}" data-in="fov"></label><span class="fovv">${this._fov}°</span></div>
        <div class="legend">${esc(w.legend)}</div>
        <div class="sugg"></div>
        <div class="note"></div>`;
      this._cv = this._body.querySelector("canvas");
      this._cv.addEventListener("click", (e) => this._onCanvas(e));
      this._renderCtl();
      this._renderSugg();
      this._redraw();
    }

    _renderCtl() {
      const el = this._body.querySelector(".ctl");
      if (!el) return;
      const w = wtxt(this._hass);
      if (this._live) el.innerHTML = `<button class="primary" data-act="c-capture">${esc(w.capture)}</button>`;
      else if (!this._photo) el.innerHTML = `<button class="primary" data-act="c-start">${esc(w.start_cam)}</button>`;
      else el.innerHTML = `<button class="${this._tapMode === "horizon" ? "on" : ""}" data-act="c-mode-h">${esc(w.mode_h)}</button>
        <button class="${this._tapMode === "sun" ? "on" : ""}" data-act="c-mode-s">${esc(w.mode_s)}</button>
        <button data-act="c-undo" ${this._taps.length ? "" : "disabled"}>${esc(w.undo)}</button>
        <button data-act="c-start">${esc(w.more)}</button>`;
    }

    _renderSugg() {
      const el = this._body.querySelector(".sugg");
      if (!el) return;
      const w = wtxt(this._hass);
      if (!this._photos.length) { el.innerHTML = ""; return; }
      const s = this._state;
      const v = { azimuth: Math.round(this._winAz()), left: s.left, right: s.right, elev_min: s.elev_min, elev_max: s.elev_max };
      const n = this._taps.length;
      el.innerHTML = `<h4>${esc(w.suggestion)}</h4><div class="desc">${esc(w.photo_sugg)}</div>${this._formHtml(v, n >= 2 ? n : null)}`;
    }

    async _startCam() {
      const w = wtxt(this._hass);
      try {
        // iOS fragt die Lage-Sensoren nur nach einem Tippen ab
        if (typeof DeviceOrientationEvent !== "undefined" && typeof DeviceOrientationEvent.requestPermission === "function") {
          try { await DeviceOrientationEvent.requestPermission(); } catch (e) { /* ohne Kompass weiter */ }
        }
        this._listenOri();
        this._stream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1080 } }, audio: false,
        });
        if (!this._video) {
          this._video = document.createElement("video");
          this._video.muted = true;
          this._video.playsInline = true;
          this._video.setAttribute("playsinline", "");
        }
        this._video.srcObject = this._stream;
        await this._video.play();
        this._live = true;
        this._renderCtl();
        this._loop();
      } catch (e) {
        this._stopStream();
        this._note("err", `${w.cam_error}: ${e?.message || e}`);
      }
    }

    _stopStream() {
      cancelAnimationFrame(this._raf);
      this._live = false;
      this._stream?.getTracks().forEach((t) => t.stop());
      this._stream = null;
    }

    _listenOri() {
      if (this._onOri) return;
      this._oriType = "ondeviceorientationabsolute" in window ? "deviceorientationabsolute" : "deviceorientation";
      this._onOri = (e) => {
        if (e.alpha == null || e.beta == null) return;
        this._ori = {
          a: e.alpha, b: e.beta, g: e.gamma || 0,
          abs: e.type === "deviceorientationabsolute" || !!e.absolute,
          ios: typeof e.webkitCompassHeading === "number" ? e.webkitCompassHeading : null,
        };
      };
      window.addEventListener(this._oriType, this._onOri);
    }

    _stopOri() {
      if (this._onOri) window.removeEventListener(this._oriType, this._onOri);
      this._onOri = null;
    }

    /** Blickrichtung der Kamera aus den Lage-Sensoren: Achsen rechts/oben/vorn in Ost-Nord-Oben. */
    _view() {
      const o = this._ori;
      if (!o) return { r: [1, 0, 0], u: [0, 0, 1], f: [0, 1, 0], azShift: 0, compass: false };
      const A = o.a * RAD, B = o.b * RAD, G = o.g * RAD;
      const cA = Math.cos(A), sA = Math.sin(A), cB = Math.cos(B), sB = Math.sin(B), cG = Math.cos(G), sG = Math.sin(G);
      const R = [
        [cA * cG - sA * sB * sG, -sA * cB, cA * sG + sA * sB * cG],
        [sA * cG + cA * sB * sG, cA * cB, sA * sG - cA * sB * cG],
        [-cB * sG, sB, cB * cG],
      ];
      const mul = (v) => R.map((row) => row[0] * v[0] + row[1] * v[1] + row[2] * v[2]);
      const th = (screen.orientation?.angle ?? window.orientation ?? 0) * RAD;
      const r = mul([Math.cos(th), -Math.sin(th), 0]);
      const u = mul([Math.sin(th), Math.cos(th), 0]);
      const f = mul([0, 0, -1]);
      // iOS liefert alpha ohne Nordbezug, dafür die Kompassrichtung getrennt
      const azShift = o.ios != null ? adiff(o.ios, norm360(Math.atan2(f[0], f[1]) / RAD)) : 0;
      return { r, u, f, azShift, compass: o.abs || o.ios != null };
    }

    _tan(W, H) {
      const t = Math.tan((this._fov * RAD) / 2);
      return W >= H ? { tx: t, ty: (t * H) / W } : { ty: t, tx: (t * W) / H };
    }

    _proj(az, el, v, W, H) {
      const a = (az - v.azShift - this._cal.dh) * RAD, e = (el - this._cal.dp) * RAD;
      const d = [Math.sin(a) * Math.cos(e), Math.cos(a) * Math.cos(e), Math.sin(e)];
      const dot = (p) => p[0] * d[0] + p[1] * d[1] + p[2] * d[2];
      const cz = dot(v.f);
      if (cz < 0.05) return null;
      const { tx, ty } = this._tan(W, H);
      return { x: W / 2 + (dot(v.r) / cz / tx) * (W / 2), y: H / 2 - (dot(v.u) / cz / ty) * (H / 2) };
    }

    _unproj(x, y, v, W, H, cal = true) {
      const { tx, ty } = this._tan(W, H);
      const cx = ((x - W / 2) / (W / 2)) * tx, cy = (-(y - H / 2) / (H / 2)) * ty;
      const d = [0, 1, 2].map((i) => cx * v.r[i] + cy * v.u[i] + v.f[i]);
      const n = Math.hypot(...d);
      return {
        az: norm360(Math.atan2(d[0], d[1]) / RAD + v.azShift + (cal ? this._cal.dh : 0)),
        el: Math.asin(d[2] / n) / RAD + (cal ? this._cal.dp : 0),
      };
    }

    /** Fensterrichtung = Blickrichtung des ersten Fotos (mit Abgleich). */
    _winAz() {
      const p = this._photos[0];
      if (!p) return this._state.azimuth;
      return norm360(Math.atan2(p.v.f[0], p.v.f[1]) / RAD + p.v.azShift + this._cal.dh);
    }

    /** Horizontpunkte, aus den Tipp-Stellen neu berechnet (Abgleich und Bildwinkel wirken sofort). */
    _horizon() {
      const win = this._winAz();
      return this._taps
        .map((t) => this._unproj(t.x, t.y, t.p.v, t.p.W, t.p.H))
        .sort((a, b) => adiff(a.az, win) - adiff(b.az, win));
    }

    _loop() {
      if (!this._live) return;
      const vid = this._video;
      if (vid?.videoWidth) {
        const v = this._view();
        this._draw(vid, v, vid.videoWidth, vid.videoHeight, new Date());
        this._status(v);
      }
      this._raf = requestAnimationFrame(() => this._loop());
    }

    _status(v) {
      const el = this._body.querySelector(".stat");
      if (!el) return;
      const w = wtxt(this._hass);
      if (!v.compass && !this._cal.dh) { el.textContent = w.no_compass; return; }
      el.textContent = fmt(w.heading, {
        h: Math.round(norm360(Math.atan2(v.f[0], v.f[1]) / RAD + v.azShift + this._cal.dh)),
        p: Math.round(Math.asin(Math.max(-1, Math.min(1, v.f[2]))) / RAD + this._cal.dp),
      });
    }

    _capture() {
      const vid = this._video;
      if (!vid?.videoWidth) return;
      const W = vid.videoWidth, H = vid.videoHeight;
      const fr = document.createElement("canvas");
      fr.width = W;
      fr.height = H;
      fr.getContext("2d").drawImage(vid, 0, 0, W, H);
      this._photo = { fr, W, H, v: this._view(), t: new Date() };
      this._photos.push(this._photo);
      this._stopStream();
      this._tapMode = this._photos.length === 1 && !this._photo.v.compass ? "sun" : "horizon";
      if (this._tapMode === "sun") this._note("info", wtxt(this._hass).tap_sun);
      this._redraw();
      this._status(this._photo.v);
      this._renderCtl();
      this._renderSugg();
    }

    _redraw() {
      const p = this._photo;
      if (p && this._cv) this._draw(p.fr, p.v, p.W, p.H, p.t);
    }

    _draw(src, v, W, H, when) {
      const c = this._cv;
      if (!c) return;
      if (c.width !== W) c.width = W;
      if (c.height !== H) c.height = H;
      const x = c.getContext("2d");
      x.drawImage(src, 0, 0, W, H);
      const lw = Math.max(2, W / 320);
      x.lineWidth = lw;
      x.font = `${Math.round(lw * 7)}px sans-serif`;
      const inFrame = (p) => p && p.x > -W && p.x < 2 * W && p.y > -H && p.y < 2 * H;
      const y = when.getFullYear();
      const today = new Date(y, when.getMonth(), when.getDate());
      for (const [day, col, hours] of [[new Date(y, 5, 21), "#ff9800", false], [new Date(y, 11, 21), "#64b5f6", false], [today, "#ffeb3b", true]]) {
        x.strokeStyle = col;
        x.fillStyle = col;
        x.beginPath();
        let pen = false;
        for (let m = 0; m <= 1440; m += 5) {
          const s = sunPos(new Date(day.getTime() + m * 60000), this._lat, this._lon);
          const p = s.el > -1 ? this._proj(s.az, s.el, v, W, H) : null;
          if (inFrame(p)) { if (pen) x.lineTo(p.x, p.y); else x.moveTo(p.x, p.y); pen = true; } else pen = false;
        }
        x.stroke();
        if (hours) {
          for (let h = 0; h < 24; h++) {
            const s = sunPos(new Date(day.getTime() + h * 3600000), this._lat, this._lon);
            const p = s.el > 0 ? this._proj(s.az, s.el, v, W, H) : null;
            if (!p || p.x < 0 || p.x > W || p.y < 0 || p.y > H) continue;
            x.beginPath(); x.arc(p.x, p.y, lw * 1.8, 0, 2 * Math.PI); x.fill();
            x.fillText(`${h}`, p.x + lw * 3, p.y - lw * 3);
          }
        }
      }
      const sun = sunPos(when, this._lat, this._lon);
      const sp = sun.el > -1 ? this._proj(sun.az, sun.el, v, W, H) : null;
      if (sp) { x.strokeStyle = "#ffffff"; x.beginPath(); x.arc(sp.x, sp.y, lw * 7, 0, 2 * Math.PI); x.stroke(); }
      const hz = this._horizon();
      x.strokeStyle = "#ffffff";
      x.fillStyle = "#ffffff";
      x.setLineDash([lw * 4, lw * 3]);
      x.beginPath();
      let pen = false;
      for (const q of hz) {
        const p = this._proj(q.az, q.el, v, W, H);
        if (!inFrame(p)) { pen = false; continue; }
        if (pen) x.lineTo(p.x, p.y); else x.moveTo(p.x, p.y);
        pen = true;
      }
      x.stroke();
      x.setLineDash([]);
      for (const q of hz) {
        const p = this._proj(q.az, q.el, v, W, H);
        if (inFrame(p)) { x.beginPath(); x.arc(p.x, p.y, lw * 2.2, 0, 2 * Math.PI); x.fill(); }
      }
    }

    _onCanvas(e) {
      const p = this._photo;
      if (!p || this._live) return;
      const w = wtxt(this._hass);
      const rect = this._cv.getBoundingClientRect();
      const x = ((e.clientX - rect.left) / rect.width) * p.W;
      const y = ((e.clientY - rect.top) / rect.height) * p.H;
      if (this._tapMode === "sun") {
        const s = sunPos(p.t, this._lat, this._lon);
        if (s.el < 0) { this._note("err", w.sun_hidden); return; }
        const raw = this._unproj(x, y, p.v, p.W, p.H, false);
        this._cal = { dh: adiff(s.az, raw.az), dp: s.el - raw.el };
        this._tapMode = "horizon";
        this._note("ok", fmt(w.calibrated, { dh: (this._cal.dh >= 0 ? "+" : "") + Math.round(this._cal.dh), dp: (this._cal.dp >= 0 ? "+" : "") + Math.round(this._cal.dp) }));
        this._status(p.v);
      } else {
        this._taps.push({ p, x, y });
      }
      this._redraw();
      this._renderCtl();
      this._renderSugg();
    }

    async _onClick(e) {
      const el = e.composedPath().find((n) => n.dataset?.act);
      if (!el) return;
      const act = el.dataset.act;
      const w = wtxt(this._hass);
      switch (act) {
        case "close": this.close(); break;
        case "back": this._stopStream(); this._page = "start"; this._render(); break;
        case "p-teach": this._page = "teach"; this._render(); break;
        case "p-photo": this._page = "photo"; this._render(); break;
        case "t-in": this._teach("in"); break;
        case "t-out": this._teach("out"); break;
        case "t-del": this._teach("remove", Number(el.dataset.i)); break;
        case "t-clear": if (window.confirm(w.clear_q)) this._teach("clear"); break;
        case "apply": this._apply(); break;
        case "del-horizon":
          try { await this._ws("apply", { horizon: null }); this._note("ok", w.applied); setTimeout(() => this._reload(), 1500); }
          catch (err) { this._note("err", `${w.error}: ${err?.message || err}`); }
          break;
        case "c-start": this._note("", ""); this._startCam(); break;
        case "c-capture": this._capture(); break;
        case "c-mode-h": this._tapMode = "horizon"; this._note("", ""); this._renderCtl(); break;
        case "c-mode-s": this._tapMode = "sun"; this._note("info", w.tap_sun); this._renderCtl(); break;
        case "c-undo": this._taps.pop(); this._redraw(); this._renderCtl(); this._renderSugg(); break;
      }
    }

    _onInput(e) {
      const el = e.composedPath()[0];
      if (el?.dataset?.in === "fov") {
        this._fov = Number(el.value) || 66;
        const lbl = this._body.querySelector(".fovv");
        if (lbl) lbl.textContent = `${this._fov}°`;
        this._redraw();
        this._renderSugg();
      }
    }
  }
  if (!customElements.get("ccs-shade-wizard")) customElements.define("ccs-shade-wizard", CcsShadeWizard);
  const openShadeWizard = (hass, entity, title) => document.createElement("ccs-shade-wizard").open(hass, entity, title);

  // Grundlook wie die ezaiot-Karte (Glas-Look mit Neumorphismus):
  // erhabene Flächen (--pz-surface/--pz-raised), eingelassene Bereiche (--pz-inset),
  // aktive Taster eingedrückt mit leuchtendem Symbol und farbigem Ring. Hell/dunkel über .light.
  const PRISM_CSS = `
    :host { display: block; }
    .card {
      --pz-accent: #fb923c;
      --pz-blue: #38bdf8;
      --pz-blue-2: #0ea5e9;
      --pz-blue-ink: var(--pz-blue);
      --pz-icon: var(--pz-blue-ink);
      --pz-green: #4ade80;
      --pz-red: #f87171;
      --pz-amber: #fbbf24;
      --pz-text: #f4f4f5;
      --pz-muted: #a1a1aa;
      --pz-surface: linear-gradient(145deg, rgba(255, 255, 255, 0.07), rgba(255, 255, 255, 0.015));
      --pz-raised: 5px 5px 12px rgba(0, 0, 0, 0.45), -3px -3px 9px rgba(255, 255, 255, 0.045);
      --pz-inset-bg: rgba(0, 0, 0, 0.22);
      --pz-inset: inset 3px 3px 8px rgba(0, 0, 0, 0.5), inset -2px -2px 6px rgba(255, 255, 255, 0.045);
      --pz-ring: rgba(255, 255, 255, 0.09);
      --pz-past: rgba(0, 0, 0, 0.32);
      --pz-base: var(--ha-card-background, var(--card-background-color, #1c1c1e));
      position: relative; box-sizing: border-box; padding: 18px; border-radius: 28px;
      color: var(--pz-text); font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif);
      background: linear-gradient(180deg, rgba(255, 255, 255, 0.055), rgba(255, 255, 255, 0.015) 45%, rgba(0, 0, 0, 0.12)), var(--pz-base);
      border: 1px solid var(--pz-ring);
      box-shadow: 0 24px 50px -22px rgba(0, 0, 0, 0.7), inset 0 1px 0 rgba(255, 255, 255, 0.07);
      backdrop-filter: blur(22px) saturate(140%); -webkit-backdrop-filter: blur(22px) saturate(140%);
      user-select: none; -webkit-user-select: none;
    }
    .card.light {
      --pz-text: #1e293b;
      --pz-muted: #64748b;
      --pz-surface: linear-gradient(145deg, #f6f8fb, #e9eef5);
      --pz-raised: 5px 5px 11px #c3ccd9, -5px -5px 11px #ffffff;
      --pz-inset-bg: #e6ebf2;
      --pz-inset: inset 3px 3px 7px #c8d0dc, inset -3px -3px 7px #ffffff;
      --pz-ring: rgba(255, 255, 255, 0.9);
      --pz-blue-ink: #0284c7;
      --pz-past: rgba(255, 255, 255, 0.45);
      background:
        radial-gradient(120% 60% at 15% 0%, rgba(56, 189, 248, 0.12), transparent 60%),
        radial-gradient(120% 70% at 100% 100%, rgba(251, 146, 60, 0.08), transparent 60%),
        linear-gradient(160deg, rgba(248, 250, 252, 0.94), rgba(226, 232, 240, 0.94));
      box-shadow: 0 24px 50px -26px rgba(15, 23, 42, 0.35), inset 0 1px 0 #fff;
    }
    .hidden { display: none !important; }

    /* Kopf: Symbol, Name, Status; rechts Automatik-Symbol und Pfeil */
    .header { display: flex; gap: 14px; align-items: center; margin-bottom: 16px; }
    .icon-box {
      width: 44px; height: 44px; min-width: 44px; border-radius: 50%; cursor: pointer; box-sizing: border-box;
      display: flex; align-items: center; justify-content: center; color: var(--pz-muted);
      background: var(--pz-surface); box-shadow: var(--pz-raised); border: 1.5px solid transparent;
      transition: color .25s, box-shadow .25s, border-color .25s, background .25s;
    }
    .icon-box ha-icon { --mdc-icon-size: 22px; }
    .card.is-open .icon-box {
      color: var(--pz-blue-ink); background: var(--pz-inset-bg); box-shadow: var(--pz-inset);
      border-color: color-mix(in srgb, var(--pz-blue) 60%, transparent);
    }
    .card.is-open .icon-box ha-icon { filter: drop-shadow(0 0 6px color-mix(in srgb, var(--pz-blue) 80%, transparent)); }
    .info { display: flex; flex-direction: column; justify-content: center; min-height: 44px; flex: 1; min-width: 0; cursor: pointer; }
    .title { font-size: 1.2rem; font-weight: 600; color: var(--pz-text); line-height: 1.15; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .subtitle { font-size: 0.9rem; color: var(--pz-muted); margin-top: 3px; line-height: 1.2; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .hdr-right { display: flex; gap: 8px; align-items: center; }
    .mini-btn {
      width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; cursor: pointer;
      color: var(--pz-muted); background: var(--pz-surface); box-shadow: var(--pz-raised); box-sizing: border-box;
      border: 1.5px solid transparent; transition: color .2s, box-shadow .2s, border-color .2s; -webkit-tap-highlight-color: transparent;
    }
    .mini-btn ha-icon { --mdc-icon-size: 18px; transition: transform .25s; }
    .mini-btn:active { box-shadow: var(--pz-inset); }
    .mini-btn.on {
      color: var(--pz-blue-ink); background: var(--pz-inset-bg); box-shadow: var(--pz-inset);
      border-color: color-mix(in srgb, var(--pz-blue) 60%, transparent);
    }
    .mini-btn.on ha-icon { filter: drop-shadow(0 0 6px color-mix(in srgb, var(--pz-blue) 80%, transparent)); }
    .mini-btn.rot ha-icon { transform: rotate(180deg); }
    /* Kontakte neben der Automatik: grau = zu, orange leuchtend = offen */
    .hub-row { margin-top: 12px; }
    .hub-row .btn { width: 100%; height: 40px; border-radius: 14px; }
    .contact-ind { display: flex; gap: 6px; }
    .contact-ind:empty { display: none; }
    .mini-btn.contact.open { color: var(--pz-accent); background: var(--pz-inset-bg); box-shadow: var(--pz-inset); border-color: color-mix(in srgb, var(--pz-accent) 60%, transparent); }
    .mini-btn.contact svg { width: 19px; height: 19px; }
    .mini-btn.contact.open svg { filter: drop-shadow(0 0 6px color-mix(in srgb, var(--pz-accent) 80%, transparent)); }

    /* Positionslinie: eingelassen, Füllung leuchtend blau */
    .slider-track {
      height: 12px; border-radius: 12px; margin-bottom: 16px; position: relative; overflow: hidden; cursor: pointer; touch-action: none;
      background: var(--pz-inset-bg); box-shadow: var(--pz-inset);
    }
    .slider-fill {
      position: absolute; top: 0; left: 0; bottom: 0; border-radius: 12px; transition: width .5s ease-out;
      background: linear-gradient(90deg, var(--pz-blue-2), var(--pz-blue));
      box-shadow: 0 0 10px color-mix(in srgb, var(--pz-blue) 55%, transparent);
    }

    /* Taster: erhaben, aktiv eingedrückt mit Ring und leuchtendem Symbol */
    .controls { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 9px; }
    .btn {
      height: 46px; border-radius: 16px; display: flex; align-items: center; justify-content: center; gap: 6px; box-sizing: border-box;
      color: var(--pz-muted); background: var(--pz-surface); box-shadow: var(--pz-raised); cursor: pointer;
      font-size: 0.95rem; font-weight: 500; border: none;
      transition: color .2s, box-shadow .2s, background .2s; -webkit-tap-highlight-color: transparent; touch-action: manipulation;
    }
    @media (hover: hover) { .btn:hover:not(.active):not([disabled]) { color: var(--pz-text); } }
    .btn:active { box-shadow: var(--pz-inset); }
    .btn.active {
      --pz-c: var(--pz-blue);
      color: var(--pz-c); background: var(--pz-inset-bg);
      box-shadow: var(--pz-inset), 0 0 0 1.5px color-mix(in srgb, var(--pz-c) 60%, transparent);
    }
    .btn.active ha-icon { filter: drop-shadow(0 0 6px color-mix(in srgb, var(--pz-c) 80%, transparent)); }
    /* Symbole der Taster in der Symbolfarbe (Standard blau) */
    .btn:not(.primary) ha-icon, .chip ha-icon, .mini-btn ha-icon { color: var(--pz-icon); }
    .btn.active ha-icon { color: var(--pz-c); }
    .auto-badge:not(.on) ha-icon { color: var(--pz-muted); }
    .auto-badge.locked { cursor: default; pointer-events: none; }
    .btn.primary {
      color: #fff; background: linear-gradient(135deg, #38bdf8, #0ea5e9);
      box-shadow: 0 6px 16px -4px rgba(14, 165, 233, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.25);
    }
    .btn.primary:hover { filter: brightness(1.06); }
    .btn[disabled] { opacity: .4; pointer-events: none; }

    /* Positions-Taster: eingelassener Rahmen mit erhabenen Tastern */
    .bar { display: none; }
    .bar.show { display: block; margin-top: 12px; }
    .chip-row {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(60px, 1fr)); gap: 8px;
      padding: 10px; border-radius: 18px; background: var(--pz-inset-bg); box-shadow: var(--pz-inset);
    }
    .chip {
      min-height: 38px; padding: 6px 4px; border-radius: 12px; box-sizing: border-box; cursor: pointer;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px;
      color: var(--pz-text); background: var(--pz-surface); box-shadow: var(--pz-raised);
      font-size: 0.88rem; font-weight: 500; border: 1.5px solid transparent;
      transition: color .2s, box-shadow .2s, border-color .2s; -webkit-tap-highlight-color: transparent; touch-action: manipulation;
    }
    .chip ha-icon { --mdc-icon-size: 16px; }
    .chip span { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%; }
    .chip:active { box-shadow: var(--pz-inset); }
    .chip.active {
      color: var(--pz-blue-ink); background: var(--pz-inset-bg); box-shadow: var(--pz-inset);
      border-color: color-mix(in srgb, var(--pz-blue) 60%, transparent);
    }
    .chip.active ha-icon { filter: drop-shadow(0 0 6px color-mix(in srgb, var(--pz-blue) 80%, transparent)); }

    /* Schalter wie bei der ezaiot-Karte */
    .toggle { width: 44px; min-width: 44px; height: 24px; border-radius: 14px; position: relative; cursor: pointer;
      background: var(--pz-inset-bg); box-shadow: var(--pz-inset); transition: background .2s, box-shadow .2s; }
    .toggle::after { content: ""; position: absolute; top: 3px; left: 3px; width: 18px; height: 18px; border-radius: 50%;
      background: #d4d4d8; box-shadow: 1px 1px 4px rgba(0, 0, 0, 0.45); transition: transform .2s; }
    .card.light .toggle::after { background: #fff; }
    .toggle.on { background: rgba(56, 189, 248, 0.4); box-shadow: inset 0 0 6px rgba(0, 0, 0, 0.35), 0 0 10px rgba(56, 189, 248, 0.35); }
    .toggle.on::after { transform: translateX(20px); background: #fff; }

    /* Zeitplan-Bereich */
    .panel { overflow: hidden; max-height: 0; opacity: 0; transition: max-height .3s ease, opacity .3s ease, margin .3s ease; }
    .panel.show { max-height: 5000px; opacity: 1; margin-top: 16px; }
    .sect { padding-top: 14px; margin-top: 14px; position: relative; }
    .sect::before { content: ""; position: absolute; top: 0; left: 0; right: 0; height: 1px;
      background: linear-gradient(90deg, transparent, rgba(56, 189, 248, 0.55), transparent); }
    .sect:first-child { margin-top: 0; }
    .sect-title { display: flex; align-items: center; gap: 8px; color: var(--pz-text); font-weight: 600; font-size: 1.12rem; margin-bottom: 10px; }
    .sect-title ha-icon { color: var(--pz-blue-ink); filter: drop-shadow(0 0 6px rgba(56, 189, 248, 0.6)); }
    .sect-title .sub { margin-left: auto; color: var(--pz-muted); font-weight: 400; font-size: 0.9rem; }
    .row { display: flex; align-items: center; gap: 8px; margin: 8px 0; flex-wrap: wrap; }
    .row .lab { color: var(--pz-muted); font-size: 0.95rem; min-width: 96px; }
    .grow { flex: 1; min-width: 0; }
    .muted { color: var(--pz-muted); font-size: 0.86rem; line-height: 1.4; }
    .warn { color: var(--pz-amber); }
    .lab-line { color: var(--pz-muted); font-size: 0.86rem; margin: 6px 0 -2px; }
    select, input[type=time], input[type=text], input[type=date] {
      border: none; border-radius: 12px; padding: 8px 10px; min-height: 38px; box-sizing: border-box; max-width: 100%;
      background: var(--pz-inset-bg); box-shadow: var(--pz-inset); color: var(--pz-text);
      font-size: 0.98rem; font-family: inherit; color-scheme: dark;
    }
    .card.light select, .card.light input { color-scheme: light; }
    select { flex: 1; min-width: 0; }
    select option { background: var(--pz-base); color: var(--pz-text); }

    .auto-box {
      display: flex; align-items: center; gap: 12px; padding: 10px 12px; margin: 4px 0 12px; border-radius: 16px; cursor: pointer;
      background: var(--pz-surface); box-shadow: var(--pz-raised); border: 1.5px solid transparent; -webkit-tap-highlight-color: transparent;
    }
    .auto-box.on { border-color: color-mix(in srgb, var(--pz-blue) 45%, transparent); }
    .auto-box .ab-icon { width: 38px; height: 38px; min-width: 38px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
      color: var(--pz-muted); background: var(--pz-inset-bg); box-shadow: var(--pz-inset); }
    .auto-box.on .ab-icon { color: var(--pz-blue-ink); }
    .auto-box.on .ab-icon ha-icon { filter: drop-shadow(0 0 6px rgba(56, 189, 248, 0.7)); }
    .auto-box .ab-text { flex: 1; min-width: 0; }
    .auto-box .ab-title { font-weight: 600; font-size: 1.02rem; color: var(--pz-text); }

    .stepper { display: flex; align-items: center; gap: 6px; }
    .stepper .v { min-width: 72px; text-align: center; font-size: 0.98rem; color: var(--pz-blue-ink); font-weight: 500; }
    .stepper .s { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; cursor: pointer;
      color: var(--pz-text); background: var(--pz-surface); box-shadow: var(--pz-raised); }
    .stepper .s:active { box-shadow: var(--pz-inset); }
    .stepper .s ha-icon { --mdc-icon-size: 16px; }

    .times { display: grid; grid-template-columns: minmax(56px, auto) 1fr 1fr; gap: 8px 6px; align-items: center;
      padding: 10px 8px; border-radius: 18px; background: var(--pz-inset-bg); box-shadow: var(--pz-inset); container-type: inline-size; }
    .times .h { color: var(--pz-muted); font-size: 0.85rem; text-align: center; }
    .times .g { display: flex; flex-direction: column; align-items: center; gap: 2px; color: var(--pz-text); font-size: 0.88rem; text-align: center; }
    .times .g ha-icon { --mdc-icon-size: 20px; color: var(--pz-blue-ink); }
    .times input, .times .est { background: var(--pz-surface); box-shadow: var(--pz-raised); }
    /* schmale Karten (Handy): Zeiten nicht abschneiden */
    .times input { padding: 8px 4px 8px 7px; }
    .times input::-webkit-calendar-picker-indicator { margin: 0; padding: 0; }
    @container (max-width: 330px) { .times input::-webkit-calendar-picker-indicator { display: none; } .times .cell .trig { width: 30px; min-width: 30px; } .times .cell { gap: 4px; } }
    .cell { display: flex; align-items: center; gap: 6px; min-width: 0; }
    .cell input { flex: 1; min-width: 0; }
    .cell .trig { width: 34px; min-width: 34px; height: 34px; border-radius: 10px; display: flex; align-items: center; justify-content: center; cursor: pointer;
      color: var(--pz-muted); background: var(--pz-surface); box-shadow: var(--pz-raised); }
    .cell .trig:active { box-shadow: var(--pz-inset); }
    .cell .trig ha-icon { --mdc-icon-size: 17px; }
    .cell .trig.sun { color: var(--pz-amber); } .cell .trig.lux { color: var(--pz-green); }
    .cell .est { flex: 1; min-height: 38px; display: flex; align-items: center; padding: 0 10px; border-radius: 12px; box-sizing: border-box;
      font-size: 0.95rem; color: var(--pz-text); white-space: nowrap; overflow: hidden; }

    .actions { display: flex; gap: 8px; justify-content: flex-end; margin-top: 14px; flex-wrap: wrap; }
    .actions .btn { padding: 0 16px; height: 42px; border-radius: 14px; }
    .icon-row { display: flex; gap: 8px; }
    .inline-form { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; margin: 8px 0; }
    .inline-form input { flex: 1; min-width: 120px; }
    .inline-form .btn { height: 38px; border-radius: 12px; }
    .pill { font-size: 0.82rem; color: var(--pz-muted); white-space: nowrap; }

    /* Wochenübersicht: eingelassener Rahmen, Vergangenes dezent abgedunkelt, Uhrzeit-Schildchen */
    .week { display: grid; grid-template-columns: 38px 1fr; gap: 4px 6px; align-items: center; font-size: 0.8rem;
      padding: 10px 8px; border-radius: 18px; background: var(--pz-inset-bg); box-shadow: var(--pz-inset); container-type: inline-size; }
    .week .d { color: var(--pz-text); font-weight: 600; }
    .week .d.today { color: var(--pz-blue-ink); font-weight: 700; }
    .week .d.free { color: var(--pz-amber); display: flex; align-items: center; gap: 2px; }
    .week .d.free ha-icon { --mdc-icon-size: 15px; filter: drop-shadow(0 0 4px color-mix(in srgb, var(--pz-amber) 70%, transparent)); }
    .special { display: grid; gap: 6px; margin-top: 8px; }
    .special .it { display: flex; align-items: center; gap: 8px; padding: 6px 10px; border-radius: 12px; background: var(--pz-inset-bg); box-shadow: var(--pz-inset); font-size: 0.78rem; }
    .special .it ha-icon { --mdc-icon-size: 17px; color: var(--pz-amber); }
    .special .it .dt { color: var(--pz-muted); min-width: 86px; }
    .special .it .pf { margin-left: auto; color: var(--pz-blue-ink); white-space: nowrap; }
    /* wie die ezaiot-Wochenübersicht: zu = schiefergrau, offen = hellgelb mit dunkler Schrift, heute umrandet */
    .week .track { position: relative; height: 22px; border-radius: 4px; overflow: hidden; background: #64748b; }
    .week .track.today { outline: 1.5px solid var(--pz-blue-2); outline-offset: 1px; }
    .week .o { position: absolute; top: 0; bottom: 0; background: linear-gradient(180deg, #fef08a, #fde047); border-left: 1px solid rgba(0,0,0,.25); border-right: 1px solid rgba(0,0,0,.25);
      display: flex; align-items: center; justify-content: center; color: #111; white-space: nowrap; overflow: hidden; font-weight: 700; }
    .week .w { position: absolute; top: 0; bottom: 0; background: repeating-linear-gradient(45deg, rgba(251, 191, 36, 0.4) 0 3px, transparent 3px 6px); }
    .week .now { position: absolute; top: 0; bottom: 0; width: 2px; margin-left: -1px; background: var(--pz-amber); z-index: 2; }
    .week .past { position: absolute; top: 0; bottom: 0; left: 0; z-index: 1;
      background: repeating-linear-gradient(135deg, rgba(15, 23, 42, 0.55) 0 3px, rgba(15, 23, 42, 0.25) 3px 6px); }
    .week .scale { position: relative; height: 20px; color: var(--pz-muted); font-size: 0.75rem; }
    .week .scale span { position: absolute; top: 3px; transform: translateX(-50%); }
    .week .scale span:first-child { transform: none; }
    .week .scale span:nth-child(5) { transform: translateX(-100%); }
    .week .scale .nowtag { top: 0; background: var(--pz-blue-2); color: #fff; font-weight: 700; padding: 1px 5px; border-radius: 6px; z-index: 3; transform: translateX(-50%) !important; }

    @media (max-width: 768px) {
      .card { padding: 14px; border-radius: 24px; }
      .header { margin-bottom: 12px; }
      .slider-track { height: 10px; margin-bottom: 12px; }
      .controls .btn { height: 42px; border-radius: 14px; }
    }
  `;

  // ------------------------------------------------------------------ Wochenübersicht
  /** Wochenbalken wie bei der ezaiot-Karte: Vergangenes ausgegraut, Schildchen mit der Uhrzeit über dem Jetzt-Strich. */
  function weekHtml(days, t) {
    if (!days || !days.length) return "";
    const now = new Date();
    const todayIdx = (now.getDay() + 6) % 7;
    const nowPct = ((now.getHours() * 60 + now.getMinutes()) / 1440) * 100;
    const nowTxt = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    const pct = (m) => (m / 1440) * 100;
    let html = `<div class="week"><div></div><div class="scale top">
      <span style="left:0">0</span><span style="left:25%">6</span><span style="left:50%">12</span><span style="left:75%">18</span><span style="left:100%">24</span>
      <span class="nowtag" style="left:${nowPct}%">${nowTxt}</span></div>`;
    days.forEach((d, i) => {
      const o = toMin(d.open), c = toMin(d.close);
      const width = Math.max(0, pct(c - o));
      let inner = "";
      const label = width > 30 ? `${d.open_sun ? "☀" : ""}${d.open}–${d.close_sun ? "☀" : ""}${d.close}` : width > 14 ? d.open : "";
      inner += `<div class="o" style="left:${pct(o)}%;width:${width}%">${label}</div>`;
      for (const k of ["open_window", "close_window"]) {
        if (d[k]) {
          const a = toMin(d[k][0]), b = toMin(d[k][1]);
          inner += `<div class="w" style="left:${pct(a)}%;width:${Math.max(0.6, pct(b - a))}%"></div>`;
        }
      }
      if (i < todayIdx) inner += `<div class="past" style="width:100%"></div>`;
      if (i === todayIdx) inner += `<div class="past" style="width:${nowPct}%"></div><div class="now" style="left:${nowPct}%"></div>`;
      const tip = d.free ? esc(d.free.name + (d.free.profile ? ` → ${d.free.profile}` : "")) : "";
      html += `<div class="d ${i === todayIdx ? "today" : ""} ${d.free ? "free" : ""}" ${d.free ? `title="${tip}"` : ""}>${t.days_short[i]}${d.free ? `<ha-icon icon="${esc(d.free.icon || "mdi:calendar-star")}"></ha-icon>` : ""}</div><div class="track ${i === todayIdx ? "today" : ""}">${inner}</div>`;
    });
    return html + `</div>`;
  }

  /**
   * Sonnenauf-/-untergang eines Tages in Minuten (Ortszeit), berechnet aus dem Standort von HA.
   * Rechenweg wie in suncalc (Vladimir Agafonkin, BSD-Lizenz). Ohne Standort: Termin aus sun.sun.
   */
  function sunTime(hass, rising, date) {
    const lat = hass?.config?.latitude, lng = hass?.config?.longitude;
    if (typeof lat !== "number" || typeof lng !== "number") {
      const iso = hass?.states["sun.sun"]?.attributes?.[rising ? "next_rising" : "next_setting"];
      if (!iso) return null;
      const d = new Date(iso);
      return d.getHours() * 60 + d.getMinutes();
    }
    const rad = Math.PI / 180, dayMs = 86400000, J1970 = 2440588, J2000 = 2451545, J0 = 0.0009, e = rad * 23.4397;
    const day = new Date(date || Date.now()); day.setHours(12, 0, 0, 0);
    const toDays = (d) => d.valueOf() / dayMs - 0.5 + J1970 - J2000;
    const fromJulian = (j) => new Date((j + 0.5 - J1970) * dayMs);
    const lw = rad * -lng, phi = rad * lat;
    const n = Math.round(toDays(day) - J0 - lw / (2 * Math.PI));
    const transit = (ht) => J0 + (ht + lw) / (2 * Math.PI) + n;
    const ds = transit(0);
    const M = rad * (357.5291 + 0.98560028 * ds);
    const L = M + rad * (1.9148 * Math.sin(M) + 0.02 * Math.sin(2 * M) + 0.0003 * Math.sin(3 * M)) + rad * 102.9372 + Math.PI;
    const dec = Math.asin(Math.sin(e) * Math.sin(L));
    const solarJ = (x) => J2000 + x + 0.0053 * Math.sin(M) - 0.0069 * Math.sin(2 * L);
    const cosW = (Math.sin(rad * -0.833) - Math.sin(phi) * Math.sin(dec)) / (Math.cos(phi) * Math.cos(dec));
    if (cosW < -1 || cosW > 1) return null; // Polartag/-nacht
    const jNoon = solarJ(ds), jSet = solarJ(transit(Math.acos(cosW)));
    const tm = fromJulian(rising ? jNoon - (jSet - jNoon) : jSet);
    return tm.getHours() * 60 + tm.getMinutes();
  }
  /** Nächster Tag (ab heute), der zur Tagesgruppe gehört, für die geschätzte Sonnenzeit in der Tabelle. */
  function nextDateFor(mode, group) {
    const todayIdx = (new Date().getDay() + 6) % 7;
    for (let k = 0; k < 7; k++) {
      const i = (todayIdx + k) % 7;
      if (groupFor(mode, i) === group) { const d = weekDate(i); if (i < todayIdx) d.setDate(d.getDate() + 7); return d; }
    }
    return weekDate(todayIdx);
  }
  /** Datum des Wochentags i (0 = Mo) in dieser Woche. */
  function weekDate(i) {
    const d = new Date(); d.setHours(12, 0, 0, 0);
    d.setDate(d.getDate() - ((d.getDay() + 6) % 7) + i);
    return d;
  }
  /** Versatz als Text: "+45 min", "-1 h 30 min", "+2 h". */
  const fmtOff = (m) => {
    const a = Math.abs(m), s = m > 0 ? "+" : m < 0 ? "-" : "";
    if (a < 60) return `${s}${a} min`;
    return `${s}${Math.floor(a / 60)} h${a % 60 ? ` ${a % 60} min` : ""}`;
  };
  /** Nächster Versatz-Wert: bis 1 h in 5-, darüber in 15-Minuten-Schritten, höchstens ±6 h. */
  const offStep = (cur, dir) => {
    let next = cur + dir * (Math.abs(cur + dir * 5) > 60 ? 15 : 5);
    if (Math.abs(next) > 60) next = Math.round(next / 15) * 15;
    return Math.max(-360, Math.min(360, next));
  };
  const fromMin = (m) => `${String(Math.floor(m / 60) % 24).padStart(2, "0")}:${String(Math.round(m % 60)).padStart(2, "0")}`;

  /** Geschätzte Zeit einer Zelle (Uhrzeit, Sonne oder Helligkeitsfenster). */
  function cellPlan(profile, cell, kind, hass, date) {
    const trig = cell[`${kind}_trigger`] || profile[`${kind}_trigger`] || "time";
    if (trig === "time") return { trig, at: cell[kind] };
    const e = toMin(profile[`${kind}_earliest`] || (kind === "open" ? "06:00" : "16:00"));
    const l = Math.max(e, toMin(profile[`${kind}_latest`] || (kind === "open" ? "09:30" : "22:00")));
    if (trig === "lux") return { trig, at: fromMin(kind === "open" ? e : l), window: [fromMin(e), fromMin(l)] };
    const sun = sunTime(hass, kind === "open", date);
    const cand = sun === null ? l : sun + Number(profile[`${kind}_offset`] || 0);
    return { trig, at: fromMin(Math.min(Math.max(cand, e), l)) };
  }

  /** Woche (Mo–So) aus einem, auch ungespeicherten, Profil berechnen. */
  function weekFromProfile(profile, hass, attrs) {
    const out = [];
    for (let i = 0; i < 7; i++) {
      // freie Tage (Feiertage, Ferien aus den Kalendern) nutzen den Plan des eingestellten Wochentags
      const iso = (() => { const x = weekDate(i); return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`; })();
      const free = attrs?.free_days?.[iso];
      // Kalender-Regel: anderes Profil oder Plan eines anderen Wochentags für diesen Tag
      const useProf = free?.profile && attrs?.profiles?.[free.profile] ? attrs.profiles[free.profile] : profile;
      const wd = free && free.plan !== null && free.plan !== undefined ? Number(free.plan) : i;
      const cell = useProf.times[groupFor(useProf.mode, wd)] || { open: "07:00", close: "20:00" };
      const o = cellPlan(useProf, cell, "open", hass, weekDate(i));
      const c = cellPlan(useProf, cell, "close", hass, weekDate(i));
      const d = { open: o.at, close: c.at, open_sun: o.trig === "sun", close_sun: c.trig === "sun" };
      if (free) d.free = free;
      if (o.window) d.open_window = o.window;
      if (c.window) d.close_window = c.window;
      out.push(d);
    }
    return out;
  }
  function groupFor(mode, wd) {
    if (mode === "weekdays_weekend") return wd < 5 ? "wd" : "we";
    if (mode === "weekdays_sat_sun") return wd < 5 ? "wd" : wd === 5 ? "sa" : "su";
    if (mode === "mon_sat_sun") return wd < 6 ? "ms" : "su";
    if (mode === "daily") return "all";
    return `d${wd}`;
  }

  // ================================================================== Karte: eine Jalousie
  class CoverControlScheduleCard extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._built = false;
      this._dragging = false;
      this._panelOpen = false;
      this._draft = null;
      this._draftName = null;
      this._dirty = false;
      this._form = null; // "new" | "rename" | "period"
      this._panelSig = "";
    }

    static getStubConfig(hass) {
      const sched = allSchedules(hass)[0];
      const cover = sched?.attributes.cover_entity || Object.keys(hass?.states || {}).find((e) => e.startsWith("cover.")) || "cover.example";
      return { entity: cover, hub_button: true };
    }

    static getConfigForm() {
      return {
        schema: [
          { name: "entity", required: true, selector: { entity: { domain: "cover" } } },
          { name: "name", selector: { text: {} } },
          { name: "icon", selector: { icon: {} } },
          STYLE_FIELD,
          ...COLOR_FIELDS,
          {
            type: "grid", name: "", schema: [
              { name: "show_presets", selector: { boolean: {} } },
              { name: "hide_slider", selector: { boolean: {} } },
              { name: "show_week", selector: { boolean: {} } },
              { name: "show_next", selector: { boolean: {} } },
              { name: "invert", selector: { boolean: {} } },
              { name: "hub_button", selector: { boolean: {} } },
            ],
          },
        ],
        computeLabel: (s) => ({
          entity: "Jalousie / Cover", name: "Name", icon: "Icon", card_style: "Design", color_mode: "Farben", icon_color: "Eigene Farbe Symbole", text_color: "Eigene Farbe Text",
          hide_slider: "Positionslinie ausblenden", show_presets: "Positions-Taster anzeigen",
          show_week: "Wochenübersicht im Zeitplan", show_next: "Nächste Fahrt im Untertitel", invert: "Öffnet/Schließt vertauscht (ohne Zeitplan)", hub_button: "Taster Zentrale (Popup)",
        }[s.name]),
      };
    }

    setConfig(config) {
      if (!config?.entity) throw new Error("entity fehlt / missing");
      const old = this._config;
      // Taster „Zentrale (Popup)“ standardmäßig an; im Editor abschaltbar
      this._config = { hide_slider: false, show_presets: true, show_week: true, show_next: true, hub_button: true, ...config };
      if (old && old.entity !== this._config.entity) { this._draft = null; this._panelSig = ""; }
      if (this._built) { this._rebuildChips(); this._update(true); }
    }

    set hass(hass) {
      const first = !this._hass;
      this._hass = hass;
      if (this._popup) this._popup.hub.hass = hass;
      if (!this._built) this._build();
      const cover = hass.states[this._config.entity];
      const sched = findSchedule(hass, this._config.entity);
      const hub = sched ? null : findHub(hass);
      if (!first && cover === this._cover && sched === this._sched && hub === this._hubSt) return;
      const presetsChanged = JSON.stringify(sched?.attributes.presets || hub?.attributes.presets || []) !== this._presetKey;
      this._cover = cover;
      this._sched = sched;
      this._hubSt = hub;
      this._checkGear();
      if (presetsChanged) this._rebuildChips();
      this._update(false);
    }

    getCardSize() { return this._config?.hide_slider ? 2 : 3; }

    /** Zahnrad nur für Admins und Benutzer aus „Wer darf Einstellungen ändern“. */
    _checkGear() {
      if (!this._els) return;
      const target = this._sched ? this._config.entity : null;
      const key = `${this._hass?.user?.id}|${target}`;
      if (key === this._gearKey) return;
      this._gearKey = key;
      this._els.gear.classList.add("hidden");
      if (target) settingsAllowed(this._hass, target).then((ok) => { if (this._gearKey === key) this._els.gear.classList.toggle("hidden", !ok); });
    }
    getGridOptions() { return { columns: 12, min_columns: 6 }; }

    // ------------------------------------------------------------ Aufbau (einmal)
    _build() {
      this._built = true;
      this.shadowRoot.innerHTML = `
        <style>${PRISM_CSS}</style>
        <div class="card">
          <div class="header">
            <div class="icon-box" data-act="more"><ha-icon icon="mdi:window-shutter"></ha-icon></div>
            <div class="info" data-act="more">
              <div class="title"></div>
              <div class="subtitle"></div>
            </div>
            <div class="hdr-right">
              <div class="contact-ind"></div>
              <div class="mini-btn gear hidden" data-act="settings"><ha-icon icon="mdi:cog"></ha-icon></div>
              <div class="mini-btn auto-badge hidden" data-act="panel"><ha-icon icon="mdi:calendar-clock"></ha-icon></div>
              <div class="mini-btn panel-toggle hidden" data-act="panel"><ha-icon icon="mdi:chevron-down"></ha-icon></div>
            </div>
          </div>
          <div class="slider-track"><div class="slider-fill"></div></div>
          <div class="controls">
            <div class="btn" data-act="up"><ha-icon icon="mdi:arrow-up"></ha-icon></div>
            <div class="btn" data-act="stop"><ha-icon icon="mdi:pause"></ha-icon></div>
            <div class="btn" data-act="down"><ha-icon icon="mdi:arrow-down"></ha-icon></div>
          </div>
          <div class="bar"><div class="chip-row"></div></div>
          <div class="hub-row hidden"><div class="btn" data-act="hub"><ha-icon icon="mdi:window-shutter-cog"></ha-icon><span class="lbl"></span></div></div>
          <div class="panel"></div>
        </div>`;
      const root = this.shadowRoot;
      this._els = {
        card: root.querySelector(".card"), icon: root.querySelector(".icon-box ha-icon"),
        title: root.querySelector(".title"), sub: root.querySelector(".subtitle"),
        badge: root.querySelector(".auto-badge"), panelToggle: root.querySelector(".panel-toggle"), contacts: root.querySelector(".contact-ind"),
        track: root.querySelector(".slider-track"), fill: root.querySelector(".slider-fill"),
        up: root.querySelector('[data-act="up"]'), down: root.querySelector('[data-act="down"]'),
        bar: root.querySelector(".bar"), chips: root.querySelector(".chip-row"), panel: root.querySelector(".panel"),
        hubRow: root.querySelector(".hub-row"), hubLabel: root.querySelector(".hub-row .lbl"), gear: root.querySelector(".gear"),
      };
      root.addEventListener("click", (e) => this._onClick(e));
      root.addEventListener("change", (e) => this._onChange(e));
      root.addEventListener("input", (e) => this._onInput(e));
      root.addEventListener("contextmenu", (e) => {
        if (e.composedPath().some((n) => n.dataset?.act === "more")) { e.preventDefault(); this._moreInfo(); }
      });
      // Positionslinie ziehen
      const tr = this._els.track;
      tr.addEventListener("pointerdown", (e) => {
        this._dragging = true;
        tr.setPointerCapture(e.pointerId);
        this._els.fill.style.transition = "none";
        this._drag(e);
      });
      tr.addEventListener("pointermove", (e) => this._dragging && this._drag(e));
      const end = () => {
        if (!this._dragging) return;
        this._dragging = false;
        this._els.fill.style.transition = "";
        const pct = Math.round(parseFloat(this._els.fill.style.width) || 0);
        this._setPosition(pct);
        clearTimeout(this._resync);
        this._resync = setTimeout(() => this._update(false), 4000);
      };
      tr.addEventListener("pointerup", end);
      tr.addEventListener("pointercancel", end);
      this._rebuildChips();
    }

    _drag(e) {
      const r = this._els.track.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width));
      this._els.fill.style.width = `${p * 100}%`;
      this._els.sub.textContent = `${Math.round(p * 100)}${txt(this._hass).open_pct}`;
    }

    _presets() {
      return this._sched?.attributes.presets || this._hubSt?.attributes.presets || [];
    }

    /** Positions-Taster: nur neu aufbauen, wenn sich die Taster selbst ändern. */
    _rebuildChips() {
      if (!this._els) return;
      const presets = this._config?.show_presets === false ? [] : this._presets();
      this._presetKey = JSON.stringify(this._presets());
      this._els.chips.innerHTML = presets.map((p, i) => `
        <div class="chip preset" data-act="preset" data-i="${i}" data-pos="${p.position}">
          ${p.icon ? `<ha-icon icon="${esc(p.icon)}"></ha-icon>` : ""}
          <span>${esc(p.name || `${p.position} %`)}</span>
        </div>`).join("");
      this._chipEls = [...this._els.chips.querySelectorAll(".chip.preset")];
      this._update(true);
    }

    // ------------------------------------------------------------ Aktualisieren (ohne Neuaufbau)
    _update(force) {
      if (!this._els || !this._hass) return;
      const t = txt(this._hass);
      const cover = this._cover;
      const a = this._sched?.attributes;
      const pos = coverPos(cover);
      const state = cover?.state;
      const moving = state === "opening" || state === "closing";

      this._els.title.textContent = this._config.name || cleanName(cover?.attributes.friendly_name) || this._config.entity;
      const icon = this._config.icon || (pos > 0 ? "mdi:window-shutter-open" : "mdi:window-shutter");
      if (this._els.icon.getAttribute("icon") !== icon) this._els.icon.setAttribute("icon", icon);
      this._els.card.classList.toggle("is-open", pos > 0);
      this._els.card.classList.toggle("light", isLight(this._config.card_style, this._hass));
      applyColors(this._els.card, this._config, this._hass);

      let status;
      if (!cover || state === "unavailable") status = t.unavailable;
      else if (state === (this._swap() ? "closing" : "opening")) status = `${t.opening} ${pos} %`;
      else if (state === (this._swap() ? "opening" : "closing")) status = `${t.closing} ${pos} %`;
      else if (pos >= 100) status = t.open;
      else if (pos <= 0) status = t.closed;
      else status = `${pos}${t.open_pct}`;
      if (a && a.automation && this._config.show_next && a.next_action && a.next_at) {
        // Tag nur nennen, wenn die nächste Fahrt nicht heute ist
        const today = new Date();
        const iso = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
        let when = a.next_at;
        if (a.next_date && a.next_date !== iso) {
          const d = new Date(`${a.next_date}T12:00:00`);
          const diff = Math.round((d - new Date(`${iso}T12:00:00`)) / 86400000);
          when = `${diff === 1 ? t.tomorrow : t.days_short[(d.getDay() + 6) % 7]} ${a.next_at}`;
        }
        status += ` · ${fmt(a.next_action === "open" ? t.opens_at : t.closes_at, { t: when })}`;
      }
      if (a?.pending_close) status += ` · ${t.close_waits}`;
      if (!this._dragging) {
        this._els.sub.textContent = status;
        this._els.fill.style.width = `${pos}%`;
      }
      this._els.track.classList.toggle("hidden", !!this._config.hide_slider);
      this._els.track.style.marginBottom = this._config.hide_slider ? "0" : "";
      // bei getauschten Tastern leuchtet der Taster, der die Fahrt ausgelöst hat
      this._els.up.classList.toggle("active", state === (this._swap() ? "closing" : "opening"));
      this._els.down.classList.toggle("active", state === (this._swap() ? "opening" : "closing"));

      // Positions-Taster: laut Einstellung immer oder nie
      this._els.bar.classList.toggle("show", (this._chipEls?.length || 0) > 0);
      // Pfeil oben rechts klappt die Zeitsteuerung auf (nur mit Zeitplan)
      // Benutzerrechte (Wer sieht es): ohne Berechtigung kein Aufklappen, Kalender-Symbol nur Anzeige
      const mayOpen = canSee(this._config, this._hass, "schedule", this.preview);
      if (!mayOpen && this._panelOpen) { this._panelOpen = false; this._els.panel.classList.remove("show"); }
      this._els.panelToggle.classList.toggle("hidden", !a || !mayOpen);
      this._els.badge.classList.toggle("locked", !mayOpen);
      // Taster für die Zentrale als Popup (Option „hub_button“)
      // nur bei aufgeklappter Zeitsteuerung
      this._els.hubRow.classList.toggle("hidden", !this._config.hub_button || !this._panelOpen);
      this._els.hubLabel.textContent = t.hub_title;
      this._els.panelToggle.classList.toggle("rot", this._panelOpen);
      // Kalender-Symbol neben dem Pfeil: blau = Automatik an, grau = aus
      this._els.badge.classList.toggle("hidden", !a);
      this._els.badge.classList.toggle("on", !!a?.automation);
      this._els.badge.style.opacity = a?.automation ? "1" : "0.45";
      this._els.badge.title = a?.automation ? t.auto_on : t.auto_off;

      // Kontakte (aus den Einstellungen der Jalousie) als kleine Symbole neben der Automatik
      const contacts = a?.contacts || [];
      const ckey = contacts.join(",");
      if (ckey !== this._contactKey) {
        this._contactKey = ckey;
        this._els.contacts.innerHTML = contacts
          .map((c) => `<div class="mini-btn contact" data-act="contact" data-entity="${esc(c)}"></div>`)
          .join("");
      }
      this._els.contacts.querySelectorAll(".contact").forEach((el) => {
        const st = this._hass.states[el.dataset.entity];
        const open = st?.state === "on";
        const door = ["door", "garage_door"].includes(st?.attributes?.device_class);
        // schlanke Linien-Symbole wie in der ezaiot-Karte (offen = Flügel schwenkt heraus)
        const kind = (door ? "door" : "window") + (open ? "_open" : "");
        if (el.dataset.kind !== kind) {
          el.dataset.kind = kind;
          el.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">${CONTACT_SVG[kind]}</svg>`;
        }
        el.classList.toggle("open", open);
        el.title = `${cleanName(st?.attributes?.friendly_name || el.dataset.entity)} – ${open ? t.contact_open : t.contact_closed}`;
      });

      // aktiver Positions-Taster: der nächstgelegene, wenn die Jalousie höchstens 8 % davon steht
      // (viele Jalousien melden nicht genau die angefahrene Position zurück)
      let best = null;
      (this._chipEls || []).forEach((el) => {
        const d = Math.abs(Number(el.dataset.pos) - pos);
        if (d <= 8 && (!best || d < best.d)) best = { el, d };
      });
      (this._chipEls || []).forEach((el) => el.classList.toggle("active", !moving && !!cover && best?.el === el));

      if (this._panelOpen) this._renderPanel(force);
    }

    // ------------------------------------------------------------ Zeitplan-Bereich
    _panelSignature() {
      const a = this._sched?.attributes || {};
      return JSON.stringify([a.profiles, a.base_profile, a.active_profile, a.automation, a.contacts_open, a.pending_close, a.special_upcoming, a.free_days, a.profile_source,
        a.today, a.week, this._draftName, this._form, this._dirty ? this._draft : null, lang(this._hass)]);
    }

    _ensureDraft() {
      const a = this._sched?.attributes;
      if (!a) return;
      if (!this._draftName || !a.profiles[this._draftName]) { this._draftName = a.active_profile; this._dirty = false; }
      if (!this._dirty) this._draft = clone(a.profiles[this._draftName]);
    }

    _renderPanel(force) {
      const t = txt(this._hass);
      const a = this._sched?.attributes;
      const panel = this._els.panel;
      if (!a) {
        panel.innerHTML = `<div class="muted">${t.no_schedule}</div>`;
        return;
      }
      this._ensureDraft();
      const sig = this._panelSignature();
      if (!force && sig === this._panelSig) return;
      // Während ungespeicherter Änderungen nicht von außen neu zeichnen (sonst gehen Klicks/Eingaben verloren)
      if (!force && this._dirty) return;
      // Nicht neu zeichnen, während ein Eingabefeld den Fokus hat (Tippen würde unterbrochen)
      const focused = this.shadowRoot.activeElement;
      if (!force && focused && panel.contains(focused) && ["INPUT", "SELECT"].includes(focused.tagName)) return;
      this._panelSig = sig;
      const d = this._draft;
      const names = Object.keys(a.profiles);
      const isBase = this._draftName === a.base_profile;
      const isActive = this._draftName === a.active_profile;
      const period = a.profiles[this._draftName]?.period;
      const hasLux = !!a.lux_sensor;

      const stepper = (key, val, unit, step) => `
        <div class="stepper" data-key="${key}" data-step="${step}">
          <div class="s" data-act="step" data-dir="-1"><ha-icon icon="mdi:minus"></ha-icon></div>
          <div class="v">${esc(val)}${unit}</div>
          <div class="s" data-act="step" data-dir="1"><ha-icon icon="mdi:plus"></ha-icon></div>
        </div>`;
      const groups = GROUPS[d.mode] || GROUPS.weekdays_weekend;
      const trigOf = (g, kind) => d.times[g]?.[`${kind}_trigger`] || d[`${kind}_trigger`] || "time";
      const used = (kind, trig) => groups.some((g) => trigOf(g, kind) === trig);

      // Abschnitte Öffnen/Schließen: Position immer, Sonne/Helligkeit nur, wenn ein Tag sie benutzt
      const evBlock = (kind) => {
        const isOpen = kind === "open";
        const sun = used(kind, "sun"), lux = used(kind, "lux");
        let extra = "";
        if (sun) {
          extra += `<div class="row"><span class="lab">${t.offset}</span>${stepper(`${kind}_offset`, fmtOff(Number(d[`${kind}_offset`] || 0)), "", 5)}
            <span class="muted">${isOpen ? t.trig_open_sun : t.trig_close_sun}</span></div>`;
        }
        if (lux) {
          extra += `<div class="row"><span class="lab">${t.threshold}</span>${stepper(`${kind}_lux`, d[`${kind}_lux`], " lx", d[`${kind}_lux`] >= 1000 ? 100 : 10)}</div>`;
        }
        if (sun || lux) {
          extra += `<div class="row"><span class="lab">${t.earliest}</span><input type="time" data-key="${kind}_earliest" value="${esc(d[`${kind}_earliest`])}"></div>
            <div class="row"><span class="lab">${t.latest}</span><input type="time" data-key="${kind}_latest" value="${esc(d[`${kind}_latest`])}"></div>`;
        }
        if (lux) extra += `<div class="muted">${fmt(t.lux_hint, { d: a.lux_delay ?? 5 })}</div>`;
        // erledigt oder vorbei: Zeit von morgen zeigen
        const evT = isOpen ? a.today.open : a.today.close;
        const endT = evT.window ? evT.window[1] : evT.at;
        const nowM = new Date().getHours() * 60 + new Date().getMinutes();
        const past = a.done?.[kind] || toMin(endT) <= nowM;
        let today = past && a.tomorrow ? (isOpen ? a.tomorrow.open : a.tomorrow.close) : evT;
        // Vorschau aus dem bearbeiteten Profil (Versatz, Zeiten …), solange es das gültige Profil ist
        if (this._draftName === a.active_profile) {
          const day = new Date(); day.setHours(12, 0, 0, 0);
          if (past && a.tomorrow) day.setDate(day.getDate() + 1);
          const wd = (day.getDay() + 6) % 7;
          const cellNow = d.times[groupFor(d.mode, wd)];
          if (cellNow) { const pl = cellPlan(d, cellNow, kind, this._hass, day); today = { at: pl.at, window: pl.window }; }
        }
        const dayLbl = past && a.tomorrow ? t.tomorrow_cap : t.today;
        return `
          <div class="sect">
            <div class="sect-title"><ha-icon icon="${isOpen ? "mdi:weather-sunset-up" : "mdi:weather-sunset-down"}"></ha-icon>${isOpen ? t.open_ev : t.close_ev}
              <span class="sub">${dayLbl}: ${esc(today.window?.join("–") || today.at)}</span></div>
            <div class="row"><span class="lab">${t.position}</span>${stepper(`${kind}_position`, d[`${kind}_position`], " %", 5)}</div>
            ${extra}
          </div>`;
      };

      // Zelle: Auslöser-Symbol und Uhrzeit bzw. geschätzte Sonnenzeit/Helligkeitsfenster
      const trigIcon = { time: "mdi:clock-outline", sun: "mdi:white-balance-sunny", lux: "mdi:brightness-5" };
      const cell = (g, kind) => {
        const trig = trigOf(g, kind);
        const plan = cellPlan(d, d.times[g], kind, this._hass, nextDateFor(d.mode, g));
        const body = trig === "time"
          ? `<input type="time" data-time="${g}" data-which="${kind}" value="${esc(d.times[g][kind])}">`
          : trig === "sun"
            ? `<div class="est">~${esc(plan.at)}</div>`
            : `<div class="est">${esc(plan.window.join("–"))}</div>`;
        return `<div class="cell"><div class="trig ${trig}" data-act="cell-trig" data-g="${g}" data-which="${kind}" title="${t["trig_" + trig]}">
          <ha-icon icon="${trigIcon[trig]}"></ha-icon></div>${body}</div>`;
      };
      const openHead = t.col_open_time;
      const closeHead = t.col_close_time;
      const timesRows = groups.map((g) => `
        <div class="g"><ha-icon icon="${GROUP_ICONS[g]}"></ha-icon>${t.groups[g]}</div>
        ${cell(g, "open")}
        ${cell(g, "close")}`).join("") + `<div></div><div class="muted" style="grid-column: span 2; text-align:center">${t.cell_hint}</div>`;

      let contactsLine = "";
      if (a.contacts?.length) {
        const open = (a.contacts_open || []).map((c) => cleanName(this._hass.states[c]?.attributes.friendly_name || c));
        contactsLine = open.length
          ? `<div class="muted warn">${fmt(t.contacts_open, { c: esc(open.join(", ")) })}${a.pending_close ? ` · ${t.close_waits}` : ""}${a.vent_position ? ` · ${fmt(t.vent, { p: a.vent_position })}` : ""}</div>`
          : "";
      }

      let form = "";
      if (this._form === "new" || this._form === "rename") {
        form = `<div class="inline-form">
          <input type="text" data-form="name" placeholder="${t.name}" value="${this._form === "rename" ? esc(this._draftName) : ""}">
          <div class="btn primary" data-act="form-ok" style="padding:0 14px">${t.ok}</div>
          <div class="btn" data-act="form-cancel" style="padding:0 14px">${t.cancel}</div></div>`;
      } else if (this._form === "period") {
        form = `<div class="inline-form">
          <input type="date" data-form="start" value="${esc(period?.start || "")}">
          <span class="muted">–</span>
          <input type="date" data-form="end" value="${esc(period?.end || "")}">
          <div class="btn primary" data-act="form-ok" style="padding:0 14px">${t.ok}</div>
          ${period ? `<div class="btn" data-act="period-remove" style="padding:0 14px">${t.remove_period}</div>` : ""}
          <div class="btn" data-act="form-cancel" style="padding:0 14px">${t.cancel}</div></div>`;
      }

      const week = this._config.show_week
        ? `<div class="sect"><div class="sect-title"><ha-icon icon="mdi:calendar-week"></ha-icon>${t.week}</div>
            ${weekHtml(weekFromProfile(d, this._hass, a), t)}</div>`
        : "";

      panel.innerHTML = `
        <div class="sect">
          <div class="sect-title"><ha-icon icon="mdi:calendar-clock"></ha-icon>${t.schedule}
            <span class="sub">${t.active_profile}: ${esc(a.active_profile)}${["calendar", "rule"].includes(a.profile_source) ? ` (${t.from_calendar})` : a.profile_source === "period" ? ` (${t.period})` : ""}</span></div>
          <div class="auto-box ${a.automation ? "on" : ""}" data-act="auto">
            <div class="ab-icon"><ha-icon icon="${a.automation ? "mdi:calendar-clock" : "mdi:calendar-remove-outline"}"></ha-icon></div>
            <div class="ab-text"><div class="ab-title">${t.automation}</div>
              <div class="muted">${a.automation ? t.auto_on_hint : t.auto_off_hint}</div></div>
            <div class="toggle ${a.automation ? "on" : ""}"></div>
          </div>
          ${contactsLine}
          <div class="lab-line">${t.applies}</div>
          <div class="row" style="margin-top:4px">
            <select data-act="apply-mode">
              <option value="__calendar__" ${a.calendar_mode ? "selected" : ""}>📅 ${t.calendar_based}</option>
              ${names.map((n) => `<option value="${esc(n)}" ${!a.calendar_mode && n === a.base_profile ? "selected" : ""}>${esc(n)}</option>`).join("")}
            </select>
          </div>
          <div class="muted">${a.calendar_mode ? fmt(t.calendar_based_hint, { p: esc(a.fallback_profile || "Normal") }) : t.fixed_hint}</div>
          ${a.calendar_mode ? this._specialHtml(a, t) : ""}
          <div class="lab-line">${t.edit_profile}</div>
          <div class="row">
            <select data-act="profile">${names.map((n) => `<option value="${esc(n)}" ${n === this._draftName ? "selected" : ""}>${esc(n)}${a.profiles[n].period ? ` (${a.profiles[n].period.start.slice(8, 10)}.${a.profiles[n].period.start.slice(5, 7)}.–${a.profiles[n].period.end.slice(8, 10)}.${a.profiles[n].period.end.slice(5, 7)}.)` : ""}</option>`).join("")}</select>

            ${isActive ? `<span class="pill">${t.applies_now}</span>` : ""}
          </div>
          <div class="icon-row">
            <div class="mini-btn" data-act="form-new" title="${t.new_profile}"><ha-icon icon="mdi:plus"></ha-icon></div>
            <div class="mini-btn" data-act="form-rename" title="${t.rename}"><ha-icon icon="mdi:pencil"></ha-icon></div>
            ${isBase ? "" : `<div class="mini-btn" data-act="form-period" title="${t.period}"><ha-icon icon="mdi:calendar-range"></ha-icon></div>`}
            ${isBase || names.length < 2 ? "" : `<div class="mini-btn" data-act="delete" title="${t.delete}"><ha-icon icon="mdi:delete-outline"></ha-icon></div>`}
          </div>
          ${form}
          <div class="row"><span class="lab">${t.mode}</span>
            <select data-key="mode">${Object.entries(t.modes).map(([k, v]) => `<option value="${k}" ${k === d.mode ? "selected" : ""}>${v}</option>`).join("")}</select>
          </div>
        </div>
        <div class="sect">
          <div class="times">
            <div></div><div class="h">${openHead}</div><div class="h">${closeHead}</div>
            ${timesRows}
          </div>
        </div>
        ${evBlock("open")}
        ${evBlock("close")}
        ${week}
        <div class="actions">
          <span class="muted warn unsaved ${this._dirty ? "" : "hidden"}" style="margin-right:auto;align-self:center">${t.unsaved}</span>
          <div class="btn discard ${this._dirty ? "" : "hidden"}" data-act="discard">${t.discard}</div>
          <div class="btn primary save" data-act="save" ${this._dirty ? "" : "disabled"}><ha-icon icon="mdi:content-save-outline"></ha-icon>${t.save}</div>
        </div>`;
    }

    /** Änderung merken. Der Speichern-Taster wird dabei nie ersetzt (sonst ginge der Klick verloren). */
    /** „Nächste besondere Tage“ aus den Kalender-Regeln (Ferien, Feiertage, Urlaub …). */
    _specialHtml(a, t) {
      const list = a.special_upcoming || [];
      if (!list.length) return "";
      const d = (iso) => `${iso.slice(8, 10)}.${iso.slice(5, 7)}.`;
      return `<div class="lab-line">${t.special_days}</div><div class="special">${list.map((s) => `
        <div class="it"><ha-icon icon="${esc(s.icon || "mdi:calendar-star")}"></ha-icon>
          <span class="dt">${s.start === s.end ? d(s.start) : `${d(s.start)}–${d(s.end)}`}</span><span>${esc(s.name)}</span>
          <span class="pf">${s.profile ? `→ ${esc(s.profile)}` : s.plan !== null && s.plan !== undefined ? `→ ${t.groups["d" + s.plan]}` : ""}</span></div>`).join("")}</div>`;
    }

    _markDirty(rerender) {
      this._dirty = true;
      if (rerender) { this._renderPanel(true); return; }
      const p = this._els.panel;
      p.querySelector(".unsaved")?.classList.remove("hidden");
      p.querySelector(".discard")?.classList.remove("hidden");
      p.querySelector(".save")?.removeAttribute("disabled");
      this._panelSig = this._panelSignature();
    }

    // ------------------------------------------------------------ Ereignisse
    _onClick(e) {
      const el = e.composedPath().find((n) => n.dataset?.act);
      if (!el) return;
      const act = el.dataset.act;
      const a = this._sched?.attributes;
      const t = txt(this._hass);
      switch (act) {
        case "more": this._moreInfo(); break;
        case "contact": this._moreInfo(el.dataset.entity); break;
        case "hub": this._openHub(); break;
        case "settings": openSettings(this._hass, this._config.entity, this._els.title.textContent); break;
        // Befehle immer normal; „Öffnet/Schließt vertauscht“ ändert nur die Anzeige
        case "up": this._hass.callService("cover", "open_cover", { entity_id: this._config.entity }); break;
        case "down": this._hass.callService("cover", "close_cover", { entity_id: this._config.entity }); break;
        case "stop": this._hass.callService("cover", "stop_cover", { entity_id: this._config.entity }); break;
        case "preset": this._setPosition(Number(el.dataset.pos)); break;
        case "panel":
          if (!canSee(this._config, this._hass, "schedule", this.preview)) break;
          this._panelOpen = !this._panelOpen;
          this._els.panel.classList.toggle("show", this._panelOpen);
          if (this._panelOpen) this._renderPanel(true);
          this._els.panelToggle.classList.toggle("rot", this._panelOpen);
          this._els.hubRow.classList.toggle("hidden", !this._config.hub_button || !this._panelOpen);
          break;
        case "auto":
          e.stopPropagation();
          if (a) this._svc("set_automation", { enabled: !a.automation });
          break;
        case "step": {
          const box = el.closest(".stepper");
          const key = box.dataset.key;
          const step = Number(box.dataset.step);
          const lim = key.endsWith("position") ? [0, 100] : key.endsWith("offset") ? [-360, 360] : [0, 100000];
          this._draft[key] = key.endsWith("offset")
            ? offStep(Number(this._draft[key] || 0), Number(el.dataset.dir))
            : Math.max(lim[0], Math.min(lim[1], Number(this._draft[key] || 0) + Number(el.dataset.dir) * step));
          this._markDirty(true);
          break;
        }
        case "cell-trig": {
          // Uhrzeit → Sonne → Helligkeit (nur mit Helligkeitssensor) → Uhrzeit
          const c = this._draft.times[el.dataset.g];
          const key = `${el.dataset.which}_trigger`;
          const order = a?.lux_sensor ? ["time", "sun", "lux"] : ["time", "sun"];
          const cur = c[key] || this._draft[key] || "time";
          c[key] = order[(order.indexOf(cur) + 1) % order.length];
          this._markDirty(true);
          break;
        }
        case "save": {
          // Wert eines noch fokussierten Eingabefelds übernehmen
          const f = this.shadowRoot.activeElement;
          if (f && f.tagName === "INPUT") this._onInput({ composedPath: () => [f] });
          if (!this._dirty) break;
          el.setAttribute("disabled", "");
          this._svc("save_profile", { profile: this._draftName, data: this._draft })
            .then(() => {
              this._dirty = false;
              this._renderPanel(true);
              this.dispatchEvent(new CustomEvent("hass-notification", { detail: { message: `${this._draftName}: ${t.saved}` }, bubbles: true, composed: true }));
            })
            .catch(() => el.removeAttribute("disabled"));
          break;
        }
        case "discard": this._dirty = false; this._draft = null; this._renderPanel(true); break;
        case "activate": this._svc("set_profile", { profile: this._draftName }); break;
        case "form-new": this._form = "new"; this._renderPanel(true); this._focusForm(); break;
        case "form-rename": this._form = "rename"; this._renderPanel(true); this._focusForm(); break;
        case "form-period": this._form = "period"; this._renderPanel(true); break;
        case "form-cancel": this._form = null; this._renderPanel(true); break;
        case "period-remove":
          this._svc("set_period", { profile: this._draftName }); this._form = null; break;
        case "form-ok": this._submitForm(); break;
        case "delete":
          if (confirm(fmt(t.del_confirm, { p: this._draftName }))) {
            const name = this._draftName;
            this._draftName = a.base_profile; this._dirty = false;
            this._svc("delete_profile", { name });
          }
          break;
        default: break;
      }
    }

    _focusForm() { setTimeout(() => this._els.panel.querySelector("[data-form]")?.focus(), 30); }

    _submitForm() {
      const q = (k) => this._els.panel.querySelector(`[data-form="${k}"]`)?.value?.trim();
      if (this._form === "new") {
        const name = q("name");
        if (name) { this._svc("create_profile", { name, copy_from: this._draftName }); this._draftName = name; this._dirty = false; }
      } else if (this._form === "rename") {
        const name = q("name");
        if (name && name !== this._draftName) { const old = this._draftName; this._draftName = name; this._svc("rename_profile", { name: old, new_name: name }); }
      } else if (this._form === "period") {
        const start = q("start"), end = q("end");
        if (start && end) this._svc("set_period", { profile: this._draftName, start, end });
      }
      this._form = null;
      this._renderPanel(true);
    }

    /** Uhrzeiten schon beim Tippen übernehmen (nicht erst beim Verlassen des Feldes). */
    _onInput(e) {
      const el = e.composedPath()[0];
      if (!el?.dataset || el.tagName !== "INPUT" || !this._draft || !el.value) return;
      if (el.dataset.time) {
        if (this._draft.times[el.dataset.time][el.dataset.which] === el.value) return;
        this._draft.times[el.dataset.time][el.dataset.which] = el.value;
      } else if (el.dataset.key) {
        if (this._draft[el.dataset.key] === el.value) return;
        this._draft[el.dataset.key] = el.value;
      } else return;
      this._markDirty(false);
    }

    _onChange(e) {
      const el = e.composedPath()[0];
      if (!el?.dataset) return;
      if (el.tagName === "INPUT" && (el.dataset.time || el.dataset.key)) { this._onInput(e); return; }
      if (el.dataset.act === "apply-mode") {
        // „Es gilt“: Kalenderbasiert oder festes Profil, sofort übernehmen
        this._svc("set_profile", { profile: el.value });
        return;
      }
      if (el.dataset.act === "profile") {
        this._draftName = el.value; this._dirty = false; this._draft = null; this._form = null;
        this._renderPanel(true);
        return;
      }
      if (el.dataset.time) {
        this._draft.times[el.dataset.time][el.dataset.which] = el.value;
        this._markDirty(false);
        return;
      }
      const key = el.dataset.key;
      if (!key || !this._draft) return;
      this._draft[key] = el.value;
      this._markDirty(key === "mode");
    }

    async _svc(service, data) {
      try {
        await this._hass.callService(DOMAIN, service, { entity_id: this._config.entity, ...data });
      } catch (err) {
        this.dispatchEvent(new CustomEvent("hass-notification", { detail: { message: err?.message || String(err) }, bubbles: true, composed: true }));
        throw err;
      }
    }

    _swap() { return !!(this._sched?.attributes.invert ?? this._config.invert); }

    _setPosition(pos) {
      const cover = this._cover;
      const features = Number(cover?.attributes.supported_features || 0);
      if (features & 4) this._hass.callService("cover", "set_cover_position", { entity_id: this._config.entity, position: pos });
      else this._hass.callService("cover", pos >= 50 ? "open_cover" : "close_cover", { entity_id: this._config.entity });
    }

    _moreInfo(entityId) {
      this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: entityId || this._config.entity } }));
    }

    /** Zentrale als Fenster über dem Dashboard (✕, Esc oder Tipp daneben schließt). */
    _openHub() {
      if (this._popup) return;
      const overlay = document.createElement("div");
      overlay.style.cssText =
        "position:fixed;inset:0;z-index:9999;display:flex;align-items:flex-start;justify-content:center;" +
        "padding:max(16px,env(safe-area-inset-top)) 12px 16px;box-sizing:border-box;overflow-y:auto;" +
        "background:rgba(0,0,0,0.55);backdrop-filter:blur(4px);-webkit-backdrop-filter:blur(4px);";
      const box = document.createElement("div");
      box.style.cssText = "position:relative;width:100%;max-width:520px;margin:auto 0;";
      const close = document.createElement("div");
      close.innerHTML = '<ha-icon icon="mdi:close"></ha-icon>';
      close.title = "Schließen";
      close.style.cssText =
        "position:absolute;top:-6px;right:-6px;z-index:2;width:36px;height:36px;border-radius:50%;cursor:pointer;" +
        "display:flex;align-items:center;justify-content:center;color:#f4f4f5;background:#27272a;" +
        "box-shadow:0 4px 12px rgba(0,0,0,0.5);border:1px solid rgba(255,255,255,0.12);";
      const hub = document.createElement("cover-control-schedule-hub-card");
      hub.setConfig({ start_collapsed: false, popup: true, card_style: this._config.card_style, color_mode: this._config.color_mode, icon_color: this._config.icon_color, text_color: this._config.text_color });
      hub.hass = this._hass;
      box.append(hub);
      hub.addEventListener("ccs-close-popup", () => shut());
      overlay.append(box);
      const shut = () => {
        document.removeEventListener("keydown", onKey);
        overlay.remove();
        this._popup = null;
      };
      const onKey = (e) => { if (e.key === "Escape") shut(); };
      overlay.addEventListener("click", (e) => { if (e.target === overlay) shut(); });
      close.addEventListener("click", shut);
      document.addEventListener("keydown", onKey);
      document.body.append(overlay);
      this._popup = { hub, shut };
    }

    disconnectedCallback() {
      // Popup offen lassen, solange die Karte noch existiert; beim Verlassen der Seite schließen
      setTimeout(() => { if (!this.isConnected && this._popup) this._popup.shut(); }, 500);
    }
  }

  // ================================================================== Karte: Zentrale
  class CoverControlScheduleHubCard extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._selected = null;
      this._collapsed = true;
      this._menu = null;      // Profil mit offenem Menü (lange gedrückt)
      this._menuForm = null;  // "period" | "rename"
      this._result = "";
      this._planOf = "";
      this._copyTo = "__active__";
      this._slotGroups = null;
      this._sig = "";
    }

    static getStubConfig() { return {}; }

    static getConfigForm() {
      return {
        schema: [
          { name: "title", selector: { text: {} } },
          STYLE_FIELD,
          { name: "entities", selector: { entity: { domain: "cover", multiple: true } } },
          {
            type: "grid", name: "", schema: [
              { name: "preselect", selector: { select: { mode: "dropdown", options: [{ value: "all", label: "Alle / all" }, { value: "none", label: "Keine / none" }] } } },
              { name: "start_collapsed", selector: { boolean: {} } },
              { name: "show_controls", selector: { boolean: {} } },
              { name: "show_profiles", selector: { boolean: {} } },
              { name: "show_mode", selector: { boolean: {} } },
              { name: "show_week", selector: { boolean: {} } },
              { name: "show_times", selector: { boolean: {} } },
            ],
          },
        ],
        computeLabel: (s) => ({
          title: "Titel", card_style: "Design", entities: "Jalousien (leer = alle mit Zeitplan)", preselect: "Vorauswahl",
          start_collapsed: "Beim Öffnen eingeklappt", show_controls: "Fahren und Positions-Taster",
          show_profiles: "Profile", show_mode: "Zeitplan-Modus", show_week: "Wochenplan kopieren", show_times: "Zeiten für alle setzen",
        }[s.name]),
      };
    }

    setConfig(config) {
      this._config = { preselect: "all", start_collapsed: true, show_controls: true, show_profiles: true, show_mode: true, show_week: true, show_times: true, ...config };
      this._collapsed = this._config.start_collapsed !== false;
      if (this._hass) this._render(true);
    }

    set hass(hass) {
      this._hass = hass;
      // Zahnrad (Einstellungen der Zentrale) nur für Admins und berechtigte Benutzer
      if (this._gearUser !== hass.user?.id) {
        this._gearUser = hass.user?.id;
        settingsAllowed(hass, "hub").then((ok) => { if (ok !== !!this._gearOk) { this._gearOk = ok; if (this._root) this._render(true); } });
      }
      const scheds = this._schedules();
      const key = JSON.stringify(scheds.map((s) => [s.attributes, hass.states[s.attributes.cover_entity]?.attributes.current_position, hass.states[s.attributes.cover_entity]?.state]))
        + JSON.stringify(findHub(hass)?.attributes || {});
      if (key === this._dataKey) return;
      this._dataKey = key;
      this._render(false);
    }

    getCardSize() { return this._collapsed ? 1 : 8; }

    _schedules() {
      let list = allSchedules(this._hass);
      if (this._config?.entities?.length) {
        list = this._config.entities.map((e) => list.find((s) => s.attributes.cover_entity === e)).filter(Boolean);
      } else {
        list.sort((a, b) => this._name(a).localeCompare(this._name(b)));
      }
      return list;
    }
    _name(s) {
      const c = s.attributes.cover_entity;
      return cleanName(this._hass.states[c]?.attributes.friendly_name || s.attributes.schedule_name || c);
    }
    _sel() {
      const all = this._schedules().map((s) => s.attributes.cover_entity);
      if (this._selected === null) this._selected = new Set(this._config.preselect === "none" ? [] : all);
      for (const e of [...this._selected]) if (!all.includes(e)) this._selected.delete(e);
      return this._schedules().filter((s) => this._selected.has(s.attributes.cover_entity));
    }

    _render(force) {
      const t = txt(this._hass);
      if (!this._root) {
        this.shadowRoot.innerHTML = `<style>${PRISM_CSS}
          .covers { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; }
          .cv { text-align: left; align-items: flex-start; padding: 8px 10px; min-height: 48px; }
          .cv .n { font-size: 0.95rem; color: var(--pz-text); display: flex; gap: 6px; align-items: center; width: 100%; }
          .cv .n span { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
          .cv .s { font-size: 0.82rem; color: var(--pz-muted); font-weight: 500; }
          .cv.sel { background: var(--pz-inset-bg); box-shadow: var(--pz-inset), 0 0 0 1.5px color-mix(in srgb, var(--pz-green) 60%, transparent); }
          .cv.sel .n ha-icon.ck { color: var(--pz-green); }
          .prof { justify-content: space-between; flex-direction: row; padding: 8px 12px; min-height: 44px; font-size: 0.98rem; }
          .prof .c { font-size: 0.82rem; padding: 2px 8px; border-radius: 10px; background: var(--pz-inset-bg); box-shadow: var(--pz-inset); }
          .prof.all { color: #fff; background: linear-gradient(135deg, rgba(56, 189, 248, 0.42), rgba(14, 165, 233, 0.22)); box-shadow: 0 0 14px rgba(56, 189, 248, 0.3); }
          .card.light .prof.all { color: #0c4a6e; }
          .prof.some { box-shadow: var(--pz-raised), inset 4px 0 0 var(--pz-blue-ink); }
          .list { display: grid; gap: 8px; }
          .result { margin-top: 10px; color: var(--pz-blue-ink); font-size: 0.9rem; }
          .grpchips { display: grid; grid-template-columns: repeat(auto-fit, minmax(48px, 1fr)); gap: 6px; flex: 1; }
          .confirm-wrap { position: fixed; inset: 0; z-index: 10000; display: flex; align-items: center; justify-content: center; padding: 16px; background: rgba(0, 0, 0, 0.5); }
          .confirm { width: 100%; max-width: 420px; padding: 16px; border-radius: 22px; color: var(--pz-text); border: 1px solid var(--pz-ring);
            background: linear-gradient(180deg, rgba(255, 255, 255, 0.06), rgba(0, 0, 0, 0.12)), var(--pz-base); box-shadow: 0 24px 50px -12px rgba(0, 0, 0, 0.7); }
          .confirm .sect-title ha-icon { color: var(--pz-amber); filter: none; }
          .icon-box.auto-on { color: var(--pz-blue-ink); background: var(--pz-inset-bg); box-shadow: var(--pz-inset); border-color: color-mix(in srgb, var(--pz-blue) 60%, transparent); }
          .icon-box.auto-on ha-icon { filter: drop-shadow(0 0 6px color-mix(in srgb, var(--pz-blue) 80%, transparent)); }
        </style><div class="card"></div>`;
        this._root = this.shadowRoot.querySelector(".card");
        this._root.addEventListener("click", (e) => this._onClick(e));
        this._root.addEventListener("change", (e) => this._onChange(e));
        this._root.addEventListener("pointerdown", (e) => this._onDown(e));
        this._root.addEventListener("pointerup", () => clearTimeout(this._lp));
        this._root.addEventListener("pointerleave", () => clearTimeout(this._lp));
        this._root.addEventListener("contextmenu", (e) => { if (e.composedPath().some((n) => n.dataset?.prof)) e.preventDefault(); });
      }
      this._root.classList.toggle("light", isLight(this._config.card_style, this._hass));
      applyColors(this._root, this._config, this._hass);
      const focused = this.shadowRoot.activeElement;
      if (!force && focused && ["INPUT", "SELECT"].includes(focused.tagName)) return;

      const scheds = this._schedules();
      const sel = this._sel();
      const hub = findHub(this._hass);
      const presets = hub?.attributes.presets || [];
      const title = this._config.title || t.hub_title;
      // Konfigurationssperre (Benutzerrechte „Wer sieht es“): ohne Berechtigung bleibt die Zentrale zu
      const mayOpen = canSee(this._config, this._hass, "schedule", this.preview);
      if (!mayOpen) this._collapsed = true;
      const header = `
        <div class="header" ${this._config.popup ? "" : mayOpen ? `data-act="collapse" style="cursor:pointer;margin-bottom:${this._collapsed ? 0 : 16}px"` : `style="margin-bottom:0"`}>
          <div class="icon-box ${scheds.some((s) => s.attributes.automation) ? "auto-on" : ""}" title="${scheds.some((s) => s.attributes.automation) ? t.auto_on : t.auto_off}"><ha-icon icon="mdi:window-shutter-cog"></ha-icon></div>
          <div class="info"><div class="title">${esc(title)}</div>
            <div class="subtitle">${fmt(t.selected, { n: sel.length, m: scheds.length })}</div></div>
          <div class="hdr-right">${this._gearOk ? `<div class="mini-btn" data-act="settings" title="${esc(t.settings)}"><ha-icon icon="mdi:cog"></ha-icon></div>` : ""}${this._config.popup ? `<div class="mini-btn" data-act="close-popup" title="${t.close}"><ha-icon icon="mdi:close"></ha-icon></div>` : mayOpen ? `<div class="mini-btn ${this._collapsed ? "" : "rot"}"><ha-icon icon="mdi:chevron-down"></ha-icon></div>` : ""}</div>
        </div>`;
      if (this._collapsed && !this._config.popup) { this._root.innerHTML = header; return; }

      const coverChips = scheds.map((s) => {
        const a = s.attributes;
        const c = this._hass.states[a.cover_entity];
        const on = this._selected.has(a.cover_entity);
        return `<div class="chip cv ${on ? "sel" : ""}" data-act="toggle-cover" data-cover="${esc(a.cover_entity)}">
          <div class="n"><ha-icon class="ck" icon="${on ? "mdi:checkbox-marked-circle" : "mdi:checkbox-blank-circle-outline"}"></ha-icon><span>${esc(this._name(s))}</span>
            ${a.automation ? `<ha-icon icon="mdi:calendar-clock" style="color:var(--pz-blue-ink);--mdc-icon-size:14px"></ha-icon>` : ""}</div>
          <div class="s">${(() => { const n = new Date(); const iso = `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, "0")}-${String(n.getDate()).padStart(2, "0")}`; const f = a.free_days?.[iso]; return f ? `<ha-icon icon="${esc(f.icon || "mdi:calendar-star")}" title="${esc(f.name)}" style="--mdc-icon-size:12px;color:var(--pz-amber);vertical-align:-1px"></ha-icon> ` : ""; })()}${esc(a.active_profile)} · ${coverPos(c)} %</div></div>`;
      }).join("");

      let body = `
        <div class="row" style="margin-top:0"><span class="lab" style="font-weight:600;color:var(--pz-text)">${t.covers}</span><span class="grow"></span>
          <div class="btn" data-act="sel-all" style="padding:0 12px;height:32px">${t.all}</div>
          <div class="btn" data-act="sel-none" style="padding:0 12px;height:32px">${t.none}</div></div>
        <div class="covers">${coverChips}</div>`;

      if (!sel.length) {
        body += `<div class="muted" style="margin-top:12px">${t.nothing_selected}</div>`;
      } else {
        const autoOn = sel.filter((s) => s.attributes.automation).length;
        body += `<div class="sect">
          <div class="sect-title"><ha-icon icon="mdi:calendar-clock"></ha-icon>${t.automation}<span class="sub">${fmt(t.auto_count, { n: autoOn, m: sel.length })}</span></div>
          <div class="controls" style="grid-template-columns:1fr 1fr">
            <div class="btn ${autoOn === sel.length ? "active" : ""}" data-act="auto" data-on="1">${t.on}</div>
            <div class="btn ${autoOn === 0 ? "active" : ""}" data-act="auto" data-on="0">${t.off}</div></div></div>`;

        if (this._config.show_controls) {
          body += `<div class="sect"><div class="sect-title"><ha-icon icon="mdi:arrow-up-down"></ha-icon>${t.move}</div>
            <div class="controls">
              <div class="btn" data-act="cover" data-svc="open_cover"><ha-icon icon="mdi:arrow-up"></ha-icon></div>
              <div class="btn" data-act="cover" data-svc="stop_cover"><ha-icon icon="mdi:pause"></ha-icon></div>
              <div class="btn" data-act="cover" data-svc="close_cover"><ha-icon icon="mdi:arrow-down"></ha-icon></div></div>
            ${presets.length ? `<div class="chip-row" style="margin-top:10px">${presets.map((p) => `
              <div class="chip" data-act="preset" data-pos="${p.position}">${p.icon ? `<ha-icon icon="${esc(p.icon)}"></ha-icon>` : ""}<span>${esc(p.name || `${p.position} %`)}</span></div>`).join("")}</div>` : ""}
            </div>`;
        }

        if (this._config.show_profiles) {
          const counts = new Map();
          sel.forEach((s) => Object.keys(s.attributes.profiles).forEach((n) => counts.set(n, (counts.get(n) || 0) + 1)));
          const rows = [...counts.entries()].map(([n, cnt]) => {
            // hervorgehoben = als festes Profil gewählt (bei „Kalenderbasiert“ nicht)
            const activeIn = sel.filter((s) => !s.attributes.calendar_mode && s.attributes.base_profile === n).length;
            const per = sel.map((s) => s.attributes.profiles[n]?.period).find(Boolean);
            const cls = activeIn === sel.length ? "all" : activeIn ? "some" : "";
            let row = `<div class="chip prof ${cls}" data-prof="${esc(n)}" data-act="prof">
              <span><ha-icon icon="${per ? "mdi:calendar-range" : "mdi:calendar-star"}" style="--mdc-icon-size:16px;vertical-align:-3px"></ha-icon>
              ${esc(n)}${per ? ` <span class="muted">${per.start.slice(8, 10)}.${per.start.slice(5, 7)}. – ${per.end.slice(8, 10)}.${per.end.slice(5, 7)}.</span>` : ""}</span>
              <span class="c">${cnt}/${sel.length}</span></div>`;
            if (this._menu === n) {
              if (this._menuForm === "period") {
                row += `<div class="inline-form"><input type="date" data-form="start" value="${esc(per?.start || "")}"><span class="muted">–</span>
                  <input type="date" data-form="end" value="${esc(per?.end || "")}">
                  <div class="btn primary" data-act="m-period-ok" style="padding:0 12px">${t.ok}</div>
                  ${per ? `<div class="btn" data-act="m-period-remove" style="padding:0 12px">${t.remove_period}</div>` : ""}
                  <div class="btn" data-act="m-close" style="padding:0 12px">${t.cancel}</div></div>`;
              } else if (this._menuForm === "rename") {
                row += `<div class="inline-form"><input type="text" data-form="name" value="${esc(n)}">
                  <div class="btn primary" data-act="m-rename-ok" style="padding:0 12px">${t.ok}</div>
                  <div class="btn" data-act="m-close" style="padding:0 12px">${t.cancel}</div></div>`;
              } else {
                row += `<div class="inline-form">
                  <div class="btn" data-act="m-period" style="padding:0 12px"><ha-icon icon="mdi:calendar-range"></ha-icon>${t.period}</div>
                  <div class="btn" data-act="m-rename" style="padding:0 12px"><ha-icon icon="mdi:pencil"></ha-icon>${t.rename}</div>
                  <div class="btn" data-act="m-delete" style="padding:0 12px"><ha-icon icon="mdi:delete-outline"></ha-icon>${t.delete}</div>
                  <div class="btn" data-act="m-close" style="padding:0 12px">${t.cancel}</div></div>`;
              }
            }
            return row;
          }).join("");
          body += `<div class="sect"><div class="sect-title"><ha-icon icon="mdi:calendar-star"></ha-icon>${t.profiles}</div>
            <div class="list">${(() => { const on = sel.filter((s) => s.attributes.calendar_mode).length; return `<div class="chip prof ${on === sel.length ? "all" : on ? "some" : ""}" data-act="prof-cal"><span><ha-icon icon="mdi:calendar-sync" style="--mdc-icon-size:16px;vertical-align:-3px"></ha-icon> ${t.calendar_based}</span><span class="c">${on}/${sel.length}</span></div>`; })()}${rows}
              ${this._menu === "__new__"
                ? `<div class="inline-form"><input type="text" data-form="name" placeholder="${t.name}">
                    <div class="btn primary" data-act="m-new-ok" style="padding:0 12px">${t.ok}</div>
                    <div class="btn" data-act="m-close" style="padding:0 12px">${t.cancel}</div></div>`
                : `<div class="chip prof" data-act="m-new" style="border-style:dashed;justify-content:flex-start;gap:8px"><ha-icon icon="mdi:plus"></ha-icon>${t.new_in_selected}</div>`}
            </div><div class="muted" style="margin-top:6px">${t.tap_hint}</div></div>`;
        }

        if (this._config.show_mode) {
          const firstMode = sel[0].attributes.profiles[sel[0].attributes.active_profile]?.mode;
          body += `<div class="sect"><div class="sect-title"><ha-icon icon="mdi:calendar-sync"></ha-icon>${t.mode}</div>
            <div class="row"><select data-ctl="mode">${Object.entries(t.modes).map(([k, v]) => `<option value="${k}" ${k === (this._modeSel || firstMode) ? "selected" : ""}>${v}</option>`).join("")}</select>
            <div class="btn" data-act="mode-apply" style="padding:0 14px;height:36px">${t.apply}</div></div></div>`;
        }

        if (this._config.show_week) {
          const opts = [];
          scheds.forEach((s) => Object.keys(s.attributes.profiles).forEach((n) => opts.push([`${s.attributes.cover_entity}|${n}`, `${this._name(s)} · ${n}${n === s.attributes.active_profile ? ` (${t.active})` : ""}`])));
          scheds.forEach((s) => opts.push([`${s.attributes.cover_entity}|*`, `${this._name(s)} · ${t.all_profiles}`]));
          if (!opts.find((o) => o[0] === this._planOf)) {
            const s0 = sel[0].attributes;
            this._planOf = `${s0.cover_entity}|${s0.active_profile}`;
          }
          const [pc, pn] = this._planOf.split("|");
          const ps = scheds.find((s) => s.attributes.cover_entity === pc);
          const prof = ps?.attributes.profiles[pn === "*" ? ps.attributes.active_profile : pn];
          const targets = new Set();
          sel.forEach((s) => Object.keys(s.attributes.profiles).forEach((n) => targets.add(n)));
          body += `<div class="sect"><div class="sect-title"><ha-icon icon="mdi:calendar-week"></ha-icon>${t.week_plan}
              <span class="sub">${prof ? t.modes[prof.mode] : ""}</span></div>
            <div class="row"><span class="lab">${t.plan_of}</span><select data-ctl="planof">${opts.map(([v, l]) => `<option value="${esc(v)}" ${v === this._planOf ? "selected" : ""}>${esc(l)}</option>`).join("")}</select></div>
            ${prof ? weekHtml(weekFromProfile(prof, this._hass), t) : ""}
            <div class="row"><span class="lab">${t.to}</span><select data-ctl="copyto">
              <option value="__active__" ${this._copyTo === "__active__" ? "selected" : ""}>${t.active_profile}</option>
              ${[...targets].map((n) => `<option value="${esc(n)}" ${this._copyTo === n ? "selected" : ""}>${esc(n)}</option>`).join("")}
              <option value="__new__" ${this._copyTo === "__new__" ? "selected" : ""}>${t.new_profile_dots}</option></select></div>
            ${this._copyTo === "__new__" ? `<div class="row"><span class="lab">${t.name}</span><input type="text" data-ctl="copyname" class="grow"></div>` : ""}
            <div class="actions"><div class="btn primary" data-act="copy"><ha-icon icon="mdi:content-copy"></ha-icon>${t.copy}</div></div></div>`;
        }

        if (this._config.show_times) {
          const mode = this._modeSel || sel[0].attributes.profiles[sel[0].attributes.active_profile]?.mode || "weekdays_weekend";
          const groups = GROUPS[mode];
          if (!this._slotGroups || !this._slotGroups.every((g) => groups.includes(g))) this._slotGroups = [groups[0]];
          const src = sel[0].attributes.profiles[sel[0].attributes.active_profile]?.times?.[this._slotGroups[0]] || { open: "07:00", close: "20:00" };
          body += `<div class="sect"><div class="sect-title"><ha-icon icon="mdi:clock-edit-outline"></ha-icon>${t.set_slot}<span class="sub">${t.modes[mode]}</span></div>
            <div class="grpchips">${groups.map((g) => `<div class="chip ${this._slotGroups.includes(g) ? "active" : ""}" data-act="grp" data-g="${g}"><span>${mode === "custom" ? t.days_short[Number(g.slice(1))] : t.groups[g]}</span></div>`).join("")}</div>
            ${["open", "close"].map((k) => {
              // gespeicherter Auslöser der gewählten Tage (erste ausgewählte Jalousie), bis man ihn ändert
              const prof = sel[0].attributes.profiles[sel[0].attributes.active_profile] || {};
              const anyLux = sel.some((s) => s.attributes.lux_sensor);
              const opts = ["time", "sun", ...(anyLux ? ["lux"] : [])];
              const trig = this._slotTrig?.[k] ?? (src[`${k}_trigger`] || "time");
              const off = this._slotOff?.[k] ?? (prof[`${k}_offset`] ?? 0);
              const field = trig === "time"
                ? `<input type="time" data-ctl="t-${k}" value="${esc(src[k])}" style="flex:1">`
                : trig === "sun"
                  ? `<div class="stepper" data-hubstep="${k}"><div class="s" data-act="hub-off" data-k="${k}" data-dir="-1"><ha-icon icon="mdi:minus"></ha-icon></div>
                      <div class="v">${fmtOff(off)}</div>
                      <div class="s" data-act="hub-off" data-k="${k}" data-dir="1"><ha-icon icon="mdi:plus"></ha-icon></div></div>
                     <span class="muted">${k === "open" ? t.trig_open_sun : t.trig_close_sun}</span>`
                  : `<span class="muted">${t.lux_hub_hint}</span>`;
              return `<div class="row"><span class="lab">${k === "open" ? t.col_open_time : t.col_close_time}</span>
                <select data-ctl="t-${k}-trig" style="flex:0 1 140px">${opts.map((o) => `<option value="${o}" ${o === trig ? "selected" : ""}>${t["trig_" + o]}</option>`).join("")}</select>
                ${field}</div>`;
            }).join("")}
            <div class="actions"><div class="btn primary" data-act="times-set">${t.set}</div></div></div>`;
        }
      }
      if (sel.length) {
        body += `<div class="sect"><div class="sect-title"><ha-icon icon="mdi:content-save-cog-outline"></ha-icon>${t.backup}</div>
          <div class="controls" style="grid-template-columns:1fr 1fr">
            <div class="btn" data-act="export"><ha-icon icon="mdi:download"></ha-icon>${t.export}</div>
            <div class="btn" data-act="import"><ha-icon icon="mdi:upload"></ha-icon>${t.import}</div></div>
          <input type="file" accept="application/json,.json" data-ctl="import-file" style="display:none">
          <div class="muted" style="margin-top:6px">${t.backup_hint}</div></div>`;
      }
      if (this._confirm) {
        body += `<div class="confirm-wrap"><div class="confirm"><div class="sect-title"><ha-icon icon="mdi:alert-outline"></ha-icon>${t.confirm_title}</div>
          <div style="white-space:pre-line;font-size:0.85rem;margin:6px 0 12px">${esc(this._confirm.text)}</div>
          <div class="controls" style="grid-template-columns:1fr 1fr"><div class="btn" data-act="confirm-cancel">${t.cancel}</div>
          <div class="btn primary" data-act="confirm-ok">${this._confirm.ok || t.overwrite}</div></div></div></div>`;
      }
      if (this._result) body += `<div class="result">${esc(this._result)}</div>`;
      this._root.innerHTML = header + body;
    }

    _ids() { return this._sel().map((s) => s.attributes.cover_entity); }

    _onDown(e) {
      const el = e.composedPath().find((n) => n.dataset?.prof);
      if (!el) return;
      clearTimeout(this._lp);
      this._lpFired = false;
      this._lp = setTimeout(() => { this._lpFired = true; this._menu = el.dataset.prof; this._menuForm = null; this._render(true); }, 550);
    }

    async _report(promiseList, label) {
      try {
        const res = await promiseList;
        const skipped = (res?.skipped || []).map((e) => cleanName(this._hass.states[e]?.attributes.friendly_name || e));
        const done = (res?.done || []).length;
        const t = txt(this._hass);
        this._result = `${label}: ${done}${skipped.length ? ` · ${t.result_skipped}: ${skipped.join(", ")}` : ""}`;
      } catch (err) {
        this._result = err?.message || String(err);
      }
      this._render(true);
    }

    _onClick(e) {
      const el = e.composedPath().find((n) => n.dataset?.act);
      if (!el) return;
      const t = txt(this._hass);
      const act = el.dataset.act;
      const ids = this._ids();
      const q = (sel) => this._root.querySelector(sel)?.value?.trim();
      switch (act) {
        case "collapse":
          if (!canSee(this._config, this._hass, "schedule", this.preview)) break;
          this._collapsed = !this._collapsed; this._render(true); break;
        case "close-popup": this.dispatchEvent(new CustomEvent("ccs-close-popup", { bubbles: true, composed: true })); break;
        case "settings": openSettings(this._hass, "hub", this._config.title || t.hub_title); break;
        case "toggle-cover": {
          const c = el.dataset.cover;
          this._selected.has(c) ? this._selected.delete(c) : this._selected.add(c);
          this._render(true); break;
        }
        case "sel-all": this._selected = new Set(this._schedules().map((s) => s.attributes.cover_entity)); this._render(true); break;
        case "sel-none": this._selected = new Set(); this._render(true); break;
        case "auto": this._hass.callService(DOMAIN, "set_automation", { entity_id: ids, enabled: el.dataset.on === "1" }); break;
        case "cover": this._hass.callService("cover", el.dataset.svc, { entity_id: ids }); break;
        case "preset": {
          const pos = Number(el.dataset.pos);
          ids.forEach((id) => {
            const f = Number(this._hass.states[id]?.attributes.supported_features || 0);
            if (f & 4) this._hass.callService("cover", "set_cover_position", { entity_id: id, position: pos });
            else this._hass.callService("cover", pos >= 50 ? "open_cover" : "close_cover", { entity_id: id });
          });
          break;
        }
        case "prof-cal":
          this._report(callWithResponse(this._hass, "set_profile", { entity_id: ids, profile: "__calendar__" }), t.calendar_based);
          break;
        case "prof":
          if (this._lpFired) { this._lpFired = false; break; }
          this._report(callWithResponse(this._hass, "set_profile", { entity_id: ids, profile: el.dataset.prof }), el.dataset.prof);
          break;
        case "m-close": this._menu = null; this._menuForm = null; this._render(true); break;
        case "m-period": this._menuForm = "period"; this._render(true); break;
        case "m-rename": this._menuForm = "rename"; this._render(true); break;
        case "m-new": this._menu = "__new__"; this._render(true); setTimeout(() => this._root.querySelector('[data-form="name"]')?.focus(), 30); break;
        case "m-period-ok": {
          const start = q('[data-form="start"]'), end = q('[data-form="end"]');
          if (start && end) this._report(callWithResponse(this._hass, "set_period", { entity_id: ids, profile: this._menu, start, end }), `${this._menu} · ${t.period}`);
          this._menu = null; this._menuForm = null; break;
        }
        case "m-period-remove":
          this._report(callWithResponse(this._hass, "set_period", { entity_id: ids, profile: this._menu }), `${this._menu} · ${t.remove_period}`);
          this._menu = null; this._menuForm = null; break;
        case "m-rename-ok": {
          const name = q('[data-form="name"]');
          if (name && name !== this._menu) this._report(callWithResponse(this._hass, "rename_profile", { entity_id: ids, name: this._menu, new_name: name }), `${this._menu} → ${name}`);
          this._menu = null; this._menuForm = null; break;
        }
        case "m-delete": {
          const name = this._menu;
          if (confirm(fmt(t.del_confirm, { p: name }))) this._report(callWithResponse(this._hass, "delete_profile", { entity_id: ids, name }), `${name} · ${t.delete}`);
          this._menu = null; this._menuForm = null; this._render(true); break;
        }
        case "m-new-ok": {
          const name = q('[data-form="name"]');
          if (name) this._hass.callService(DOMAIN, "create_profile", { entity_id: ids, name }).then(() => { this._result = `${t.new_profile}: ${name}`; this._render(true); });
          this._menu = null; break;
        }
        case "mode-apply": {
          const mode = q('[data-ctl="mode"]');
          this._ask(fmt(t.confirm_mode, { n: ids.length, m: t.modes[mode], list: this._names(ids) }), () =>
            this._hass.callService(DOMAIN, "set_mode", { entity_id: ids, mode }).then(() => { this._result = `${t.mode}: ${t.modes[mode]}`; this._render(true); }));
          break;
        }
        case "copy": {
          const [src, srcProfile] = this._planOf.split("|");
          let target = this._copyTo === "__active__" ? undefined : this._copyTo;
          if (this._copyTo === "__new__") { target = q('[data-ctl="copyname"]'); if (!target) break; }
          const srcSched = this._schedules().find((s) => s.attributes.cover_entity === src);
          const others = ids.filter((id) => id !== src);
          if (!srcSched || !others.length) break;
          // alle Profile: jedes Profil der Vorlage in das gleichnamige Profil der Auswahl
          const profiles = srcProfile === "*" ? Object.keys(srcSched.attributes.profiles) : [srcProfile];
          const what = srcProfile === "*" ? t.all_profiles : `„${srcProfile}“${target ? ` → „${target}“` : ""}`;
          this._ask(fmt(t.confirm_copy, { src: this._name(srcSched), what, n: others.length, list: this._names(others) }), async () => {
            let done = 0;
            for (const p of profiles) {
              const data = { entity_id: others, source: src, source_profile: p };
              const tp = srcProfile === "*" ? p : target;
              if (tp) data.target_profile = tp;
              const res = await callWithResponse(this._hass, "copy_plan", data);
              done = Math.max(done, (res?.done || []).length);
            }
            this._result = `${t.copy}: ${what} → ${done}`;
            this._render(true);
          });
          break;
        }
        case "export": this._export(); break;
        case "import": this._root.querySelector('[data-ctl="import-file"]')?.click(); break;
        case "confirm-cancel": this._confirm = null; this._render(true); break;
        case "confirm-ok": {
          const run = this._confirm?.run;
          this._confirm = null;
          this._render(true);
          if (run) Promise.resolve(run()).catch((err) => { this._result = err?.message || String(err); this._render(true); });
          break;
        }
        case "hub-off": {
          const k = el.dataset.k;
          const prof = this._sel()[0]?.attributes.profiles[this._sel()[0]?.attributes.active_profile] || {};
          const cur = this._slotOff?.[k] ?? (prof[`${k}_offset`] ?? 0);
          this._slotOff = { ...(this._slotOff || {}), [k]: offStep(cur, Number(el.dataset.dir)) };
          this._render(true); break;
        }
        case "grp": {
          this._slotTrig = null;
          const g = el.dataset.g;
          if (this._slotGroups.includes(g)) { if (this._slotGroups.length > 1) this._slotGroups = this._slotGroups.filter((x) => x !== g); }
          else this._slotGroups.push(g);
          this._render(true); break;
        }
        case "times-set": {
          const ot = q('[data-ctl="t-open-trig"]') || "time", ct = q('[data-ctl="t-close-trig"]') || "time";
          const open = q('[data-ctl="t-open"]'), close = q('[data-ctl="t-close"]');
          const data = { entity_id: ids, groups: this._slotGroups, open_trigger: ot, close_trigger: ct };
          if (open) data.open = open;
          if (close) data.close = close;
          const prof = this._sel()[0]?.attributes.profiles[this._sel()[0]?.attributes.active_profile] || {};
          const offOf = (k) => this._slotOff?.[k] ?? (prof[`${k}_offset`] ?? 0);
          if (ot === "sun") data.open_offset = offOf("open");
          if (ct === "sun") data.close_offset = offOf("close");
          const lbl = (k, trig, time) => (trig === "sun" ? `${t.trig_sun} ${fmtOff(offOf(k))}` : trig === "lux" ? t.trig_lux : time);
          this._ask(fmt(t.confirm_times, { n: ids.length, list: this._names(ids) }), () => this._hass.callService(DOMAIN, "set_times", data)
            .then(() => {
              this._result = `${t.set_slot}: ${lbl("open", ot, open)} – ${lbl("close", ct, close)}`;
              // danach wieder den gespeicherten Stand anzeigen
              this._slotTrig = null; this._slotOff = null;
              this._render(true);
            }));
          break;
        }
        default: break;
      }
      if (act.startsWith("m-") && !["m-close", "m-period", "m-rename", "m-new"].includes(act)) this._render(true);
    }

    /** Rückfrage wie bei der ezaiot-Karte: erst nach „Überschreiben“ wird ausgeführt. */
    _ask(text, run, ok) {
      this._confirm = { text, run, ok };
      this._render(true);
    }

    _names(ids) {
      return ids.map((id) => `• ${cleanName(this._hass.states[id]?.attributes.friendly_name || id)}`).join("\n");
    }

    /** Profile der ausgewählten Jalousien als JSON-Datei herunterladen. */
    _export() {
      const covers = {};
      this._sel().forEach((s) => {
        const a = s.attributes;
        covers[a.cover_entity] = { name: this._name(s), base_profile: a.base_profile, profiles: a.profiles };
      });
      const blob = new Blob([JSON.stringify({ format: "cover_control_schedule", version: VERSION, exported: new Date().toISOString(), covers }, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `jalousie-profile-${new Date().toISOString().slice(0, 10)}.json`;
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 2000);
      this._result = `${txt(this._hass).export}: ${Object.keys(covers).length}`;
      this._render(true);
    }

    /** Sicherung einlesen: nur ausgewählte Jalousien, die in der Datei stehen; vorher Rückfrage. */
    async _import(file) {
      const t = txt(this._hass);
      let data;
      try { data = JSON.parse(await file.text()); } catch (e) { this._result = t.import_error; this._render(true); return; }
      if (data?.format !== "cover_control_schedule" || typeof data.covers !== "object") { this._result = t.import_error; this._render(true); return; }
      const targets = this._sel().map((s) => s.attributes.cover_entity).filter((id) => data.covers[id]);
      if (!targets.length) { this._result = t.import_none; this._render(true); return; }
      this._ask(fmt(t.confirm_import, { n: targets.length, list: this._names(targets) }), async () => {
        for (const id of targets) {
          const entry = data.covers[id];
          const have = this._schedules().find((s) => s.attributes.cover_entity === id)?.attributes.profiles || {};
          for (const [name, prof] of Object.entries(entry.profiles || {})) {
            if (!have[name]) await this._hass.callService(DOMAIN, "create_profile", { entity_id: [id], name });
            await this._hass.callService(DOMAIN, "save_profile", { entity_id: [id], profile: name, data: prof });
          }
          if (entry.base_profile) await this._hass.callService(DOMAIN, "set_profile", { entity_id: [id], profile: entry.base_profile });
        }
        this._result = `${t.import}: ${targets.length}`;
        this._render(true);
      });
    }

    _onChange(e) {
      const el = e.composedPath()[0];
      const ctl = el?.dataset?.ctl;
      if (ctl === "import-file" && el.files?.[0]) { this._import(el.files[0]); el.value = ""; return; }
      if (ctl === "planof") { this._planOf = el.value; this._render(true); }
      else if (ctl === "copyto") { this._copyTo = el.value; this._render(true); }
      else if (ctl === "mode") { this._modeSel = el.value; this._slotGroups = null; this._render(true); }
      else if (ctl === "t-open-trig" || ctl === "t-close-trig") {
        const k = ctl === "t-open-trig" ? "open" : "close";
        this._slotTrig = { ...(this._slotTrig || {}), [k]: el.value };
        this._render(true);
      }
    }
  }

  // ================================================================== Karte: Jalousien-Gruppe (nur Steuern)
  class CoverControlGroupCard extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._dragging = false;
    }

    static getStubConfig(hass) {
      const covers = Object.keys(hass?.states || {}).filter((e) => e.startsWith("cover.")).slice(0, 4);
      return { entities: covers };
    }

    static getConfigForm() {
      return {
        schema: [
          { name: "title", selector: { text: {} } },
          { name: "entities", required: true, selector: { entity: { domain: "cover", multiple: true, reorder: true } } },
          { name: "icon", selector: { icon: {} } },
          STYLE_FIELD,
          ...COLOR_FIELDS,
          {
            type: "grid", name: "", schema: [
              { name: "show_bar", selector: { boolean: {} } },
              { name: "bar_open", selector: { boolean: {} } },
              { name: "show_presets", selector: { boolean: {} } },
              { name: "hide_slider", selector: { boolean: {} } },
            ],
          },
        ],
        computeLabel: (s) => ({
          title: "Titel (optional)", entities: "Jalousien (Reihenfolge = Anzeige in der Leiste)", icon: "Icon", card_style: "Design",
          color_mode: "Farben", icon_color: "Eigene Farbe Symbole", text_color: "Eigene Farbe Text",
          show_bar: "Übersicht der Jalousien (ausklappbar)", bar_open: "Übersicht beim ersten Laden aufgeklappt", show_presets: "Positions-Taster anzeigen", hide_slider: "Positionslinie ausblenden",
        }[s.name]),
      };
    }

    setConfig(config) {
      if (!Array.isArray(config?.entities) || !config.entities.length) throw new Error("entities fehlt / missing");
      this._config = { show_bar: true, bar_open: false, show_presets: true, hide_slider: false, ...config };
      this._config.entities = this._config.entities.map((e) => (typeof e === "string" ? e : e.entity)).filter(Boolean);
      this._built = false;
      // auf-/zugeklappt merkt sich jedes Gerät; ohne gespeicherten Wert gilt „bar_open“
      let stored = null;
      try { stored = localStorage.getItem(this._barKey()); } catch (e) { /* ohne Speicher */ }
      this._barOpen = stored === null ? !!this._config.bar_open : stored === "1";
      if (this._hass) { this._build(); this._update(); }
    }

    set hass(hass) {
      this._hass = hass;
      if (!this._built) this._build();
      const key = this._config.entities.map((e) => { const s = hass.states[e]; return `${s?.state}|${s?.attributes.current_position}`; }).join(",");
      const hub = findHub(hass);
      if (key === this._key && hub === this._hubSt) return;
      this._key = key;
      if (hub !== this._hubSt) { this._hubSt = hub; this._buildPresets(); }
      this._update();
    }

    getCardSize() { return 3; }
    _barKey() { return `ccs-group:${this._config.entities.join(",")}`; }

    _build() {
      this._built = true;
      this.shadowRoot.innerHTML = `<style>${PRISM_CSS}
          .gbar { display: flex; flex-wrap: wrap; justify-content: space-evenly; gap: 10px 6px; padding: 12px 8px 10px;
            margin-bottom: 14px; border-radius: 18px; background: var(--pz-inset-bg); box-shadow: var(--pz-inset); }
          .gi { display: flex; flex-direction: column; align-items: center; gap: 5px; min-width: 60px; max-width: 92px; cursor: pointer; }
          .gi .ring { width: 48px; height: 48px; border-radius: 50%; display: flex; align-items: center; justify-content: center; box-sizing: border-box;
            font-size: 0.82rem; font-weight: 600; color: var(--pz-text); background: var(--pz-surface); box-shadow: var(--pz-raised);
            border: 1.5px solid transparent; transition: box-shadow .2s, color .2s, border-color .2s; }
          .gi.open .ring { color: var(--pz-blue-ink); background: var(--pz-inset-bg); box-shadow: var(--pz-inset);
            border-color: color-mix(in srgb, var(--pz-blue) 60%, transparent); text-shadow: 0 0 6px color-mix(in srgb, var(--pz-blue) 70%, transparent); }
          .gi.moving .ring { animation: ccs-pulse 1.2s ease-in-out infinite; }
          @keyframes ccs-pulse { 50% { box-shadow: var(--pz-raised), 0 0 0 3px color-mix(in srgb, var(--pz-blue) 35%, transparent); } }
          .gi .nm { font-size: 12.5px; color: var(--pz-muted); text-align: center; line-height: 1.2; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        </style>
        <div class="card">
          <div class="header ghead">
            <div class="icon-box" data-act="toggle-bar"><ha-icon icon="mdi:window-shutter-settings"></ha-icon></div>
            <div class="info" data-act="toggle-bar"><div class="title gtitle"></div><div class="subtitle gsub"></div></div>
            <div class="hdr-right"><div class="mini-btn gbar-btn" data-act="toggle-bar"><ha-icon icon="mdi:chevron-down"></ha-icon></div></div>
          </div>
          <div class="gbar"></div>
          <div class="slider-track"><div class="slider-fill"></div></div>
          <div class="controls">
            <div class="btn" data-act="open_cover"><ha-icon icon="mdi:arrow-up"></ha-icon></div>
            <div class="btn" data-act="stop_cover"><ha-icon icon="mdi:pause"></ha-icon></div>
            <div class="btn" data-act="close_cover"><ha-icon icon="mdi:arrow-down"></ha-icon></div>
          </div>
          <div class="bar"><div class="chip-row"></div></div>
        </div>`;
      const r = this.shadowRoot;
      this._els = {
        card: r.querySelector(".card"), head: r.querySelector(".ghead"), titleText: r.querySelector(".gtitle"), sub: r.querySelector(".gsub"), icon: r.querySelector(".ghead .icon-box ha-icon"), barBtn: r.querySelector(".gbar-btn"), gbar: r.querySelector(".gbar"),
        track: r.querySelector(".slider-track"), fill: r.querySelector(".slider-fill"),
        up: r.querySelector('[data-act="open_cover"]'), down: r.querySelector('[data-act="close_cover"]'),
        bar: r.querySelector(".bar"), chips: r.querySelector(".chip-row"),
      };
      // Leiste: ein Kreis pro Jalousie, in der Reihenfolge der Konfiguration
      this._els.gbar.innerHTML = this._config.entities.map((e) => `
        <div class="gi" data-act="more" data-entity="${esc(e)}"><div class="ring">–</div><div class="nm"></div></div>`).join("");
      r.addEventListener("click", (ev) => {
        const el = ev.composedPath().find((n) => n.dataset?.act);
        if (!el) return;
        const act = el.dataset.act;
        if (act === "toggle-bar") {
          this._barOpen = !this._barOpen;
          try { localStorage.setItem(this._barKey(), this._barOpen ? "1" : "0"); } catch (e) { /* ohne Speicher */ }
          this._update();
        } else if (act === "more") {
          this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: el.dataset.entity } }));
        } else if (["open_cover", "stop_cover", "close_cover"].includes(act)) {
          this._hass.callService("cover", act, { entity_id: this._config.entities });
        } else if (act === "preset") {
          this._setAll(Number(el.dataset.pos));
        }
      });
      const tr = this._els.track;
      tr.addEventListener("pointerdown", (e) => { this._dragging = true; tr.setPointerCapture(e.pointerId); this._els.fill.style.transition = "none"; this._drag(e); });
      tr.addEventListener("pointermove", (e) => this._dragging && this._drag(e));
      const end = () => {
        if (!this._dragging) return;
        this._dragging = false;
        this._els.fill.style.transition = "";
        this._setAll(Math.round(parseFloat(this._els.fill.style.width) || 0));
      };
      tr.addEventListener("pointerup", end);
      tr.addEventListener("pointercancel", end);
      this._buildPresets();
    }

    _drag(e) {
      const rect = this._els.track.getBoundingClientRect();
      this._els.fill.style.width = `${Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width)) * 100}%`;
    }

    _buildPresets() {
      if (!this._els) return;
      const presets = this._config.show_presets === false ? [] : this._hubSt?.attributes.presets || [];
      this._els.chips.innerHTML = presets.map((p) => `
        <div class="chip preset" data-act="preset" data-pos="${p.position}">
          ${p.icon ? `<ha-icon icon="${esc(p.icon)}"></ha-icon>` : ""}<span>${esc(p.name || `${p.position} %`)}</span></div>`).join("");
      this._chipEls = [...this._els.chips.querySelectorAll(".chip")];
    }

    /** Alle Jalousien auf eine Position (ohne Positionssteuerung: offen/zu). */
    _setAll(pos) {
      for (const id of this._config.entities) {
        const f = Number(this._hass.states[id]?.attributes.supported_features || 0);
        if (f & 4) this._hass.callService("cover", "set_cover_position", { entity_id: id, position: pos });
        else this._hass.callService("cover", pos >= 50 ? "open_cover" : "close_cover", { entity_id: id });
      }
    }

    _update() {
      if (!this._els || !this._hass) return;
      const c = this._config;
      this._els.card.classList.toggle("light", isLight(c.card_style, this._hass));
      applyColors(this._els.card, c, this._hass);
      // Kopfzeile: Titel und Pfeil zum Auf-/Zuklappen der Übersicht
      const showBar = c.show_bar !== false;
      this._els.titleText.textContent = c.title || (txt(this._hass).closed === "Geschlossen" ? "Jalousien" : "Covers");
      const gIcon = c.icon || "mdi:window-shutter-settings";
      if (this._els.icon.getAttribute("icon") !== gIcon) this._els.icon.setAttribute("icon", gIcon);
      this._els.barBtn.classList.toggle("hidden", !showBar);
      this._els.barBtn.classList.toggle("rot", this._barOpen);
      this._els.gbar.classList.toggle("hidden", !showBar || !this._barOpen);
      this._els.track.classList.toggle("hidden", !!c.hide_slider);
      const positions = [];
      let opening = false, closing = false;
      this._els.gbar.querySelectorAll(".gi").forEach((el) => {
        const st = this._hass.states[el.dataset.entity];
        const pos = coverPos(st);
        positions.push(pos);
        const moving = st?.state === "opening" || st?.state === "closing";
        opening = opening || st?.state === "opening";
        closing = closing || st?.state === "closing";
        el.querySelector(".ring").textContent = st && st.state !== "unavailable" ? `${pos} %` : "–";
        el.querySelector(".nm").textContent = cleanName(st?.attributes.friendly_name || el.dataset.entity);
        el.title = `${cleanName(st?.attributes.friendly_name || el.dataset.entity)}: ${pos} %`;
        el.classList.toggle("open", pos > 0);
        el.classList.toggle("moving", moving);
      });
      // Balken = Durchschnitt aller Jalousien
      const avg = positions.length ? Math.round(positions.reduce((a, b) => a + b, 0) / positions.length) : 0;
      if (!this._dragging) this._els.fill.style.width = `${avg}%`;
      // Untertitel wie bei der Jalousie-Karte: Anzahl und Zustand
      const n = positions.length;
      const t = txt(this._hass), de = t.closed === "Geschlossen";
      const stateTxt = opening ? t.opening : closing ? t.closing : avg <= 0 ? t.closed : avg >= 100 ? t.open : `${avg}${t.open_pct}`;
      this._els.sub.textContent = `${n} ${de ? (n === 1 ? "Jalousie" : "Jalousien") : (n === 1 ? "cover" : "covers")} · ${stateTxt}`;
      this._els.card.classList.toggle("is-open", avg > 0);
      this._els.up.classList.toggle("active", opening);
      this._els.down.classList.toggle("active", closing);
      this._els.bar.classList.toggle("show", (this._chipEls?.length || 0) > 0);
      let best = null;
      (this._chipEls || []).forEach((el) => { const d = Math.abs(Number(el.dataset.pos) - avg); if (d <= 8 && (!best || d < best.d)) best = { el, d }; });
      (this._chipEls || []).forEach((el) => el.classList.toggle("active", !opening && !closing && best?.el === el));
    }
  }

  // ------------------------------------------------------------ Karten-Editor (alle Karten)
  // Zeigt die Standardfarben im Farbwähler und – bei der Jalousie-Karte – die Benutzerrechte
  // „Zeitplan – Wer sieht es“ nach dem gemeinsamen Standard (schedule_visible_users / _mode).
  // Dienst-Konten (wie in den Glass Cards) gehören nicht in die Benutzerliste
  const SERVICE_NAMES = /^(claude|mqtt|mqtt[-_ ]?user|node[-_ ]?red|esphome|zigbee2mqtt|music assistant|home assistant.*)$/i;
  const DEFAULT_ICON_RGB = [56, 189, 248];
  const DEFAULT_TEXT_RGB = [255, 255, 255];
  class CcsCardEditor extends HTMLElement {
    setConfig(config) { this._config = { ...config }; this._render(); }
    set hass(hass) {
      this._hass = hass;
      if (!this._users && hass?.user?.is_admin && this._card?.PERMS) {
        this._users = [];
        hass.callWS({ type: "config/auth/list" }).then((list) => {
          this._users = list.filter((u) => !u.system_generated && u.is_active !== false && !SERVICE_NAMES.test(u.name || ""))
            .map((u) => ({ value: u.id, label: u.name })).sort((a, b) => a.label.localeCompare(b.label));
          this._render();
        }).catch(() => {});
      }
      if (this._form) this._form.hass = hass; else this._render();
    }
    /** Farben, die gerade gelten (für die Anzeige im Farbwähler). */
    _shownColors() {
      const c = this._config || {};
      const hub = findHub(this._hass)?.attributes || {};
      const global = (c.color_mode || "global") === "global";
      return {
        icon_color: c.icon_color || (global && hub.icon_color) || DEFAULT_ICON_RGB,
        text_color: c.text_color || (global && hub.text_color) || DEFAULT_TEXT_RGB,
      };
    }
    _schema() {
      const base = this._card.getConfigForm();
      const schema = [...base.schema];
      const perm = this._card.PERMS;
      if (perm && this._users?.length) {
        const p = perm.prefix;
        const sel = this._config[`${p}_visible_users`] || [];
        schema.push({ type: "expandable", name: "", flatten: true, title: perm.title, icon: "mdi:account-lock-outline", schema: [
          ...(sel.length ? [{ name: `${p}_visible_mode`, selector: { select: { mode: "dropdown", options: [
            { value: "only", label: "Nur ausgewählte Benutzer" },
            { value: "except", label: "Alle außer ausgewählten Benutzern" },
          ] } } }] : []),
          { name: `${p}_visible_users`, selector: { select: { multiple: true, mode: "list", options: this._users } } },
        ] });
      }
      return { base, schema };
    }
    _render() {
      if (!this._card || !this._config || !this._hass) return;
      const { base, schema } = this._schema();
      const perm = this._card.PERMS;
      const p = perm?.prefix;
      if (!this._form) {
        this._form = document.createElement("ha-form");
        this._form.addEventListener("value-changed", (ev) => this._changed(ev.detail.value));
        this.appendChild(this._form);
      }
      this._form.hass = this._hass;
      this._form.schema = schema;
      this._form.data = { ...this._config, ...this._shownColors() };
      this._form.computeLabel = (s) => ({
        [`${p}_visible_mode`]: "Wer sieht es", [`${p}_visible_users`]: "Benutzer",
      }[s.name] || base.computeLabel(s));
      this._form.computeHelper = (s) => {
        if (s.name === `${p}_visible_users`) {
          const n = (this._config[`${p}_visible_users`] || []).length, all = this._users?.length || 0;
          const mode = this._config[`${p}_visible_mode`] || "only";
          const seen = !n ? all : mode === "except" ? all - n : n;
          return `Sichtbar für ${seen} von ${all} Benutzern. Keine Auswahl = alle Benutzer.`;
        }
        if (s.name === "color_mode") return "Ein Farbwähler zeigt die Farbe, die gerade gilt. Wer eine Farbe ändert, stellt auf „Eigene Farben“.";
        return undefined;
      };
    }
    _changed(value) {
      const cfg = { ...value };
      const shown = this._shownColors();
      const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
      // Farbwähler geändert: eigene Farben; unverändert angezeigte Standardfarben nicht speichern
      const picked = ["icon_color", "text_color"].some((k) => cfg[k] && !same(cfg[k], shown[k]));
      if (picked) { cfg.color_mode = "custom"; for (const k of ["icon_color", "text_color"]) cfg[k] = cfg[k] || shown[k]; }
      else for (const k of ["icon_color", "text_color"]) if (!this._config[k]) delete cfg[k];
      if (cfg.color_mode && cfg.color_mode !== "custom") { delete cfg.icon_color; delete cfg.text_color; }
      const p = this._card.PERMS?.prefix;
      if (p) {
        if (!(cfg[`${p}_visible_users`] || []).length) { delete cfg[`${p}_visible_users`]; delete cfg[`${p}_visible_mode`]; }
        else if (!cfg[`${p}_visible_mode`]) cfg[`${p}_visible_mode`] = "only";
      }
      this._config = cfg;
      this._render();
      this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: cfg }, bubbles: true, composed: true }));
    }
  }
  if (!customElements.get("cover-control-card-editor")) customElements.define("cover-control-card-editor", CcsCardEditor);
  const ccsEditor = (card) => { const el = document.createElement("cover-control-card-editor"); el._card = card; return el; };
  CoverControlScheduleCard.PERMS = { prefix: "schedule", title: "Zeitplan – Wer sieht es (Aufklappen)" };
  CoverControlScheduleHubCard.PERMS = { prefix: "schedule", title: "Zentrale – Wer sieht es (Aufklappen)" };
  CoverControlScheduleCard.getConfigElement = () => ccsEditor(CoverControlScheduleCard);
  CoverControlScheduleHubCard.getConfigElement = () => ccsEditor(CoverControlScheduleHubCard);
  CoverControlGroupCard.getConfigElement = () => ccsEditor(CoverControlGroupCard);

  if (!customElements.get("cover-control-schedule-card")) customElements.define("cover-control-schedule-card", CoverControlScheduleCard);
  if (!customElements.get("cover-control-schedule-hub-card")) customElements.define("cover-control-schedule-hub-card", CoverControlScheduleHubCard);
  if (!customElements.get("cover-control-group-card")) customElements.define("cover-control-group-card", CoverControlGroupCard);
  window.customCards = window.customCards || [];
  window.customCards.push(
    { type: "cover-control-schedule-card", name: "Cover Control & Schedule", preview: true,
      description: "Jalousie mit Positions-Tastern, Automatik und Zeitplan" },
    { type: "cover-control-schedule-hub-card", name: "Cover Control & Schedule – Zentrale", preview: false,
      description: "Mehrere Jalousien auf einmal: Automatik, Profile, Wochenplan, Zeiten" },
    { type: "cover-control-group-card", name: "Cover Control – Jalousien-Gruppe", preview: true,
      description: "Mehrere Jalousien gemeinsam fahren: Leiste mit Prozent je Jalousie, Durchschnitts-Balken, Auf/Stop/Ab und Positions-Taster" },
  );
  console.info(`%c COVER-CONTROL-SCHEDULE %c ${VERSION} `, "background:#3b82f6;color:#fff;border-radius:3px 0 0 3px", "background:#1e2024;color:#93c5fd;border-radius:0 3px 3px 0");
})();
