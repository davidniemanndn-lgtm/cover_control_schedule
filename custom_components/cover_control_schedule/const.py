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

PLATFORMS = ["switch", "select", "sensor", "number"]
HUB_PLATFORMS = ["switch", "sensor"]

SIGNAL_HUB_UPDATE = f"{DOMAIN}_hub_update"
