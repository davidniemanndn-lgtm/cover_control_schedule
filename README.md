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
- **Calendars:** days off from any calendar (public holidays, school holidays) use the plan of another weekday; an event named like a profile switches to that profile.
- **Window and door contacts:** while a contact is open, the schedule does not close the cover (optionally only down to a vent position). Closing is caught up once all contacts are closed.
- **Manual control always wins until the next event:** the automation keeps running; turn it off per cover if needed.
- **Position buttons** (e.g. 25 %, 50 %, 75 %, 100 %), defined once in the hub or per cover.
- **Cover card** in the look of the Prism dashboard: up/stop/down, position slider, position buttons (always or never, set in the card editor) and a schedule section with the **automation** switch (tap the chevron). Built once and only updated afterwards: no flickering buttons, no lost clicks.
- **Hub card:** select several covers and switch automation, move them, switch/create/rename/delete profiles, set periods, set the schedule mode, view and copy week plans and set times for all at once.
- **German and English.**

---

## Installation

### HACS (recommended)

1. **HACS** → three dots (`⋮`) → **Custom repositories**.
2. Add `https://github.com/davidniemanndn-lgtm/cover_control_schedule` as **Integration**.
3. Install **Cover Control & Schedule** and **restart Home Assistant**.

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
| **Calendars** | Days off from these calendars | Any calendar in Home Assistant, e.g. public holidays (*Holiday* integration) and school holidays (*Remote calendar*). Every day with an event counts as a day off. |
| | On days off move like on | Weekday whose plan is used on days off (default Sunday). Days off are marked in the week overview. |
| | Profiles from this calendar | An event named like a profile (e.g. *Vacation*) switches to that profile while it is running. |
| **Display** | Opening/closing swapped | For covers that report *closing* while opening (and vice versa): the right button lights up and the status text is correct. Commands, position and schedule stay unchanged. |
| **Position buttons** | Own position buttons | Use own buttons instead of the hub's. |

3. **Configure the hub** to define the position buttons for all covers.

### Public and school holidays

- Public holidays: add the core **Holiday** integration (country *Germany*, optionally a state). It provides a calendar such as `calendar.deutschland_ni`.
- School holidays: add the core **Remote calendar** integration with an ICS feed, e.g. `https://www.feiertage-deutschland.de/kalender-download/ics/schulferien-niedersachsen.ics` (one file per state: `schulferien-bayern.ics`, `schulferien-nordrhein-westfalen.ics`, …).
- Then select these calendars under *Calendars → Days off from these calendars*.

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
card_style: prism_auto  # prism_auto (light/dark like HA, default) | prism (dark) | prism_light
invert: false           # only for covers without a schedule: opening/closing reported the other way round
hub_button: false       # button below the card that opens the hub as a popup
```

- **Tap the chevron** (top right) to open the schedule. The automation switch is at the top of the schedule.
- A small **calendar icon** top right is blue while the automation of this cover is on, grey while it is off. Contacts are shown next to it as door/window icons.
- With `hub_button: true` a button below the card opens the **hub as a popup** (close with ✕, Esc or a tap outside).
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

## Entities (per cover)

| Entity | Description |
|---|---|
| `switch.*_automation` | Automation on/off |
| `select.*_profile` | Base profile (a profile with a running period overrides it) |
| `sensor.*_next_move` | Next scheduled move (timestamp). Its attributes feed the cards. |
| `switch.*_contact_lock` | Only with contacts: pause the contact lock |
| `number.*_illuminance_open` / `_close` | Only with an illuminance sensor: thresholds of the active profile |

The hub has `switch.*_automation_all` and a sensor with the number of schedules.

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
