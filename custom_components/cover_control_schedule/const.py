"""Konstanten für Cover Control & Schedule."""

DOMAIN = "cover_control_schedule"

# Art des Eintrags: Zentrale (einmal) oder eine Jalousie
CONF_KIND = "kind"
KIND_HUB = "hub"
HUB_UNIQUE_ID = "hub"

CONF_COVER_ENTITY = "cover_entity"
CONF_NAME = "name"

# Positions-Taster: Liste von {"name": str, "position": int, "icon": str}
CONF_PRESETS = "presets"
CONF_GROUPS = "groups"
# Benutzer (ohne Admin), die die Einstellungen in der Karte ändern dürfen (Standard: nur Admins)
CONF_SETTINGS_USERS = "settings_users"
# Kontext des Optionen-Dialogs, wenn er aus der Karte kommt (nur Admins ändern settings_users)
CTX_ADMIN = "ccs_admin"
CTX_CARD = "ccs_card"
CONF_OWN_PRESETS = "own_presets"
DEFAULT_PRESETS = [
    {"name": "", "position": 25, "icon": ""},
    {"name": "", "position": 50, "icon": ""},
    {"name": "", "position": 75, "icon": ""},
    {"name": "", "position": 100, "icon": ""},
]

# Fenster-/Türkontakte
CONF_CONTACTS = "contacts"
CONF_CONTACT_OPEN_DELAY = "contact_open_delay"
CONF_CONTACT_CLOSE_DELAY = "contact_close_delay"
CONF_VENT_POSITION = "vent_position"
DEFAULT_CONTACT_OPEN_DELAY = 5
DEFAULT_CONTACT_CLOSE_DELAY = 30
DEFAULT_VENT_POSITION = 0

# Helligkeit
CONF_LUX_SENSOR = "lux_sensor"

# Jalousie meldet beim Öffnen "closing" (und umgekehrt): nur die Anzeige in den Karten tauschen
CONF_INVERT = "invert"

# Kalender: freie Tage (Feiertage, Ferien) nutzen den Plan eines anderen Wochentags;
# ein Termin im Profil-Kalender, dessen Titel einem Profil entspricht, schaltet dieses Profil ein
CONF_FREE_CALENDARS = "free_day_calendars"
CONF_FREE_DAY_PLAN = "free_day_plan"
DEFAULT_FREE_DAY_PLAN = "6"
CONF_PROFILE_CALENDAR = "profile_calendar"
# Kalender-Regeln: Liste von {"calendar": "calendar.x", "target": "profile:Name" | "weekday:0..6"}
CONF_CALENDAR_RULES = "calendar_rules"
# Jalousie nutzt eigene Kalender-Regeln statt der Regeln der Zentrale
CONF_OWN_CALENDAR_RULES = "own_calendar_rules"
# Auswahl „Kalenderbasiert“: Kalender-Regeln, sonst das Rückfall-Profil (meist „Normal“)
CALENDAR_MODE = "__calendar__"
CALENDAR_MODE_LABEL = {"de": "Kalenderbasiert", "en": "Calendar-based"}
CALENDAR_REFRESH_MINUTES = 30
CONF_LUX_DELAY = "lux_delay"
DEFAULT_LUX_DELAY = 5

# Zeitplan-Modi
MODE_WEEKDAYS_WEEKEND = "weekdays_weekend"
MODE_MON_SAT_SUN = "mon_sat_sun"
MODE_WEEKDAYS_SAT_SUN = "weekdays_sat_sun"
MODE_DAILY = "daily"
MODE_CUSTOM = "custom"
MODES = [MODE_WEEKDAYS_WEEKEND, MODE_WEEKDAYS_SAT_SUN, MODE_MON_SAT_SUN, MODE_DAILY, MODE_CUSTOM]

# Tagesgruppen je Modus (Schlüssel in profile["times"])
GROUPS = {
    MODE_WEEKDAYS_WEEKEND: ["wd", "we"],
    MODE_WEEKDAYS_SAT_SUN: ["wd", "sa", "su"],
    MODE_MON_SAT_SUN: ["ms", "su"],
    MODE_DAILY: ["all"],
    MODE_CUSTOM: ["d0", "d1", "d2", "d3", "d4", "d5", "d6"],
}
ALL_GROUPS = ["wd", "we", "sa", "ms", "su", "all", "d0", "d1", "d2", "d3", "d4", "d5", "d6"]

# Auslöser
TRIGGER_TIME = "time"
TRIGGER_SUN = "sun"
TRIGGER_LUX = "lux"
TRIGGERS = [TRIGGER_TIME, TRIGGER_SUN, TRIGGER_LUX]

DEFAULT_PROFILE_NAME = "Normal"

# Ein Ereignis wird nur ausgeführt, solange es höchstens so viele Minuten her ist
# (nach einem Neustart wird nichts nachgeholt, was schon länger vorbei ist)
CATCH_UP_MINUTES = 5

PLATFORMS = ["switch", "select", "sensor", "number", "binary_sensor"]

# Ausfall-Meldung (gemeinsamer Standard): Reparaturmeldung standardmäßig an
CONF_OUTAGE_ISSUE = "outage_issue"
CONF_OUTAGE_MINUTES = "outage_minutes"
DEFAULT_OUTAGE_MINUTES = 15
README_URL = "https://github.com/davidniemanndn-lgtm/cover_control_schedule#outage-notice"
HUB_PLATFORMS = ["switch", "sensor", "cover"]

SIGNAL_HUB_UPDATE = f"{DOMAIN}_hub_update"

# Beschattung tagsüber (je Jalousie, standardmäßig aus)
CONF_SHADE = "shade"
CONF_SHADE_AZIMUTH = "shade_azimuth"          # Fensterrichtung in Grad (Süden = 180)
CONF_SHADE_RANGE_LEFT = "shade_range_left"    # Sonnenbereich links der Fensterrichtung (Grad)
CONF_SHADE_RANGE_RIGHT = "shade_range_right"  # … rechts davon
CONF_SHADE_ELEV_MIN = "shade_elevation_min"
CONF_SHADE_ELEV_MAX = "shade_elevation_max"
CONF_SHADE_LUX_SENSOR = "shade_lux_sensor"    # leer = Helligkeitssensor der Jalousie
CONF_SHADE_LUX = "shade_lux"                  # Schwelle (im Winter, wenn eine Sommer-Schwelle gesetzt ist)
CONF_SHADE_LUX_SUMMER = "shade_lux_summer"    # 0 = aus; sonst wandert die Schwelle übers Jahr
CONF_SHADE_DELAY = "shade_delay"              # Sekunden über der Schwelle bis zum Beschatten
CONF_SHADE_RETURN = "shade_return"            # Sekunden ohne Sonne bis zum Zurückfahren
CONF_SHADE_POSITION = "shade_position"        # % offen
# Horizontlinie aus dem Foto-Assistenten: [[Richtung, Höhe], …]; Sonne darunter = verdeckt.
# Fehlt sie, gilt nur die Mindesthöhe (wie bisher). Wird nur vom Assistenten gesetzt.
CONF_SHADE_HORIZON = "shade_horizon"
SHADE_TEACH_MAX = 200
DEFAULT_SHADE_AZIMUTH = 180
DEFAULT_SHADE_RANGE = 90
DEFAULT_SHADE_ELEV_MIN = 0
DEFAULT_SHADE_ELEV_MAX = 90
DEFAULT_SHADE_LUX = 30000
DEFAULT_SHADE_DELAY = 120
DEFAULT_SHADE_RETURN = 900
DEFAULT_SHADE_POSITION = 25
# Sperre: Automatik fährt nicht; optional einmal auf diese Position (leer = stehen bleiben)
CONF_LOCK_POSITION = "lock_position"
