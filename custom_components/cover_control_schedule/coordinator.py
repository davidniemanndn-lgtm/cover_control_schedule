"""Zeitplan einer Jalousie: Profile, Auslöser (Uhrzeit, Sonne, Helligkeit), Kontakte."""
from __future__ import annotations

import asyncio
import copy
from datetime import date, datetime, time, timedelta
import logging
import math
import re
from typing import Any, Callable, Coroutine

from homeassistant.components.cover import CoverEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    SUN_EVENT_SUNRISE,
    SUN_EVENT_SUNSET,
)
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.sun import get_astral_event_date
from homeassistant.util import dt as dt_util

from .const import (
    ALL_GROUPS,
    CONF_OUTAGE_ISSUE,
    CONF_OUTAGE_MINUTES,
    DEFAULT_OUTAGE_MINUTES,
    README_URL,
    CALENDAR_REFRESH_MINUTES,
    CATCH_UP_MINUTES,
    CONF_CONTACT_CLOSE_DELAY,
    CONF_CONTACTS,
    CONF_COVER_ENTITY,
    CONF_LUX_DELAY,
    CONF_CALENDAR_RULES,
    CONF_OWN_CALENDAR_RULES,
    CALENDAR_MODE,
    CONF_FREE_CALENDARS,
    CONF_FREE_DAY_PLAN,
    CONF_INVERT,
    CONF_LOCK_POSITION,
    CONF_SHADE,
    CONF_SHADE_AZIMUTH,
    CONF_SHADE_DELAY,
    CONF_SHADE_ELEV_MAX,
    CONF_SHADE_ELEV_MIN,
    CONF_SHADE_LUX,
    CONF_SHADE_LUX_SENSOR,
    CONF_SHADE_LUX_SUMMER,
    CONF_SHADE_HORIZON,
    CONF_SHADE_POSITION,
    CONF_SHADE_RANGE_LEFT,
    CONF_SHADE_RANGE_RIGHT,
    CONF_SHADE_RETURN,
    DEFAULT_SHADE_AZIMUTH,
    DEFAULT_SHADE_DELAY,
    DEFAULT_SHADE_ELEV_MAX,
    DEFAULT_SHADE_ELEV_MIN,
    DEFAULT_SHADE_LUX,
    DEFAULT_SHADE_POSITION,
    SHADE_TEACH_MAX,
    DEFAULT_SHADE_RANGE,
    DEFAULT_SHADE_RETURN,
    CONF_PROFILE_CALENDAR,
    DEFAULT_FREE_DAY_PLAN,
    CONF_LUX_SENSOR,
    CONF_NAME,
    CONF_OWN_PRESETS,
    CONF_PRESETS,
    CONF_VENT_POSITION,
    DEFAULT_CONTACT_CLOSE_DELAY,
    DEFAULT_LUX_DELAY,
    DEFAULT_PRESETS,
    DEFAULT_PROFILE_NAME,
    DEFAULT_VENT_POSITION,
    DOMAIN,
    GROUPS,
    MODE_CUSTOM,
    MODE_DAILY,
    MODE_MON_SAT_SUN,
    MODE_WEEKDAYS_SAT_SUN,
    MODE_WEEKDAYS_WEEKEND,
    MODES,
    SIGNAL_HUB_UPDATE,
    TRIGGER_LUX,
    TRIGGER_SUN,
    TRIGGER_TIME,
    TRIGGERS,
)

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
_TIME_RE = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)(:[0-5]\d)?$")


# ---------------------------------------------------------------- Hilfsfunktionen
def _hhmm(value: Any, fallback: str) -> str:
    """Uhrzeit als HH:MM (akzeptiert auch HH:MM:SS)."""
    if isinstance(value, time):
        return f"{value.hour:02d}:{value.minute:02d}"
    m = _TIME_RE.match(str(value or "").strip())
    if not m:
        return fallback
    return f"{int(m.group(1)):02d}:{m.group(2)}"


def _to_time(value: str) -> time:
    h, m = value.split(":")[:2]
    return time(int(h), int(m))


def _clamp_int(value: Any, lo: int, hi: int, fallback: int) -> int:
    try:
        return max(lo, min(hi, int(round(float(value)))))
    except (TypeError, ValueError):
        return fallback


def _date_or_none(value: Any) -> str | None:
    if not value:
        return None
    if isinstance(value, date):
        return value.isoformat()
    parsed = dt_util.parse_date(str(value)[:10])
    return parsed.isoformat() if parsed else None


def default_profile() -> dict:
    # Auslöser stehen je Tagesgruppe: Uhrzeit, Sonne oder Helligkeit
    times = {
        g: {"open": "07:00", "close": "20:00", "open_trigger": TRIGGER_TIME, "close_trigger": TRIGGER_TIME}
        for g in ALL_GROUPS
    }
    for g in ("we", "sa", "su", "d5", "d6"):
        times[g]["open"] = "08:30"
    return {
        "mode": MODE_WEEKDAYS_WEEKEND,
        "times": times,
        "open_position": 100,
        "close_position": 0,
        "open_offset": 0,
        "open_earliest": "06:00",
        "open_latest": "09:30",
        "close_offset": 0,
        "close_earliest": "16:00",
        "close_latest": "22:00",
        "open_lux": 300,
        "close_lux": 30,
        "period": None,
    }


def normalize_profile(data: dict | None, base: dict | None = None) -> dict:
    """Prüft und vervollständigt ein Profil (Werte aus der Karte oder aus Diensten)."""
    src = copy.deepcopy(base) if base else default_profile()
    data = data or {}
    out = default_profile()
    merged = {**src, **{k: v for k, v in data.items() if v is not None}}
    out["mode"] = merged.get("mode") if merged.get("mode") in MODES else src.get("mode", MODE_WEEKDAYS_WEEKEND)
    times_in = merged.get("times") or {}
    src_times = src.get("times") or {}
    for g in ALL_GROUPS:
        old = src_times.get(g) or out["times"][g]
        new = times_in.get(g) or {}
        cell = {
            "open": _hhmm(new.get("open"), _hhmm(old.get("open"), out["times"][g]["open"])),
            "close": _hhmm(new.get("close"), _hhmm(old.get("close"), "20:00")),
        }
        for key in ("open_trigger", "close_trigger"):
            # ältere Profile: Auslöser stand für das ganze Profil
            value = new.get(key) or old.get(key) or src.get(key)
            cell[key] = value if value in TRIGGERS else TRIGGER_TIME
        out["times"][g] = cell
    out["open_position"] = _clamp_int(merged.get("open_position"), 0, 100, 100)
    out["close_position"] = _clamp_int(merged.get("close_position"), 0, 100, 0)
    out["open_offset"] = _clamp_int(merged.get("open_offset"), -360, 360, 0)
    out["close_offset"] = _clamp_int(merged.get("close_offset"), -360, 360, 0)
    out["open_earliest"] = _hhmm(merged.get("open_earliest"), "06:00")
    out["open_latest"] = _hhmm(merged.get("open_latest"), "09:30")
    out["close_earliest"] = _hhmm(merged.get("close_earliest"), "16:00")
    out["close_latest"] = _hhmm(merged.get("close_latest"), "22:00")
    out["open_lux"] = _clamp_int(merged.get("open_lux"), 0, 200000, 300)
    out["close_lux"] = _clamp_int(merged.get("close_lux"), 0, 200000, 30)
    period = merged.get("period")
    if isinstance(period, dict) and _date_or_none(period.get("start")) and _date_or_none(period.get("end")):
        start, end = _date_or_none(period["start"]), _date_or_none(period["end"])
        if end < start:
            start, end = end, start
        out["period"] = {"start": start, "end": end}
    else:
        out["period"] = None
    return out


def group_for(mode: str, weekday: int) -> str:
    if mode == MODE_WEEKDAYS_WEEKEND:
        return "wd" if weekday < 5 else "we"
    if mode == MODE_MON_SAT_SUN:
        return "ms" if weekday < 6 else "su"
    if mode == MODE_WEEKDAYS_SAT_SUN:
        return "wd" if weekday < 5 else ("sa" if weekday == 5 else "su")
    if mode == MODE_DAILY:
        return "all"
    return f"d{weekday}"


def normalize_presets(items: Any) -> list[dict]:
    out: list[dict] = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        pos = _clamp_int(item.get("position"), 0, 100, -1)
        if pos < 0:
            continue
        out.append(
            {
                "name": str(item.get("name") or "").strip(),
                "position": pos,
                "icon": str(item.get("icon") or "").strip(),
            }
        )
    return out


def normalize_groups(items: Any) -> list[dict]:
    """Jalousie-Gruppen der Zentrale: Name + Jalousien; Schlüssel aus dem Namen (eindeutig)."""
    out: list[dict] = []
    seen: set[str] = set()
    for item in items or []:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        covers = item.get("covers") or []
        if isinstance(covers, str):
            covers = [covers]
        covers = [c for c in dict.fromkeys(str(c) for c in covers) if c.startswith("cover.")]
        key = re.sub(r"[^a-z0-9]+", "_", name.lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))).strip("_")
        if not name or not key or key in seen:
            continue
        seen.add(key)
        out.append({"name": name, "covers": covers, "key": key})
    return out


def rule_icon(calendar: str, icon: str = "") -> str:
    """Symbol einer Kalender-Regel: eigenes oder nach dem Kalendernamen geraten."""
    if icon:
        return icon
    cal = calendar.lower()
    if "ferien" in cal or "school" in cal:
        return "mdi:school-outline"
    if "urlaub" in cal or "vacation" in cal:
        return "mdi:beach"
    if "deutschland" in cal or "feiertag" in cal or "holiday" in cal:
        return "mdi:party-popper"
    return "mdi:calendar-star"


def normalize_horizon(items: Any) -> list[list[float]]:
    """Horizontlinie prüfen: höchstens 120 Punkte [Richtung 0–360, Höhe 0–90]."""
    out: list[list[float]] = []
    for item in items or []:
        try:
            az, el = float(item[0]), float(item[1])
        except (TypeError, ValueError, IndexError, KeyError):
            continue
        if math.isfinite(az) and math.isfinite(el):
            out.append([round(az % 360, 1), round(min(90.0, max(0.0, el)), 1)])
    return out[:120]


def normalize_rules(items: Any) -> list[dict]:
    """Kalender-Regeln prüfen: {"calendar": "calendar.x", "target": "profile:Name" | "weekday:0..6", "icon": ""}."""
    out: list[dict] = []
    for item in items or []:
        if not isinstance(item, dict):
            continue
        cal = str(item.get("calendar") or "").strip()
        target = str(item.get("target") or "").strip()
        if not cal.startswith("calendar.") or not target:
            continue
        if not target.startswith(("profile:", "weekday:")):
            # frei eingetippter Profilname
            target = f"profile:{target}"
        out.append({"calendar": cal, "target": target, "icon": str(item.get("icon") or "").strip()})
    return out


def hub_options(hass: HomeAssistant) -> dict:
    """Optionen der Zentrale (Positions-Taster, Kalender-Regeln für alle Jalousien)."""
    from .const import CONF_KIND, KIND_HUB  # noqa: PLC0415

    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.data.get(CONF_KIND) == KIND_HUB:
            return dict(entry.options)
    return {}


def hub_presets(hass: HomeAssistant) -> list[dict]:
    return normalize_presets(hub_options(hass).get(CONF_PRESETS, DEFAULT_PRESETS))


# ---------------------------------------------------------------- Koordinator
class CoverScheduleCoordinator:
    """Hält Profile und Zustand einer Jalousie und fährt sie nach Plan."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.name: str = entry.data[CONF_NAME]
        self.cover_entity: str = entry.data[CONF_COVER_ENTITY]
        opts = entry.options
        self.contacts: list[str] = list(opts.get(CONF_CONTACTS) or [])
        self.contact_close_delay = int(opts.get(CONF_CONTACT_CLOSE_DELAY, DEFAULT_CONTACT_CLOSE_DELAY))
        self.vent_position = int(opts.get(CONF_VENT_POSITION, DEFAULT_VENT_POSITION))
        self.lux_sensor: str | None = opts.get(CONF_LUX_SENSOR) or None
        self.lux_delay = int(opts.get(CONF_LUX_DELAY, DEFAULT_LUX_DELAY))
        # Kalender-Regeln (Reihenfolge = Vorrang): jede Jalousie trägt ihre eigenen. Die Zentrale
        # schreibt ihre Regeln beim Speichern in alle Jalousien; hat eine Jalousie noch keine
        # (z. B. neu angelegt), gelten die der Zentrale.
        hub = hub_options(hass)
        if CONF_CALENDAR_RULES in opts:
            self.calendar_rules: list[dict] = normalize_rules(opts.get(CONF_CALENDAR_RULES))
        elif opts.get(CONF_FREE_CALENDARS):
            # ältere Einstellung „freie Tage → Plan von Wochentag“
            plan = int(opts.get(CONF_FREE_DAY_PLAN, DEFAULT_FREE_DAY_PLAN))
            self.calendar_rules = [
                {"calendar": c, "target": f"weekday:{plan}"} for c in opts.get(CONF_FREE_CALENDARS) or []
            ]
        else:
            self.calendar_rules = normalize_rules(hub.get(CONF_CALENDAR_RULES))
        self.profile_calendar: str | None = (
            opts.get(CONF_PROFILE_CALENDAR) if CONF_CALENDAR_RULES in opts else hub.get(CONF_PROFILE_CALENDAR)
        ) or None
        # Tag → (Ziel der Regel, Name des Termins)
        self._free_dates: dict[date, tuple[str, str, str]] = {}
        self._cal_events: list[tuple[datetime, datetime, str]] = []
        self.invert = bool(opts.get(CONF_INVERT, False))
        # Beschattung tagsüber (standardmäßig aus)
        self.shade = bool(opts.get(CONF_SHADE, False))
        self.shade_azimuth = _clamp_int(opts.get(CONF_SHADE_AZIMUTH), 0, 359, DEFAULT_SHADE_AZIMUTH)
        self.shade_left = _clamp_int(opts.get(CONF_SHADE_RANGE_LEFT), 0, 90, DEFAULT_SHADE_RANGE)
        self.shade_right = _clamp_int(opts.get(CONF_SHADE_RANGE_RIGHT), 0, 90, DEFAULT_SHADE_RANGE)
        self.shade_elev_min = _clamp_int(opts.get(CONF_SHADE_ELEV_MIN), 0, 90, DEFAULT_SHADE_ELEV_MIN)
        self.shade_elev_max = max(
            self.shade_elev_min, _clamp_int(opts.get(CONF_SHADE_ELEV_MAX), 0, 90, DEFAULT_SHADE_ELEV_MAX)
        )
        self.shade_lux_sensor: str | None = opts.get(CONF_SHADE_LUX_SENSOR) or None
        self.shade_lux = _clamp_int(opts.get(CONF_SHADE_LUX), 0, 200000, DEFAULT_SHADE_LUX)
        self.shade_lux_summer = _clamp_int(opts.get(CONF_SHADE_LUX_SUMMER), 0, 200000, 0)
        self.shade_delay = _clamp_int(opts.get(CONF_SHADE_DELAY), 0, 7200, DEFAULT_SHADE_DELAY)
        self.shade_return = _clamp_int(opts.get(CONF_SHADE_RETURN), 0, 14400, DEFAULT_SHADE_RETURN)
        self.shade_position = _clamp_int(opts.get(CONF_SHADE_POSITION), 0, 100, DEFAULT_SHADE_POSITION)
        self.shade_horizon: list[list[float]] = normalize_horizon(opts.get(CONF_SHADE_HORIZON))
        lock_pos = opts.get(CONF_LOCK_POSITION)
        self.lock_position: int | None = (
            None if lock_pos in (None, "") else _clamp_int(lock_pos, 0, 100, 0)
        )
        self._shade_since: datetime | None = None
        self._shade_phase = "off"
        self._shade_key: tuple | None = None
        # Ausfall-Meldung: fehlende Option = an
        self.outage_issue = bool(opts.get(CONF_OUTAGE_ISSUE, True))
        self.outage_minutes = max(1, int(opts.get(CONF_OUTAGE_MINUTES, DEFAULT_OUTAGE_MINUTES)))
        self._unavailable_since: datetime | None = None
        self.failed_move: dict | None = None
        self._issue_key: tuple | None = None
        self._store = Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}")
        self.data: dict = {}
        self._listeners: list[Callable[[], None]] = []
        self._unsubs: list[Callable[[], None]] = []
        self._contact_timer: Callable[[], None] | None = None
        # Fahr-Aufgaben, die noch laufen (z. B. auf eine fehlende Jalousie warten)
        self._tasks: set[asyncio.Task] = set()
        self._active = True
        self._lux_ok_since: dict[str, datetime | None] = {"open": None, "close": None}
        self._week_cache: tuple[date, dict] | None = None
        self.last_action: dict | None = None

    # ---------------------------------------------------------- Start/Stopp
    async def async_start(self) -> None:
        stored = await self._store.async_load() or {}
        profiles = {
            str(name): normalize_profile(p)
            for name, p in (stored.get("profiles") or {}).items()
            if str(name).strip()
        }
        if not profiles:
            profiles = {DEFAULT_PROFILE_NAME: default_profile()}
        base = stored.get("base_profile")
        if base not in profiles and base != CALENDAR_MODE:
            base = next(iter(profiles))
        self.data = {
            "automation": bool(stored.get("automation", False)),  # neu: aus, bis man sie einschaltet
            "contact_lock": bool(stored.get("contact_lock", True)),
            "base_profile": base,
            "profiles": profiles,
            "done": stored.get("done") or {},
            "pending_close": bool(stored.get("pending_close", False)),
            # Sperre: Automatik fährt nicht (Taster und Karte schon)
            "lock": bool(stored.get("lock", False)),
            # laufende Beschattung: {"prev": Position davor, "set": Beschattungsposition, "since": …}
            "shade_active": stored.get("shade_active") if self.shade else None,
            # Messpunkte des Assistenten „Sonne scheint herein / ist weg“ (fährt nichts)
            "shade_teach": [p for p in (stored.get("shade_teach") or []) if isinstance(p, dict)][-SHADE_TEACH_MAX:],
        }
        self.last_action = stored.get("last_action")
        if (self.last_action or {}).get("action") == "skipped":
            self.failed_move = self.last_action
        self._unsubs.append(
            async_track_state_change_event(self.hass, [self.cover_entity], self._on_cover_change)
        )

        self._unsubs.append(async_track_time_change(self.hass, self._on_tick, second=3))
        if self.contacts:
            self._unsubs.append(
                async_track_state_change_event(self.hass, self.contacts, self._on_contact_change)
            )
        lux_entities = [e for e in (self.lux_sensor, self.shade_lux_sensor if self.shade else None) if e]
        if lux_entities:
            self._unsubs.append(
                async_track_state_change_event(self.hass, list(dict.fromkeys(lux_entities)), self._on_lux_change)
            )
        # Profile, auf die Kalender-Regeln verweisen (z. B. „Ferien“), bei Bedarf anlegen
        await self.async_ensure_profiles(
            [r["target"].split(":", 1)[1] for r in self.calendar_rules if r["target"].startswith("profile:")]
        )
        if self.calendar_rules or self.profile_calendar:
            await self._async_refresh_calendars()
            self._unsubs.append(
                async_track_time_interval(
                    self.hass, self._async_refresh_calendars, timedelta(minutes=CALENDAR_REFRESH_MINUTES)
                )
            )
        # Beim Start alles Vergangene als erledigt markieren (nichts nachholen)
        self._evaluate(dt_util.now(), startup=True)
        self._check_outage()

    @callback
    def async_stop(self) -> None:
        # nach dem Entladen oder Neuladen darf nichts Wartendes mehr fahren
        self._active = False
        for task in list(self._tasks):
            task.cancel()
        self._tasks.clear()
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self._contact_timer:
            self._contact_timer()
            self._contact_timer = None

    @callback
    def _start_task(self, coro: Coroutine[Any, Any, Any]) -> None:
        """Fahr-Aufgabe als Hintergrund-Task des Eintrags starten."""
        if not self._active:
            coro.close()
            return
        task = self.entry.async_create_background_task(self.hass, coro, f"{DOMAIN}_{self.entry.entry_id}_move")
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    # ---------------------------------------------------------- Kalender
    @staticmethod
    def _to_dt(value: Any) -> tuple[datetime, bool] | None:
        """Termin-Zeit aus calendar.get_events: Datum (ganztägig) oder Datum mit Uhrzeit."""
        text = str(value or "")
        if len(text) == 10:
            d = dt_util.parse_date(text)
            return (datetime.combine(d, time(), tzinfo=dt_util.get_default_time_zone()), True) if d else None
        parsed = dt_util.parse_datetime(text)
        if parsed is None:
            return None
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt_util.get_default_time_zone())
        return dt_util.as_local(parsed), False

    async def _async_refresh_calendars(self, _now: datetime | None = None) -> None:
        """Lädt Termine der nächsten Wochen: Kalender-Regeln (Ferien, Feiertage, Urlaub …) und Profil-Termine."""
        rule_cals = list(dict.fromkeys(r["calendar"] for r in self.calendar_rules))
        entities = list(dict.fromkeys([*rule_cals, *([self.profile_calendar] if self.profile_calendar else [])]))
        if not entities:
            return
        start = datetime.combine(dt_util.now().date() - timedelta(days=7), time(), tzinfo=dt_util.get_default_time_zone())
        end = start + timedelta(days=45)
        try:
            result = await self.hass.services.async_call(
                "calendar",
                "get_events",
                {"entity_id": entities, "start_date_time": start.isoformat(), "end_date_time": end.isoformat()},
                blocking=True,
                return_response=True,
            )
        except Exception as err:  # noqa: BLE001 - Kalender darf den Zeitplan nie stören
            # kurz nach einem Neustart sind Kalender oft noch nicht geladen: in 1 Minute erneut
            _LOGGER.debug("%s: Kalender noch nicht lesbar (%s), neuer Versuch in 1 Minute", self.name, err)
            self._unsubs.append(
                async_call_later(
                    self.hass, 60, self._async_refresh_calendars  # async: läuft im Event-Loop
                )
            )
            return
        days_by_cal: dict[str, dict[date, str]] = {}
        events: list[tuple[datetime, datetime, str]] = []
        for entity_id, payload in (result or {}).items():
            for ev in (payload or {}).get("events", []):
                s, e = self._to_dt(ev.get("start")), self._to_dt(ev.get("end"))
                if not s or not e:
                    continue
                summary = str(ev.get("summary") or "").strip()
                if entity_id in rule_cals:
                    # alle Tage, die der Termin berührt (Ende bei ganztägigen Terminen exklusiv)
                    d = s[0].date()
                    last = max((e[0] - timedelta(seconds=1)).date(), d)
                    while d <= last:
                        days_by_cal.setdefault(entity_id, {}).setdefault(d, summary)
                        d += timedelta(days=1)
                if entity_id == self.profile_calendar:
                    events.append((s[0], e[0], summary))
        # Regeln in ihrer Reihenfolge: die erste passende bestimmt den Tag
        free: dict[date, tuple[str, str, str]] = {}
        for rule in self.calendar_rules:
            for d, summary in days_by_cal.get(rule["calendar"], {}).items():
                free.setdefault(d, (rule["target"], summary, rule_icon(rule["calendar"], rule.get("icon", ""))))
        if free != self._free_dates or events != self._cal_events:
            self._free_dates, self._cal_events = free, events
            self.changed(save=False)

    def free_day(self, day: date) -> str | None:
        """Name des Termins (Feiertag, Ferien, Urlaub …), wenn für den Tag eine Kalender-Regel gilt."""
        hit = self._free_dates.get(day)
        return hit[1] if hit else None

    def _rule_target(self, day: date) -> tuple[str, str] | None:
        """(„profile“, Name) oder („weekday“, „0“–„6“) der Kalender-Regel für den Tag."""
        hit = self._free_dates.get(day)
        if not hit:
            return None
        kind, _, value = hit[0].partition(":")
        if kind == "profile" and value not in self.profiles:
            return None
        return kind, value

    def rule_profile(self, day: date) -> str | None:
        target = self._rule_target(day)
        return target[1] if target and target[0] == "profile" else None

    def rule_weekday(self, day: date) -> int | None:
        target = self._rule_target(day)
        return int(target[1]) if target and target[0] == "weekday" and target[1].isdigit() else None

    def _special_info(self, day: date) -> dict | None:
        hit = self._free_dates.get(day)
        if not hit:
            return None
        return {
            "name": hit[1],
            "icon": hit[2],
            "profile": self.rule_profile(day),
            "plan": self.rule_weekday(day),
        }

    def special_days(self, before: int, after: int) -> dict[str, dict]:
        """Besondere Tage (Kalender-Regeln) zwischen heute-before und heute+after."""
        today = dt_util.now().date()
        out: dict[str, dict] = {}
        for i in range(before, after + 1):
            d = today + timedelta(days=i)
            info = self._special_info(d)
            if info:
                out[d.isoformat()] = info
        return out

    def special_ranges(self, days: int) -> list[dict]:
        """Nächste besondere Tage, zusammenhängende Tage mit gleichem Termin zusammengefasst."""
        today = dt_util.now().date()
        out: list[dict] = []
        for i in range(days + 1):
            d = today + timedelta(days=i)
            info = self._special_info(d)
            if not info:
                continue
            last = out[-1] if out else None
            if last and last["name"] == info["name"] and last["end"] == (d - timedelta(days=1)).isoformat():
                last["end"] = d.isoformat()
            else:
                out.append({"start": d.isoformat(), "end": d.isoformat(), **info})
        return out[:8]

    def profile_source(self) -> str:
        """Woher das aktive Profil kommt: calendar (Profil-Kalender), rule (Kalender-Regel), period, base."""
        today = dt_util.now().date()
        if self.calendar_mode:
            if self.calendar_profile():
                return "calendar"
            if self.rule_profile(today):
                return "rule"
            return "period" if self.active_profile_name() != self.fallback_profile() else "fallback"
        if self.active_profile_name() != self.base_profile:
            return "period"
        return "base"

    def calendar_profile(self, day: date | None = None) -> str | None:
        """Profil aus dem Profil-Kalender (Termin-Titel = Profilname, Groß-/Kleinschreibung egal)."""
        if not self._cal_events:
            return None
        now = dt_util.now()
        ref = now if day is None or day == now.date() else datetime.combine(day, time(12), tzinfo=now.tzinfo)
        names = {n.strip().lower(): n for n in self.profiles}
        for start, end, summary in self._cal_events:
            if start <= ref < end and summary.lower() in names:
                return names[summary.lower()]
        return None

    def _save(self) -> None:
        self._store.async_delay_save(
            lambda: {**self.data, "last_action": self.last_action}, 1
        )

    # ---------------------------------------------------------- Listener
    def add_listener(self, cb: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(cb)
        return lambda: self._listeners.remove(cb)

    @callback
    def changed(self, save: bool = True) -> None:
        self._week_cache = None
        if save:
            self._save()
        for cb in list(self._listeners):
            cb()
        async_dispatcher_send(self.hass, SIGNAL_HUB_UPDATE)

    # ---------------------------------------------------------- Eigenschaften
    @property
    def automation(self) -> bool:
        return self.data.get("automation", False)

    @property
    def contact_lock(self) -> bool:
        return self.data.get("contact_lock", True)

    @property
    def profiles(self) -> dict[str, dict]:
        return self.data["profiles"]

    @property
    def base_profile(self) -> str:
        return self.data["base_profile"]

    @property
    def calendar_mode(self) -> bool:
        """„Kalenderbasiert“ gewählt: Kalender-Regeln gelten, sonst das Rückfall-Profil."""
        return self.base_profile == CALENDAR_MODE

    def fallback_profile(self) -> str:
        """Profil, wenn kalenderbasiert kein Termin zutrifft: „Normal“, sonst das erste Profil."""
        return "Normal" if "Normal" in self.profiles else next(iter(self.profiles))

    def active_profile_name(self, day: date | None = None) -> str:
        """Kalenderbasiert: Profil-Kalender, Kalender-Regel, Zeitraum, sonst Rückfall-Profil.
        Festes Profil: Zeitraum, sonst genau dieses Profil (Kalender werden ignoriert)."""
        if self.calendar_mode:
            cal = self.calendar_profile(day)
            if cal:
                return cal
            rule = self.rule_profile(day or dt_util.now().date())
            if rule:
                return rule
        iso = (day or dt_util.now().date()).isoformat()
        hits = [
            (p["period"]["start"], name)
            for name, p in self.profiles.items()
            if p.get("period") and p["period"]["start"] <= iso <= p["period"]["end"]
        ]
        if hits:
            return sorted(hits)[-1][1]
        return self.fallback_profile() if self.calendar_mode else self.base_profile

    @property
    def active_profile(self) -> dict:
        return self.profiles[self.active_profile_name()]

    @property
    def presets(self) -> list[dict]:
        if self.entry.options.get(CONF_OWN_PRESETS):
            return normalize_presets(self.entry.options.get(CONF_PRESETS))
        return hub_presets(self.hass)

    def contacts_open(self) -> list[str]:
        return [c for c in self.contacts if (s := self.hass.states.get(c)) and s.state == STATE_ON]

    def lux_value(self) -> float | None:
        if not self.lux_sensor:
            return None
        state = self.hass.states.get(self.lux_sensor)
        try:
            return float(state.state) if state else None
        except (TypeError, ValueError):
            return None

    # ---------------------------------------------------------- Plan berechnen
    def _at(self, day: date, hhmm: str) -> datetime:
        return datetime.combine(day, _to_time(hhmm), tzinfo=dt_util.get_default_time_zone())

    def _sun(self, event: str, day: date) -> datetime | None:
        value = get_astral_event_date(self.hass, event, day)
        return dt_util.as_local(value) if value else None

    def plan_for(self, day: date, profile: dict | None = None, lux_available: bool | None = None) -> dict:
        """Öffnen/Schließen eines Tages: Zeitpunkt oder Zeitfenster (Helligkeit)."""
        p = profile or self.profiles[self.active_profile_name(day)]
        # freie Tage (Feiertage, Ferien) fahren nach dem Plan des eingestellten Wochentags
        rule_wd = self.rule_weekday(day) if self.calendar_mode else None
        weekday = rule_wd if rule_wd is not None else day.weekday()
        group = group_for(p["mode"], weekday)
        t = p["times"][group]
        if lux_available is None:
            lux_available = self.lux_value() is not None

        def _event(kind: str, sun_event: str) -> dict:
            trig = t.get(f"{kind}_trigger", TRIGGER_TIME)
            ev: dict = {"trigger": trig, "position": p[f"{kind}_position"], "group": group}
            if trig == TRIGGER_LUX and not lux_available:
                trig = TRIGGER_SUN
            if trig == TRIGGER_TIME:
                ev["at"] = self._at(day, t[kind])
                return ev
            # Sonne und Helligkeit: zwischen frühestens und spätestens
            earliest = self._at(day, p[f"{kind}_earliest"])
            latest = max(self._at(day, p[f"{kind}_latest"]), earliest)
            if trig == TRIGGER_LUX:
                ev.update(window=(earliest, latest), at=latest)
            else:
                sun = self._sun(sun_event, day)
                cand = sun + timedelta(minutes=p[f"{kind}_offset"]) if sun else latest
                ev["at"] = min(max(cand, earliest), latest)
            return ev

        return {"open": _event("open", SUN_EVENT_SUNRISE), "close": _event("close", SUN_EVENT_SUNSET)}

    def week(self) -> dict[str, list[dict]]:
        """Diese Woche (Mo–So) je Profil, für die Wochenübersicht der Karten."""
        today = dt_util.now().date()
        if self._week_cache and self._week_cache[0] == today:
            return self._week_cache[1]
        monday = today - timedelta(days=today.weekday())
        lux_ok = self.lux_value() is not None
        result: dict[str, list[dict]] = {}
        for name, prof in self.profiles.items():
            days = []
            for i in range(7):
                d = monday + timedelta(days=i)
                plan = self.plan_for(d, prof, lux_ok)
                entry: dict = {"date": d.isoformat()}
                if self.free_day(d):
                    entry["free"] = self.free_day(d)
                for kind in ("open", "close"):
                    ev = plan[kind]
                    entry[kind] = ev["at"].strftime("%H:%M")
                    if "window" in ev:
                        entry[f"{kind}_window"] = [x.strftime("%H:%M") for x in ev["window"]]
                days.append(entry)
            result[name] = days
        self._week_cache = (today, result)
        return result

    def next_action(self) -> tuple[str, datetime] | None:
        now = dt_util.now()
        for offset in range(0, 8):
            d = now.date() + timedelta(days=offset)
            plan = self.plan_for(d)
            done = self._done_for(d)
            events = sorted(
                ((k, plan[k]) for k in ("open", "close")), key=lambda kv: kv[1]["at"]
            )
            for kind, ev in events:
                if self._is_done(done, kind, ev):
                    continue
                start = ev["window"][0] if "window" in ev else ev["at"]
                if ev["at"] + timedelta(minutes=CATCH_UP_MINUTES) <= now:
                    continue
                return kind, max(start, now) if "window" in ev else ev["at"]
        return None

    # ---------------------------------------------------------- Auswertung
    def _done_for(self, day: date) -> dict:
        done = self.data.get("done") or {}
        return done if done.get("date") == day.isoformat() else {}

    @staticmethod
    def _ref(ev: dict) -> datetime:
        """Zeitpunkt, für den ein Ereignis als erledigt gilt (Ende des Helligkeitsfensters oder Uhrzeit)."""
        return ev["window"][1] if "window" in ev else ev["at"]

    def _is_done(self, done: dict, kind: str, ev: dict) -> bool:
        """Erledigt, solange das Ereignis nicht auf später verschoben wurde (dann gilt es wieder)."""
        value = done.get(kind)
        if not value:
            return False
        if value is True:  # ältere Daten ohne Zeitpunkt
            # ältere Vermerke ohne Zeitpunkt: erst erledigt, wenn die geplante Zeit (plus Toleranz) vorbei ist
            return self._ref(ev) + timedelta(minutes=CATCH_UP_MINUTES) <= dt_util.now()
        recorded = dt_util.parse_datetime(str(value))
        return recorded is None or self._ref(ev) <= recorded + timedelta(minutes=1)

    def _mark_done(self, day: date, kind: str, ev: dict) -> None:
        done = self._done_for(day) or {"date": day.isoformat()}
        done[kind] = self._ref(ev).isoformat()
        self.data["done"] = done

    @callback
    def _on_tick(self, now: datetime) -> None:
        self._evaluate(dt_util.as_local(now))
        self._check_outage()

    @callback
    def _on_lux_change(self, event: Event) -> None:
        self._evaluate(dt_util.now())

    @callback
    def _evaluate(self, now: datetime, startup: bool = False) -> None:
        today = now.date()
        plan = self.plan_for(today)
        lux = self.lux_value()
        profile = self.profiles[self.active_profile_name(today)]
        catch = timedelta(minutes=CATCH_UP_MINUTES)
        changed = False

        # Profil aus Kalender oder Zeitraum gewechselt? Dann Karten und Entitäten aktualisieren
        active = self.active_profile_name(today)
        if active != getattr(self, "_last_active", None):
            self._last_active = active
            self._week_cache = None
            changed = True

        if self.data.get("done", {}).get("date") != today.isoformat():
            self.data["done"] = {"date": today.isoformat()}
            self._week_cache = None
            changed = True

        for kind in ("open", "close"):
            ev = plan[kind]
            if self._is_done(self._done_for(today), kind, ev):
                continue
            fire = False
            if "window" in ev and lux is not None:
                start, end = ev["window"]
                cond = lux >= profile["open_lux"] if kind == "open" else lux <= profile["close_lux"]
                if cond:
                    if self._lux_ok_since[kind] is None:
                        self._lux_ok_since[kind] = now
                else:
                    self._lux_ok_since[kind] = None
                if now < start:
                    continue
                if now >= end + catch:
                    self._mark_done(today, kind, ev)
                    changed = True
                    continue
                since = self._lux_ok_since[kind]
                fire = now >= end or (
                    since is not None and now - since >= timedelta(minutes=self.lux_delay)
                )
            else:
                at = ev["at"]
                if now < at:
                    continue
                if now >= at + catch:
                    self._mark_done(today, kind, ev)
                    changed = True
                    continue
                fire = True
            if fire:
                self._mark_done(today, kind, ev)
                changed = True
                if kind == "close":
                    # Abends übernimmt der Zeitplan; eine laufende Beschattung endet ohne Rückfahrt
                    self.data["shade_active"] = None
                # Sperre: Termin gilt als erledigt, gefahren wird nicht
                if self.automation and not self.locked:
                    self._start_task(self._async_run(kind, ev["position"]))
        if changed:
            self.changed()
        self._shade_evaluate(now)

    async def _async_run(self, kind: str, position: int) -> None:
        # Vermerkt wird nur, was wirklich geschickt wurde ("skipped", wenn die Jalousie fehlte)
        if kind == "open":
            self.data["pending_close"] = False
            ok = await self.async_set_position(position)
            self._record("open" if ok else "skipped", position)
            return
        if self.contacts and self.contact_lock and self.contacts_open():
            self.data["pending_close"] = True
            if self.vent_position > position:
                ok = await self.async_set_position(self.vent_position)
                self._record("vent" if ok else "skipped", self.vent_position)
            else:
                self._record("blocked", None)
            return
        self.data["pending_close"] = False
        ok = await self.async_set_position(position)
        self._record("close" if ok else "skipped", position)

    def _record(self, action: str, position: int | None) -> None:
        if not self._active:
            # der Nachfolger führt Speicher und Meldungen
            return
        # geplante Fahrt nicht ausgeführt (Jalousie fehlte) → Problem, bis eine Fahrt wieder klappt
        if action == "skipped":
            self.failed_move = {"time": dt_util.now().isoformat(timespec="seconds"), "position": position}
        elif action in ("open", "close", "vent", "shade", "shade_end", "lock"):
            self.failed_move = None
        self.last_action = {
            "action": action,
            "position": position,
            "time": dt_util.now().isoformat(timespec="seconds"),
        }
        self.changed()
        self._check_outage()

    # ---------------------------------------------------------- Ausfall-Meldung
    @property
    def cover_available(self) -> bool:
        state = self.hass.states.get(self.cover_entity)
        return state is not None and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)

    @property
    def outage(self) -> bool:
        """Jalousie länger als die Wartezeit nicht erreichbar."""
        since = self._unavailable_since
        return since is not None and dt_util.now() - since >= timedelta(minutes=self.outage_minutes)

    @property
    def problem(self) -> bool:
        return self.outage or self.failed_move is not None

    @property
    def unavailable_since(self) -> datetime | None:
        return self._unavailable_since

    @callback
    def _on_cover_change(self, event: Event) -> None:
        self._check_outage()

    @callback
    def _check_outage(self) -> None:
        """Merkt sich, seit wann die Jalousie fehlt, und pflegt die Reparaturmeldung
        (eine pro Eintrag, verschwindet von selbst). Beim Start erst nach der Wartezeit melden."""
        if self.cover_available:
            self._unavailable_since = None
        elif self._unavailable_since is None:
            self._unavailable_since = dt_util.now()
        # auch die Erreichbarkeit selbst, damit der Sensor „Verbindung“ sofort umschaltet
        key = (self.cover_available, self.outage, self.failed_move is not None, self.outage_issue)
        if key == self._issue_key:
            return
        self._issue_key = key
        issue_id = f"outage_{self.entry.entry_id}"
        if self.outage_issue and self.problem:
            if self.outage:
                since = dt_util.as_local(self._unavailable_since).strftime("%d.%m.%Y %H:%M")
                key_name, placeholders = "outage", {"since": since}
            else:
                at = dt_util.parse_datetime(self.failed_move["time"]) if self.failed_move.get("time") else None
                key_name = "move_failed"
                placeholders = {"since": dt_util.as_local(at).strftime("%d.%m.%Y %H:%M") if at else "?"}
            ir.async_create_issue(
                self.hass, DOMAIN, issue_id,
                is_fixable=False, is_persistent=False, severity=ir.IssueSeverity.ERROR,
                learn_more_url=README_URL, translation_key=key_name,
                translation_placeholders={"name": self.name, "entity": self.cover_entity, **placeholders},
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        self.changed(save=False)

    async def async_set_position(self, position: int) -> bool:
        """Fährt die Jalousie. Ist sie (z. B. kurz nach einem Neustart) noch nicht erreichbar,
        wird bis zu 5 Minuten gewartet. Gibt zurück, ob der Befehl geschickt wurde."""
        if not self._active:
            return False
        state = self.hass.states.get(self.cover_entity)
        for _ in range(30):
            if state is not None and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                break
            await asyncio.sleep(10)
            state = self.hass.states.get(self.cover_entity)
        else:
            _LOGGER.warning("%s: %s nicht erreichbar, Fahrt ausgelassen", self.name, self.cover_entity)
            return False
        if not self._active:
            return False
        features = int(state.attributes.get("supported_features") or 0)
        # „Öffnet/Schließt vertauscht“ betrifft nur die Anzeige in den Karten
        target = position
        if features & CoverEntityFeature.SET_POSITION:
            service, data = "set_cover_position", {"position": target}
        elif target >= 50:
            service, data = "open_cover", {}
        else:
            service, data = "close_cover", {}
        await self.hass.services.async_call(
            "cover", service, {"entity_id": self.cover_entity, **data}, blocking=False
        )
        return True

    # ---------------------------------------------------------- Kontakte
    @callback
    def _on_contact_change(self, event: Event) -> None:
        if self._contact_timer:
            self._contact_timer()
            self._contact_timer = None
        if not self.contacts_open() and self.data.get("pending_close"):
            self._contact_timer = async_call_later(
                self.hass, self.contact_close_delay, self._on_contacts_closed
            )
        self.changed(save=False)

    @callback
    def _on_contacts_closed(self, _now: datetime) -> None:
        self._contact_timer = None
        if self.contacts_open() or not self.data.get("pending_close"):
            return
        self.data["pending_close"] = False
        if self.automation and not self.locked:
            pos = self.active_profile["close_position"]
            self._start_task(self.async_set_position(pos))
            self._record("close", pos)
        else:
            self.changed()

    # ---------------------------------------------------------- Änderungen
    def _require(self, name: str) -> dict:
        if name not in self.profiles:
            raise ServiceValidationError(f"{self.name}: Profil „{name}“ gibt es nicht.")
        return self.profiles[name]

    def set_automation(self, on: bool) -> None:
        self.data["automation"] = bool(on)
        self.changed()

    # ---------------------------------------------------------- Sperre
    @property
    def locked(self) -> bool:
        return bool(self.data.get("lock", False))

    def set_lock(self, on: bool) -> None:
        """Sperre: Zeitplan und Beschattung fahren nicht. Mit „Position bei Sperre“ fährt die
        Jalousie beim Einschalten einmal dorthin. Beim Ausschalten wird nichts nachgeholt."""
        self.data["lock"] = bool(on)
        if on:
            self.data["shade_active"] = None
            self._shade_since = None
        self.changed()
        if on and self.lock_position is not None:
            self._start_task(self._async_move(self.lock_position, "lock"))

    async def _async_move(self, position: int, action: str) -> None:
        ok = await self.async_set_position(position)
        self._record(action if ok else "skipped", position)

    # ---------------------------------------------------------- Beschattung
    def cover_position(self) -> int | None:
        state = self.hass.states.get(self.cover_entity)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        pos = state.attributes.get("current_position")
        if pos is None:
            return 100 if state.state == "open" else 0 if state.state == "closed" else None
        try:
            return int(pos)
        except (TypeError, ValueError):
            return None

    def sun_position(self) -> tuple[float, float] | None:
        """(Richtung, Höhe) der Sonne aus sun.sun."""
        state = self.hass.states.get("sun.sun")
        try:
            return float(state.attributes["azimuth"]), float(state.attributes["elevation"])
        except (AttributeError, KeyError, TypeError, ValueError):
            return None

    def sun_on_window(self) -> bool:
        """Sonne im eingestellten Bereich: Richtung (links/rechts der Fensterrichtung) und Höhe."""
        sun = self.sun_position()
        if sun is None:
            return False
        azimuth, elevation = sun
        diff = ((azimuth - self.shade_azimuth + 540) % 360) - 180  # links negativ, rechts positiv
        horizon = self.horizon_at(azimuth)
        return (
            -self.shade_left <= diff <= self.shade_right
            and elevation > 0
            and self.shade_elev_min <= elevation <= self.shade_elev_max
            and (horizon is None or elevation >= horizon)
        )

    def horizon_at(self, azimuth: float) -> float | None:
        """Höhe der Horizontlinie (Gebäude, Bäume) in dieser Richtung; None = keine Angabe."""
        pts = sorted(
            ((((az - self.shade_azimuth + 540) % 360) - 180, el) for az, el in self.shade_horizon),
            key=lambda p: p[0],
        )
        if not pts:
            return None
        d = ((azimuth - self.shade_azimuth + 540) % 360) - 180
        if d < pts[0][0] or d > pts[-1][0]:
            return None
        for (d0, e0), (d1, e1) in zip(pts, pts[1:]):
            if d0 <= d <= d1:
                return e0 if d1 == d0 else e0 + (e1 - e0) * (d - d0) / (d1 - d0)
        return pts[0][1]

    # ---------------------------------------------------- Assistent (fährt nichts)
    def teach_points(self) -> list[dict]:
        return list(self.data.get("shade_teach") or [])

    def teach_add(self, kind: str) -> dict:
        """Merkt sich, wo die Sonne gerade steht: „in“ = scheint herein, „out“ = ist weg."""
        sun = self.sun_position()
        if sun is None:
            raise ServiceValidationError("Sonnenstand (sun.sun) nicht verfügbar.")
        point = {"t": dt_util.now().isoformat(timespec="seconds"), "kind": kind, "az": round(sun[0], 1), "el": round(sun[1], 1)}
        self.data["shade_teach"] = (self.teach_points() + [point])[-SHADE_TEACH_MAX:]
        self._save()
        return point

    def teach_remove(self, index: int | None) -> None:
        points = self.teach_points()
        if index is None:
            points = []
        elif 0 <= index < len(points):
            points.pop(index)
        self.data["shade_teach"] = points
        self._save()

    def shade_lux_value(self) -> float | None:
        sensor = self.shade_lux_sensor or self.lux_sensor
        state = self.hass.states.get(sensor) if sensor else None
        try:
            return float(state.state) if state else None
        except (TypeError, ValueError):
            return None

    def shade_threshold(self, day: date | None = None) -> int:
        """Schwelle; mit Sommer-Schwelle wandert sie übers Jahr (Winteranfang = Schwelle, Sommeranfang = Sommer-Schwelle)."""
        if self.shade_lux_summer <= self.shade_lux:
            return self.shade_lux
        day = day or dt_util.now().date()
        f = (1 - math.cos(2 * math.pi * (day.timetuple().tm_yday - 355) / 365.25)) / 2
        if (self.hass.config.latitude or 0) < 0:
            f = 1 - f  # Südhalbkugel
        return int(round(self.shade_lux + (self.shade_lux_summer - self.shade_lux) * f))

    @property
    def shade_phase(self) -> str:
        """off, automation_off, locked, night, no_lux, blocked, ready, waiting_shade, shaded, waiting_return."""
        return self._shade_phase

    def shade_next(self) -> datetime | None:
        """Wann die laufende Wartezeit (Beschatten oder Zurückfahren) abläuft."""
        if self._shade_since is None:
            return None
        if self._shade_phase == "waiting_shade":
            return self._shade_since + timedelta(seconds=self.shade_delay)
        if self._shade_phase == "waiting_return":
            return self._shade_since + timedelta(seconds=self.shade_return)
        return None

    @callback
    def _shade_evaluate(self, now: datetime) -> None:
        """Beschattung tagsüber: nur bei eingeschalteter Automatik, ohne Sperre, zwischen Öffnen und
        Schließen laut Zeitplan. Fährt nur nach unten und nur auf die Position von vorher zurück,
        wenn die Jalousie inzwischen nicht von Hand verstellt wurde."""
        active = self.data.get("shade_active")
        if not self.shade or not self.automation or self.locked:
            phase = "off" if not self.shade else "locked" if self.locked else "automation_off"
            if active:
                self.data["shade_active"] = None
                self._save()
            self._shade_since = None
            self._shade_notify(phase)
            return
        done = self._done_for(now.date())
        if not done.get("open") or done.get("close"):
            # vor dem Öffnen oder nach dem Schließen: Zeitplan hat Vorrang
            if active:
                self.data["shade_active"] = None
                self._save()
            self._shade_since = None
            self._shade_notify("night")
            return
        lux = self.shade_lux_value()
        if lux is None and not active:
            self._shade_since = None
            self._shade_notify("no_lux")
            return
        want = self.sun_on_window() and lux is not None and lux >= self.shade_threshold(now.date())
        if not active:
            if not want:
                self._shade_since = None
                self._shade_notify("ready")
                return
            if self._shade_since is None:
                self._shade_since = now
            if now - self._shade_since < timedelta(seconds=self.shade_delay):
                self._shade_notify("waiting_shade")
                return
            if self.contacts and self.contact_lock and self.contacts_open():
                # Fenster oder Tür offen: nicht beschatten (Aussperrschutz)
                self._shade_notify("blocked")
                return
            self._shade_since = None
            cur = self.cover_position()
            if cur is not None and cur <= self.shade_position:
                # schon weit genug zu: nichts fahren, auch später nichts zurückfahren
                self.data["shade_active"] = {"prev": None, "set": None, "since": now.isoformat()}
            else:
                self.data["shade_active"] = {"prev": cur, "set": self.shade_position, "since": now.isoformat()}
                self._start_task(self._async_move(self.shade_position, "shade"))
            self._save()
            self._shade_notify("shaded", force=True)
            return
        if want:
            self._shade_since = None
            self._shade_notify("shaded")
            return
        if self._shade_since is None:
            self._shade_since = now
        if now - self._shade_since < timedelta(seconds=self.shade_return):
            self._shade_notify("waiting_return")
            return
        self._shade_since = None
        self.data["shade_active"] = None
        self._save()
        cur = self.cover_position()
        state = self.hass.states.get(self.cover_entity)
        moving = state is not None and state.state in ("opening", "closing")
        if (
            active.get("prev") is not None
            and active.get("set") is not None
            and cur is not None
            and abs(cur - int(active["set"])) <= 3
            and not moving
        ):
            self._start_task(self._async_move(int(active["prev"]), "shade_end"))
        self._shade_notify("ready", force=True)

    @callback
    def _shade_notify(self, phase: str, force: bool = False) -> None:
        """Sensoren nur bei echten Änderungen neu schreiben (nicht jede Minute)."""
        self._shade_phase = phase
        key = (phase, self.sun_on_window() if self.shade else None, self.target_position())
        if force or key != self._shade_key:
            self._shade_key = key
            self.changed(save=False)

    def target_position(self) -> tuple[int | None, str]:
        """Position, die die Automatik gerade will, und warum: lock, automation_off, shade, vent, schedule."""
        if self.locked:
            return (self.lock_position if self.lock_position is not None else self.cover_position()), "lock"
        if not self.automation:
            return None, "automation_off"
        active = self.data.get("shade_active")
        if active:
            return (active.get("set") if active.get("set") is not None else self.cover_position()), "shade"
        today = dt_util.now().date()
        plan = self.plan_for(today)
        if self.data.get("pending_close") and self.contacts_open():
            return max(self.vent_position, plan["close"]["position"]), "vent"
        done = self._done_for(today)
        if done.get("open") and not done.get("close"):
            return plan["open"]["position"], "schedule"
        return plan["close"]["position"], "schedule"

    def set_contact_lock(self, on: bool) -> None:
        self.data["contact_lock"] = bool(on)
        if not on:
            self.data["pending_close"] = False
        self.changed()

    def set_base_profile(self, name: str) -> None:
        if name != CALENDAR_MODE:
            self._require(name)
        self.data["base_profile"] = name
        self.changed()

    def save_profile(self, name: str, values: dict) -> None:
        base = self._require(name)
        self.profiles[name] = normalize_profile(values, base)
        self.changed()

    def create_profile(self, name: str, copy_from: str | None = None) -> None:
        name = name.strip()
        if not name:
            raise ServiceValidationError("Kein Profilname angegeben.")
        if name in self.profiles:
            return
        src = self.profiles.get(copy_from or "") or self.active_profile
        new = normalize_profile(src)
        new["period"] = None
        self.profiles[name] = new
        self.changed()

    async def async_ensure_profiles(self, names: list[str]) -> list[str]:
        """Fehlende Profile (aus Kalender-Regeln) als Kopie des Grundprofils anlegen und sofort speichern."""
        created = [n for n in dict.fromkeys(names) if n and n not in self.profiles]
        for name in created:
            self.create_profile(name, self.fallback_profile() if self.calendar_mode else self.base_profile)
        if created:
            await self._store.async_save({**self.data, "last_action": self.last_action})
        return created

    def rename_profile(self, name: str, new_name: str) -> None:
        self._require(name)
        new_name = new_name.strip()
        if not new_name or new_name == name:
            return
        if new_name in self.profiles:
            raise ServiceValidationError(f"{self.name}: Profil „{new_name}“ gibt es schon.")
        self.data["profiles"] = {
            (new_name if k == name else k): v for k, v in self.profiles.items()
        }
        if self.base_profile == name:
            self.data["base_profile"] = new_name
        self.changed()

    def delete_profile(self, name: str) -> None:
        self._require(name)
        if len(self.profiles) <= 1:
            raise ServiceValidationError(f"{self.name}: Das letzte Profil kann nicht gelöscht werden.")
        if name == self.base_profile:
            raise ServiceValidationError(
                f"{self.name}: „{name}“ ist das gewählte Profil. Erst ein anderes wählen."
            )
        del self.profiles[name]
        self.changed()

    def set_period(self, name: str, start: Any, end: Any) -> None:
        prof = self._require(name)
        if start and end:
            if name == self.base_profile:
                raise ServiceValidationError(
                    f"{self.name}: Das gewählte Grundprofil kann keinen Zeitraum bekommen."
                )
            prof["period"] = normalize_profile({"period": {"start": start, "end": end}}, prof)["period"]
        else:
            prof["period"] = None
        self.changed()

    def set_mode(self, mode: str, profile: str | None = None) -> None:
        name = profile or self.active_profile_name()
        prof = self._require(name)
        if mode not in MODES:
            raise ServiceValidationError(f"Unbekannter Modus: {mode}")
        prof["mode"] = mode
        self.changed()

    def set_times(
        self,
        groups: list[str],
        open_time: Any,
        close_time: Any,
        profile: str | None = None,
        open_trigger: str | None = None,
        close_trigger: str | None = None,
        open_offset: int | None = None,
        close_offset: int | None = None,
    ) -> None:
        name = profile or self.active_profile_name()
        prof = self._require(name)
        for g in groups:
            if g not in prof["times"]:
                continue
            cell = prof["times"][g]
            if open_time:
                cell["open"] = _hhmm(open_time, cell["open"])
            if close_time:
                cell["close"] = _hhmm(close_time, cell["close"])
            if open_trigger in TRIGGERS:
                cell["open_trigger"] = open_trigger
            if close_trigger in TRIGGERS:
                cell["close_trigger"] = close_trigger
        # Versatz gilt für das ganze Profil (Sonnenauf- bzw. -untergang)
        if open_offset is not None:
            prof["open_offset"] = max(-360, min(360, int(open_offset)))
        if close_offset is not None:
            prof["close_offset"] = max(-360, min(360, int(close_offset)))
        self.changed()

    def apply_plan(self, plan: dict, target: str | None) -> str:
        """Plan (ohne Zeitraum) in ein Profil übernehmen; fehlt es, wird es angelegt."""
        name = target or self.active_profile_name()
        if name not in self.profiles:
            self.profiles[name] = normalize_profile(plan)
            self.profiles[name]["period"] = None
        else:
            period = self.profiles[name].get("period")
            self.profiles[name] = normalize_profile({**plan, "period": period})
        self.changed()
        return name

    async def async_run_event(self, kind: str) -> None:
        """Öffnen/Schließen nach Plan sofort ausführen (z. B. aus der Karte oder einer Automation)."""
        prof = self.active_profile
        await self._async_run(kind, prof["open_position" if kind == "open" else "close_position"])

    # ---------------------------------------------------------- Für Karte und Sensor
    def card_attributes(self) -> dict:
        plan = self.plan_for(dt_util.now().date())
        nxt = self.next_action()

        def _ev(ev: dict) -> dict:
            out = {"at": ev["at"].strftime("%H:%M"), "trigger": ev["trigger"], "position": ev["position"]}
            if "window" in ev:
                out["window"] = [x.strftime("%H:%M") for x in ev["window"]]
            return out

        return {
            "cover_entity": self.cover_entity,
            "schedule_name": self.name,
            "automation": self.automation,
            "base_profile": self.base_profile,
            "calendar_mode": self.calendar_mode,
            "fallback_profile": self.fallback_profile(),
            "active_profile": self.active_profile_name(),
            # Kopien: HA vergleicht alte und neue Attribute, gemeinsame Objekte sähen immer gleich aus
            "profiles": copy.deepcopy(self.profiles),
            "week": copy.deepcopy(self.week()),
            "today": {"open": _ev(plan["open"]), "close": _ev(plan["close"])},
            "tomorrow": (lambda p: {"open": _ev(p["open"]), "close": _ev(p["close"])})(
                self.plan_for(dt_util.now().date() + timedelta(days=1))
            ),
            "done": {
                k: self._is_done(self._done_for(dt_util.now().date()), k, plan[k]) for k in ("open", "close")
            },
            "next_action": nxt[0] if nxt else None,
            # nächste Fahrt mit Uhrzeit und Tag (kann morgen oder später sein)
            "next_at": dt_util.as_local(nxt[1]).strftime("%H:%M") if nxt else None,
            "next_date": dt_util.as_local(nxt[1]).date().isoformat() if nxt else None,
            # Ziel der nächsten Fahrt in % offen (z. B. 0 = schließen)
            "next_position": self.plan_for(dt_util.as_local(nxt[1]).date())[nxt[0]]["position"] if nxt else None,
            "locked": self.locked,
            "shade_phase": self.shade_phase if self.shade else None,
            "presets": self.presets,
            "contacts": self.contacts,
            "contacts_open": self.contacts_open(),
            "contact_lock": self.contact_lock,
            "pending_close": bool(self.data.get("pending_close")),
            "vent_position": self.vent_position,
            "lux_sensor": self.lux_sensor,
            "lux_delay": self.lux_delay,
            # besondere Tage (Kalender-Regeln) für Wochenübersicht und Liste in der Karte
            "free_days": self.special_days(-7, 21),
            "special_upcoming": self.special_ranges(45),
            "profile_source": self.profile_source(),
            "calendar_profile": self.calendar_profile(),
            "invert": self.invert,
            "last_action": self.last_action,
        }
