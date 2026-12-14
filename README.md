<p align="center">
  <img src="https://raw.githubusercontent.com/davidniemanndn-lgtm/cover_control_schedule/main/custom_components/cover_control_schedule/brand/icon@2x.png" alt="Cover Control & Schedule logo" width="128">
</p>

# Cover Control & Schedule

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/v/release/davidniemanndn-lgtm/cover_control_schedule)](https://github.com/davidniemanndn-lgtm/cover_control_schedule/releases)

A Home Assistant integration with dashboard cards to control blinds and shutters (`cover` entities) and to open and close them on a schedule: once in the morning, once in the evening. It works with any cover integration, runs locally and needs no helpers (`input_datetime`, `input_number`, automations).

<p align="center">
  <img src="https://raw.githubusercontent.com/davidniemanndn-lgtm/cover_control_schedule/main/docs/images/card-overview.png" alt="Cover card" width="340">
  <br><br>
  <img src="https://raw.githubusercontent.com/davidniemanndn-lgtm/cover_control_schedule/main/docs/images/card-schedule.png" alt="Cover card with schedule" width="340">
  &nbsp;&nbsp;
  <img src="https://raw.githubusercontent.com/davidniemanndn-lgtm/cover_control_schedule/main/docs/images/hub-card.png" alt="Hub card" width="340">
</p>

---

## Features

- **Morning and evening schedule per cover:** one opening and one closing time with a target position each.
- **Schedule modes:** *Weekdays + weekend*, *Mon–Fri + Sat + Sun*, *Mon–Sat + Sun*, *Daily* or a **custom week plan** with its own times for every day.
- **Triggers per day and event:** fixed **time**, **sun** (sunrise/sunset ± offset up to 6 h, between *at the earliest* and *at the latest*) or **illuminance** (lux threshold of an optional illuminance sensor, within the same time window). Example: Sunday open at 10:00 by time and close at sunset; Saturday the other way round. If the sensor is unavailable, the sun is used.
- **Profiles:** e.g. *Normal*, *Vacation*, *Home office*. Switch with one tap, or give a profile a **period** (e.g. *Vacation 20.12.–27.12.*) to switch automatically.
- **Calendar-based profiles:** choose *Calendar-based* and every day with an event in one of the hub's calendars (e.g. vacation, school holidays, public holidays) uses the assigned profile, otherwise *Normal*. Or pick a fixed profile and the calendars are ignored. The hub writes its calendar rules into every cover; single covers can differ (with a confirmation).
- **Window and door contacts:** while a contact is open, the schedule does not close the cover (optionally only down to a vent position). Closing is caught up once all contacts are closed.
- **Shading during the day** (optional, off by default): window direction, sun range (left/right, elevation from–to), illuminance threshold (optionally moving over the year from a winter to a summer value) with delays. Moves down to the shading position and later back to the previous position unless someone moved the cover meanwhile. Only with automation on, between opening and closing, and never while a window contact is open.
- **Lock** switch per cover: schedule and shading do not move it; optionally move once to a fixed position (e.g. for window cleaning).
- **Manual control always wins until the next event:** the automation keeps running; turn it off per cover if needed.
- **Position buttons** (e.g. 25 %, 50 %, 75 %, 100 %), defined once in the hub or per cover.
- **Cover card**: up/stop/down, position slider, position buttons (always or never, set in the card editor) and a schedule section with the **automation** switch (tap the chevron). Built once and only updated afterwards: no flickering buttons, no lost clicks.
- **Hub card** (also as a popup from every cover card): select several covers and switch automation, move them, switch/create/rename/delete profiles, set the schedule mode, copy one profile or all profiles from a template cover, set times for all, export and import profiles as a JSON file. Every overwrite asks for confirmation first.
- **Group card** (`custom:cover-control-group-card`): control several covers together, same header and layout as the cover card, a collapsible overview with the position of every cover, an average slider, up/stop/down and position buttons. No schedules.
- **Cover entity *All covers*** (own device): opens, closes, stops or sets all covers with a schedule at once, e.g. for Alexa or Google.
- **Cover groups** in the hub: name a group and pick covers; each group becomes its own device with one cover entity.
- **User permissions:** choose per card which users may expand the schedule (cover card) or the hub (hub card), following the shared user-permission scheme (see below).
- **Settings in the card:** a gear in the cover and hub card opens the same settings as *Configure*, for admins and for the users chosen in the hub under *Who can change settings*.
- **Colours:** global card colours in the hub; every card editor chooses *Like hub*, *Default* (blue icons, white text) or *Custom*, and the colour picker shows the colour in use.
- **Design:** *Automatic (follows Home Assistant)*, *Dark* or *Light*.
- **German and English.**

---

## Installation

### HACS (recommended)

1. Open **HACS** and search for **Cover Control & Schedule**, or use this button:
   [![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=davidniemanndn-lgtm&repository=cover_control_schedule&category=integration)
2. **Download** it and **restart Home Assistant**.

Until the repository is listed in the HACS default store, add it first: **HACS** → three dots (`⋮`) → **Custom repositories** → `https://github.com/davidniemanndn-lgtm/cover_control_schedule`, type **Integration**.

### Manual

Copy `custom_components/cover_control_schedule` to `config/custom_components/` and restart Home Assistant.

The cards are part of the integration and load automatically. No Lovelace resource needed.

---

## Setup

1. **Settings → Devices & services → Add integration → Cover Control & Schedule.** Pick a cover. Repeat for every cover.
   The entry **Cover Control & Schedule – Hub** is created automatically on first start.
2. **Configure** (per cover, optional). The dialog is split into collapsible sections; sections that already contain settings are expanded:

| Section | Option | Description |
|---|---|---|
| **Windows & doors** | Contacts | While one is open, the schedule does not close the cover. Contacts also show up as small door/window icons in the card (orange = open). |
| | Catch up closing after | How long all contacts must be closed before closing is caught up (default 30 s). |
| | Only move down to | 0 % = don't move while a contact is open. Otherwise move only down to this position (vent gap). |
| **Illuminance** | Illuminance sensor | Enables the *Illuminance* trigger and the lux thresholds. If unavailable, sunrise/sunset is used. |
| | Illuminance must persist for | Minutes above/below the threshold before the cover moves (default 5, up to 6 h). |
| **Calendars** | Own calendar rules | Off (default) = the hub's calendar rules apply. On = this cover uses its own rules (calendar → profile or weekday plan). |
| **Display** | Opening/closing swapped | For covers that report *closing* while opening (and vice versa): the right button lights up and the status text is correct. Commands, position and schedule stay unchanged. |
| **Position buttons** | Own position buttons | Use own buttons instead of the hub's. |

3. **Configure the hub** to define the **calendar rules** and the position buttons for **all** covers. Calendar rules: per calendar the profile (or weekday plan) that applies on days with an event, e.g. *Vacation → Vacation*, *School holidays → School holidays*, *Public holidays → Holiday*; the upper rule wins; days without an event use the base profile (e.g. *Normal*). Missing profiles are created for all covers as a copy of the base profile.

### Public and school holidays

- Public holidays: add the core **Holiday** integration (country *Germany*, optionally a state). It provides a calendar such as `calendar.deutschland_<bundesland>`.
- School holidays: add the core **Remote calendar** integration with an ICS feed, e.g. `https://www.feiertage-deutschland.de/kalender-download/ics/schulferien-<bundesland>.ics` (one file per state: `schulferien-bayern.ics`, `schulferien-nordrhein-westfalen.ics`, …).
- Then add them as calendar rules in the hub (*Cover Control & Schedule – Hub → Configure → Calendar rules*). A local calendar (core *Local calendar* integration) works well for vacations.

### How the times work

In the schedule table every cell (open/close per day group) has a trigger icon. Tap it to switch: time → sun → illuminance.

| Trigger | Open | Close |
|---|---|---|
| Time | at the time in the cell | at the time in the cell |
| Sun | sunrise + offset, within *at the earliest* … *at the latest* | sunset + offset, within *at the earliest* … *at the latest* |
| Illuminance | within *at the earliest* … *at the latest*, as soon as lux ≥ threshold (at the latest at the end) | within *at the earliest* … *at the latest*, as soon as lux ≤ threshold (at the latest at the end) |

The week overview greys out the time that has passed and shows the current time above the now line.

After a restart, nothing older than 5 minutes is caught up.

---

## Cards

### Cover card

```yaml
type: custom:cover-control-schedule-card
entity: cover.living_room_blind
name: Living room       # optional
icon: mdi:blinds        # optional
show_presets: true      # position buttons always (true) or never (false)
hide_slider: false
show_week: true         # week overview in the schedule section
show_next: true         # "· opens 07:30" in the subtitle
card_style: prism_auto  # prism_auto (automatic, follows Home Assistant, default) | prism (dark) | prism_light (light)
invert: false           # only for covers without a schedule: opening/closing reported the other way round
hub_button: true        # button below the card that opens the hub as a popup (default on)
```

- **Tap the chevron** (top right) to open the schedule. The automation switch is at the top of the schedule.
- A small **calendar icon** top right is blue while the automation of this cover is on, grey while it is off. Contacts are shown next to it as door/window icons.
- While the schedule is expanded, a button opens the **hub as a popup** (turn off with `hub_button: false`) (close with ✕, Esc or a tap outside).
- While moving the subtitle shows the position, e.g. *Opening … 45 %*. The position button closest to the current position (within 8 %) is highlighted.
- **Long press / right click** on the title opens the more-info dialog.

The card also works for covers without a schedule (then it only shows controls and the hub's position buttons).

### Hub card

```yaml
type: custom:cover-control-schedule-hub-card
title: Cover hub        # optional
entities: []            # optional, default: all covers with a schedule
preselect: all          # all | none
start_collapsed: true
show_controls: true
show_profiles: true
show_mode: true
show_week: true
show_times: true
```

---
### Group card

```yaml
type: custom:cover-control-group-card
title: All covers          # optional
entities:                  # order = order in the overview
  - cover.living_room_blind
  - cover.kitchen_blind
show_bar: true             # overview with one circle per cover (percent, name); collapsible
bar_open: false            # overview open on first load (afterwards remembered per device)
show_presets: true
hide_slider: false
card_style: prism_auto
```

The slider shows the average position; dragging it moves all covers. Up/stop/down and the position buttons act on all covers of the card.


## User permissions

Cover card and hub card can limit who may **expand the schedule / the hub** (card editor → *Who can see it*). Users without permission still see and move the covers, but the chevron is hidden. All active user accounts are listed (no system-generated ones). Admins always see everything in the editor preview.

| Area | Option | Key |
|---|---|---|
| Who can see it | Everyone (default, no selection) | – |
| | Only selected users | `schedule_visible_users` + `schedule_visible_mode: only` |
| | Everyone except selected users | `schedule_visible_users` + `schedule_visible_mode: except` |

```yaml
type: custom:cover-control-schedule-card
entity: cover.living_room
schedule_visible_users: [<user_id>]
schedule_visible_mode: only
```

No selection = all users.

### Who can change settings

The gear at the top right of the cover card and the hub card opens the settings of that cover or of the hub: the same fields, checks and questions as *Settings → Devices & services → Configure*. After saving, the entry reloads.

| Area | Option | Key |
|---|---|---|
| Who can change settings | Administrators only (default, no selection) | – |
| | Additional users | `settings_users: [<user_id>, ...]` in the options of *Cover Control & Schedule – Hub* |

Only administrators can change this list (hub → *Configure* → *Who can change settings*). Home Assistant checks the permission on every save (WebSocket `cover_control_schedule/settings/get` and `/set`); the card only hides the gear.

### Actions (services)

The actions of this integration (`cover_control_schedule.set_times`, `set_profile`, `set_automation`, `run_event`, …) and its entities (automation and lock switches, profile select, brightness thresholds) change schedules or move covers. When a user triggers them – also through the card, a script or a scene – that user must be an administrator or listed under *Who can change settings*. Automations and other calls without a user work as before. Operating the covers themselves (up, stop, down, position) is not affected.

## Shading and lock

Cover → *Configure* → **Shading** (off by default):

| Option | Default |
|---|---|
| Window direction (north 0°, east 90°, south 180°, west 270°) | 180° |
| Sun range left / right of the window direction | 90° / 90° |
| Sun elevation from / up to | 0° / 90° |
| Illuminance sensor (empty = the one from *Illuminance*) | – |
| Illuminance threshold | 30,000 lx |
| Illuminance threshold in summer (0 = off) | 0 |
| Delay before shading / before moving back | 120 s / 900 s |
| Shading position (open) | 25 % |

Shading only runs with automation on, without lock, between today's opening and closing, and not while a window or door contact is open. It only moves down, and moves back only if the cover is still at the shading position.

### Shading assistant

Gear in the cover card → **Shading assistant**. It never moves a cover; it suggests values you can edit and then apply. Choose one of two ways:

- **Tap the sun**: on a few days, tap *Sun is shining in now* and *Sun is gone now* when it happens. The sun position from Home Assistant is stored. From this the assistant suggests the sun range (left via "in", right via "gone") and the highest sun elevation (e.g. roof overhang: "gone" and "in" again on the same day). No phone sensors needed.
- **Photo with compass**: hold the phone out of the window and take a photo. The picture shows the sun paths for today, 21 June and 21 December. Tap the sun to correct the compass, then tap along the edge of the sky (roofs, trees) – this becomes a **horizon line**: below it the sun counts as hidden. More photos turned left or right extend the line. The window direction comes from the first photo. Needs an HTTPS address (browsers only allow camera and compass there) and a phone with a compass.

The horizon line is an extra, optional setting: without it nothing changes. The assistant can remove it again.

Cover → *Configure* → **Lock**: *Position when locked* (empty = stay). The switch **Lock** stops schedule and shading for this cover; buttons and the card still work. Nothing is caught up when unlocking.

## Outage notice

If a cover is unavailable for longer than the delay, or a scheduled move could not run because the cover was unavailable, a notice appears under **Settings → Repairs** (one per cover). It is **on by default**, names the cover and since when, and disappears by itself once the cover is back (or after the next successful move). No notice right after a restart: it only appears after the delay.

| Option (cover → *Configure* → *Notifications*) | Default |
|---|---|
| `outage_issue` – Repair issue on outage | on |
| `outage_minutes` – Delay before the notice (minutes) | 15 |

For automations every cover has two diagnostic binary sensors: **Connection** (`connectivity`, on = cover reachable) and **Problem** (`problem`, on = outage or missed move).

## Entities (per cover)

| Entity | Description |
|---|---|
| `switch.*_automation` | Automation on/off |
| `select.*_profile` | Base profile (a profile with a running period overrides it) |
| `sensor.*_next_move` | Next scheduled move (timestamp), with `next_action` and `next_position` (target in % open). Its attributes feed the cards. |
| `switch.*_contact_lock` | Only with contacts: pause the contact lock |
| `number.*_illuminance_open` / `_close` | Only with an illuminance sensor: thresholds of the active profile |
| `binary_sensor.*_connection` | Cover reachable (diagnostic) |
| `binary_sensor.*_problem` | Outage or missed scheduled move (diagnostic) |
| `switch.*_lock` | Lock: schedule and shading do not move the cover |
| `sensor.*_target_position` | Position the automation wants right now (% open); attribute `reason`: `schedule`, `shade`, `lock`, `vent`, `automation_off` |
| `binary_sensor.*_sun_on_window` | Only with shading: sun within the window's direction and elevation range; attributes with sun position, horizon height in the sun's direction (if a horizon line is set), illuminance, threshold and shading state |

The hub has `switch.*_automation_all`, a sensor with the number of schedules, and the cover **All covers** (own device) that controls every scheduled cover at once.

### Cover groups

In the hub (*Configure → Cover groups*) you can create groups: a name and any covers. Each group becomes its own device with one cover entity named like the group (e.g. `cover.ground_floor`). It shows the average position and moves all assigned covers together, so it works with Alexa/Google and in the group card. Renaming a group creates a new entity; deleted groups are removed automatically. Global card colors (*Card colors*) are set there as well.

## Services

`cover_control_schedule.set_automation`, `set_profile`, `create_profile`, `rename_profile`, `delete_profile`, `set_period`, `set_mode`, `set_times`, `copy_plan`, `save_profile`, `run_event`. All take the controlled `cover` entities as `entity_id`.

```yaml
action: cover_control_schedule.set_profile
data:
  entity_id: [cover.living_room_blind, cover.kitchen_blind]
  profile: Vacation
```

---

## Thanks

The card design follows **prism-shutter** from the [Prism Dashboard](https://github.com/bangertech/prism-dashboard) by BangerTech (MIT License).
