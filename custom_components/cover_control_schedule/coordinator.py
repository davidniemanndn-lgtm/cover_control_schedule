"""Zeitplan einer Jalousie: Profile, Auslöser (Uhrzeit, Sonne, Helligkeit), Kontakte."""
from __future__ import annotations

import copy
from datetime import date, datetime, time, timedelta
import logging
import re
from typing import Any, Callable

from homeassistant.components.cover import CoverEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import SUN_EVENT_SUNRISE, SUN_EVENT_SUNSET, STATE_ON
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.sun import get_astral_event_date
from homeassistant.util import dt as dt_util

from .const import (
    ALL_GROUPS,
    CATCH_UP_MINUTES,
    CONF_CONTACT_CLOSE_DELAY,
    CONF_CONTACTS,
    CONF_COVER_ENTITY,
    CONF_LUX_DELAY,
    CONF_INVERT,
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
    out["open_offset"] = _clamp_int(merged.get("open_offset"), -180, 180, 0)
    out["close_offset"] = _clamp_int(merged.get("close_offset"), -180, 180, 0)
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


def hub_presets(hass: HomeAssistant) -> list[dict]:
    from .const import CONF_KIND, KIND_HUB  # noqa: PLC0415

    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.data.get(CONF_KIND) == KIND_HUB:
            return normalize_presets(entry.options.get(CONF_PRESETS, DEFAULT_PRESETS))
    return normalize_presets(DEFAULT_PRESETS)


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
        self.invert = bool(opts.get(CONF_INVERT, False))
        self._store = Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}")
        self.data: dict = {}
        self._listeners: list[Callable[[], None]] = []
        self._unsubs: list[Callable[[], None]] = []
        self._contact_timer: Callable[[], None] | None = None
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
        if base not in profiles:
            base = next(iter(profiles))
        self.data = {
            "automation": bool(stored.get("automation", False)),  # neu: aus, bis man sie einschaltet
            "contact_lock": bool(stored.get("contact_lock", True)),
            "base_profile": base,
            "profiles": profiles,
            "done": stored.get("done") or {},
            "pending_close": bool(stored.get("pending_close", False)),
        }
        self.last_action = stored.get("last_action")

        self._unsubs.append(async_track_time_change(self.hass, self._on_tick, second=3))
        if self.contacts:
            self._unsubs.append(
                async_track_state_change_event(self.hass, self.contacts, self._on_contact_change)
            )
        if self.lux_sensor:
            self._unsubs.append(
                async_track_state_change_event(self.hass, [self.lux_sensor], self._on_lux_change)
            )
        # Beim Start alles Vergangene als erledigt markieren (nichts nachholen)
        self._evaluate(dt_util.now(), startup=True)

    @callback
    def async_stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self._contact_timer:
            self._contact_timer()
            self._contact_timer = None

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

    def active_profile_name(self, day: date | None = None) -> str:
        """Profil mit Zeitraum, der den Tag enthält, sonst das gewählte Grundprofil."""
        iso = (day or dt_util.now().date()).isoformat()
        hits = [
            (p["period"]["start"], name)
            for name, p in self.profiles.items()
            if p.get("period") and p["period"]["start"] <= iso <= p["period"]["end"]
        ]
        if hits:
            return sorted(hits)[-1][1]
        return self.base_profile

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
        group = group_for(p["mode"], day.weekday())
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
            return True
        recorded = dt_util.parse_datetime(str(value))
        return recorded is None or self._ref(ev) <= recorded + timedelta(minutes=1)

    def _mark_done(self, day: date, kind: str, ev: dict) -> None:
        done = self._done_for(day) or {"date": day.isoformat()}
        done[kind] = self._ref(ev).isoformat()
        self.data["done"] = done

    @callback
    def _on_tick(self, now: datetime) -> None:
        self._evaluate(dt_util.as_local(now))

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
                if self.automation:
                    self.hass.async_create_task(self._async_run(kind, ev["position"]))
        if changed:
            self.changed()

    async def _async_run(self, kind: str, position: int) -> None:
        if kind == "open":
            self.data["pending_close"] = False
            await self.async_set_position(position)
            self._record("open", position)
            return
        if self.contacts and self.contact_lock and self.contacts_open():
            self.data["pending_close"] = True
            if self.vent_position > position:
                await self.async_set_position(self.vent_position)
                self._record("vent", self.vent_position)
            else:
                self._record("blocked", None)
            return
        self.data["pending_close"] = False
        await self.async_set_position(position)
        self._record("close", position)

    def _record(self, action: str, position: int | None) -> None:
        self.last_action = {
            "action": action,
            "position": position,
            "time": dt_util.now().isoformat(timespec="seconds"),
        }
        self.changed()

    async def async_set_position(self, position: int) -> None:
        state = self.hass.states.get(self.cover_entity)
        if state is None:
            _LOGGER.warning("%s: %s nicht gefunden", self.name, self.cover_entity)
            return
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
        if self.automation:
            pos = self.active_profile["close_position"]
            self.hass.async_create_task(self.async_set_position(pos))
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

    def set_contact_lock(self, on: bool) -> None:
        self.data["contact_lock"] = bool(on)
        if not on:
            self.data["pending_close"] = False
        self.changed()

    def set_base_profile(self, name: str) -> None:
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
            "active_profile": self.active_profile_name(),
            # Kopien: HA vergleicht alte und neue Attribute, gemeinsame Objekte sähen immer gleich aus
            "profiles": copy.deepcopy(self.profiles),
            "week": copy.deepcopy(self.week()),
            "today": {"open": _ev(plan["open"]), "close": _ev(plan["close"])},
            "done": {
                k: self._is_done(self._done_for(dt_util.now().date()), k, plan[k]) for k in ("open", "close")
            },
            "next_action": nxt[0] if nxt else None,
            # nächste Fahrt mit Uhrzeit und Tag (kann morgen oder später sein)
            "next_at": dt_util.as_local(nxt[1]).strftime("%H:%M") if nxt else None,
            "next_date": dt_util.as_local(nxt[1]).date().isoformat() if nxt else None,
            "presets": self.presets,
            "contacts": self.contacts,
            "contacts_open": self.contacts_open(),
            "contact_lock": self.contact_lock,
            "pending_close": bool(self.data.get("pending_close")),
            "vent_position": self.vent_position,
            "lux_sensor": self.lux_sensor,
            "lux_delay": self.lux_delay,
            "invert": self.invert,
            "last_action": self.last_action,
        }
