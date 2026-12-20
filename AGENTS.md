# AGENTS.md — PodereBot

## Project

.NET 10 ASP.NET Core bot running on a Raspberry Pi (Linux ARM). Controls gates and heating and reports temperatures through Telegram, with an AI assistant, an MCP endpoint and a local touch panel. Single-project with a small xUnit test project and a GitHub Actions workflow.

## Build & run

```powershell
dotnet build
dotnet run                    # uses mock GPIO drivers in Development
dotnet build /p:OutputPath=build   # production-style build (install.sh publishes into build.next)
```

`TELEGRAM_API_KEY` must be set (loaded from `.env` file at startup via DotNetEnv).

The Telegram.Bot SDK comes from a custom Azure DevOps feed (see `PodereBot.csproj` `RestoreSources`).

`pwsh scripts/demo.ps1` runs the panel on 5051 with a temporary content root, a seeded `panel.db` (local probe plus three sample sensors), a fake Telegram token and sample version metadata. `-Stop` stops it. Nothing is sent to Telegram.

## Hardware drivers

| Environment | Pin driver | Temperature driver |
|-------------|-----------|-------------------|
| Development (ASPNETCORE_ENVIRONMENT=Development) | `MockPinDriver` | `MockTemperatureDriver` |
| Production (`SerialPort` set) | `SerialPinDriver` (COM4 @ 115200 baud) | `OneWireEmbeddedTemperatureDriver` |
| Production (no `SerialPort`) | `EmbeddedPinDriver` (System.Device.Gpio) | `OneWireEmbeddedTemperatureDriver` |

GPIO pins configured in `appsettings.json` `Pins` section.

## Bot commands

Commands auto-register via `[CommandMetadata(Key, Description, Admin)]` attribute and reflection. Commands with `Admin = true` require the sender to hold the `admin` entitlement.

Admin commands are also hidden from non-admins through Telegram command scopes: the public list is set as the default scope, and the full list is set per admin private chat (`BotCommandScopeChat`) at startup and lazily the first time an admin messages the bot. Hiding is cosmetic only; `Command.HandleAuthorization` still enforces access.

`/adminpanel` is the admin panel: it lists every configured user as a clickable Telegram contact with their entitlements and topic subscriptions. It adds a user by typed id or the `KeyboardButtonRequestUsers` picker, toggles the `admin` and `gate_controller` entitlements, toggles the `technical`, `heating` and `gates` topics, and removes a user with confirmation. Buttons are action-oriented (`➕` grants, `➖` revokes); topic subscriptions are explicit for every user, admins included; a new admin starts with all three and can remove them. `UserDirectory` resolves the effective set as the `Users` seed in `appsettings.json` merged with the gitignored `users.json`, minus the ids listed under `Removed`, so runtime changes survive `install.sh` and rebuilds. A legacy `admins.json` is migrated once at startup and then deleted. Removing or demoting the last admin is refused. `PendingInputRegistry` keeps the AI fallback from answering the typed id.

Interactive commands use `AttachEvents()`/`DetachEvents()` pattern for inline keyboard callbacks. Messages queued for deletion via `DeleteOnDetach()` are cleaned up on detach.

`/myinfo` shows the sender's Telegram profile and forwards it to `Telegram:OwnerId` (fallback: the first admin), never to an id derived from the sender.

Bot language is **Italian**.

## REST API

All endpoints are restricted to local network (192.168.x.x, 127.0.0.1). Binds to `http://0.0.0.0:5050`.

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/status` | Process uptime + memory |
| GET | `/api/health` | Core health check: HTTP and database writability. Returns 200 while the core is healthy and reports Telegram as `telegramOk`; the systemd watchdog calls this |
| GET | `/api/temperatures` | Local probe, external readings and the operational average |
| GET | `/api/heating` | Operative temperature, boiler state, program intervals, antifreeze threshold |
| GET | `/api/gates` | Access window, users who had access, rate limit settings |
| POST | `/api/temperature` | Accept external sensor readings, with optional `humidity` (%RH, dropped outside 0-100) and `sensor` (`ds18b20`/`am2301b`), or an error report with `temperature: null`, `status` and `error` (missing `timestamp` falls back to the server UTC clock) |
| POST | `/api/firmware/esp32/check` | A sensor board reports `boardId`, `location`, `firmware` and `otaRejected`; answers `{ "ota": … }` with an update offer when a newer firmware is published |
| GET | `/api/firmware/esp32` | Manifest of the published sensor firmware (build, commit, size, sha256), 404 when none is valid |
| GET | `/api/firmware/esp32/firmware.bin` | The sensor firmware binary, served only while it matches its manifest |

API endpoints auto-register via `IEndpoint` reflection (same pattern as commands). `install.sh` generates `API_TOKEN` into `.env` when missing, so on a real deployment every `/api/*` and `/mcp` request must send it in the `X-Api-Token` header (compared in constant time); the watchdog reads the same value. Clearing the value disables the requirement and leaves the local-network restriction as the only guard.

## Touch panel

Three Kestrel ports: `0.0.0.0:5050` for the REST API and MCP, `127.0.0.1:5051` for the kiosk panel and `0.0.0.0:5052` for the LAN panel (`Panel:LanPort`). `/panel` answers 404 on 5050 and is unreachable from the LAN on 5051; the bare address `/` on 5051 and 5052 redirects to `/panel/`, while 5050 keeps the 404. `wwwroot/panel` is served by the bot itself; `config.js` carries the machine token only on 5051.

Devices are authorised per device, never by client IP, MAC or hostname. The kiosk (or `panel-pair.sh`, which uses the token on 5051) creates a device name and a single-use link, returns it once with a server-generated QR SVG (`QRCoder`), and stores only the SHA-256 hash. Redeeming the link on 5052 sets the `poderebot_panel` cookie (HttpOnly, SameSite=Strict, `Panel:SessionDays`); every request is checked against the stored key hash. Revoking a device deletes it from the list, frees its name and invalidates the cookie. Writes on 5052 also require `X-Panel: 1` and a same-origin `Origin`. The QR and the cookie travel in clear text over HTTP: use HTTPS or Tailscale on a real network. `wwwroot/panel/manifest.json` with `icon-192.png`, `icon-512.png` and `icon-maskable-512.png` makes the panel installable as an app, but Chrome only offers a real install on `localhost` or HTTPS: on a plain HTTP LAN address it creates a shortcut and takes the icon from the favicon, so the PNG fallbacks matter.

`Panel:LanHost` must be a stable Pi address or name (`poderebot.local`), because the cookie is bound to that origin. Without it the first non-loopback IPv4 is used, preferring `192.168.x`.

User names in the panel come from `users.json` when set, otherwise from Telegram (`GetChat`, cached for a day). The pencil on a user card edits the stored name; clearing it falls back to Telegram.

`panel.db` (SQLite, `Microsoft.Data.Sqlite`, WAL) holds `temperature_hourly`, `sensor_hourly`, `humidity_hourly`, `boiler_hourly`, `events` and `panel_devices`. A paired device stamps `last_seen_at` at most every `SeenIntervalSeconds` (300), because the panel polls every few seconds and a write per request would keep the WAL busy and wear the SD card. `TemperatureHistoryRecorder` samples the operational temperature every `Panel:History:SampleMinutes` (5), folds it into the UTC hour with average/min/max/samples, and also stores one bucket per sensor (local probe and fresh external readings) in `sensor_hourly`, plus the relative humidity of the sensors that report it in `humidity_hourly` (same shape, same retention); it prunes history to `RetentionDays` (365) daily. The heating chart draws the operational average plus one colored line per sensor, selected with the series picker, smoothed with monotone cubic interpolation, 240 px tall and with a dot on every real sample (the dots are HTML elements, because the stretched SVG would turn a circle into an ellipse); `TemperatureHistory.Build` keeps the axis on the whole requested range while emitting only the buckets that hold samples, so `7 giorni`, `30 giorni` and `1 anno` cover all of their hours or days (7, 30 or 365, today included), the line is cut where a bucket is missing instead of dropping to zero, and the runtime chart fills every bucket with zero when the boiler never ran; hovering or dragging on the plot shows a vertical cursor that follows the pointer with easing and a tooltip with the date and the time (the day is always shown when the range crosses midnight) and the value of every visible series; a touch drag keeps the tooltip for three seconds after the finger leaves. The chart card has a full screen toggle next to the series picker, closed by the same button or Escape. When the history carries humidity series, a `Temperatura | Umidità` segmented control switches the same chart to relative humidity: no `Media` series, axis and tooltip in whole percent, its own series selection (all by default). `BoilerRuntimeRecorder` samples the boiler every 10 seconds and folds the running time into the UTC hour buckets, so a manual switch, the program and the antifreeze all count; it buffers in memory and writes at most once a minute to keep the SD card quiet, and `BoilerSinceUtc` gives the start of the current cycle. The heating tab shows that runtime as a bar chart under the temperature chart, one bar per bucket of the same range, zero where the boiler never ran, with the total and the peak in the footer. `NotificationLog` records every notification before the Telegram send and keeps `Panel:Events:MaxEntries` (500) entries for `RetentionDays` (30). Panel actions are audit events with topic `panel`.

Humidity comes from AM2301B sensor nodes (`humidity` in the reading). `ExternalReadings.IndoorHumidity` averages the non-informational, error-free readings that carry one (fresh ones in the panel); it is display only and never enters the heating. The panel shows it as an `Umidità` mini next to the target, after the temperature in Sistema › Sensori and on the idle screen; `/temperatures`, `/status` and the `get_temperatures` AI tool (also exposed over MCP) append `% UR` to the sensor line.

The panel UI is monochrome (white on black or black on white); colour is reserved for icons, states and badges. Every segmented control and the bottom tab bar move their active background with the same sliding pill as the rail, so a selection change is a movement and not a jump. Theme (`Automatico`/`Scuro`/`Chiaro`), animations (`Complete`/`Ridotte`) and the idle screen delay are per-device preferences in `localStorage` (`pb.theme`, `pb.motion`, `pb.idle`), set in Sistema › Aspetto. `app.js` morphs the view in place on every poll instead of replacing it, so transitions and running animations survive; elements marked `data-keep` belong to script (the animated temperature). The hero shows the operational average with a `N sorgenti` badge counting the local probe and the fresh non-informational external sensors. Every write goes through `optimistic()`: it snapshots the overview, applies the change locally, shows a loading toast, then reconciles with the server overview or, on failure, restores the snapshot and refreshes. Opening a gate asks first in a dedicated sheet with the gate icon and name, what happens next and whether the access window is open. The `Sistema › Sensori` badge counts the local probe status and the stale or failed external sensors, so a local error never reads `Tutti ok`. The blob behind the temperature is two radial gradients animated only with `transform` (no `filter: blur`), coloured by the operative temperature: flat blue up to 10 °C, then 15, 18, 20, 24, 28 °C stops. The idle screen shows the clock and date, the indoor and outdoor temperature, gates and boiler state as small chips, the planned heating hours (or the running interval), the active sensors with their readings and, only when something is open, an alert badge.

Outdoor weather comes from Open-Meteo (`WeatherService`, no key) for the `Home` coordinates, refreshed every `Weather:RefreshMinutes` (15) and exposed as `weather` in the panel overview; a failed refresh keeps the last reading. It is display only: `/temperatures` reports it as `Esterno (Open-Meteo)` with temperature and humidity, and the panel lists it under Sistema › Sensori, but it never enters the operational temperature or the heating logic. `/sendpos` reads the same `Home` section. A future outdoor sensor should take precedence over it.

`db.json` stores `GatesOpenAccessStartDate` next to the expiration, set by every writer of the window (panel, `/gates`, AI tool) and cleared with it, so the panel can draw the remaining-time bar.

Panel actions act as `PanelUserId = 0` ("Pannello"): admin-like, never rate limited, able to open while the gates are locked, and excluded from the gate expiry notifications.

`poderebot-kiosk.service` runs `panel.sh` (generated by `install.sh`), which waits for 5051 and then starts `cage -- cog` on the HDMI screen. It is `BindsTo` and `WantedBy` `poderebot.service`, so it stops and restarts with the bot. `panel.sh` also waits for a connected DRM connector and exits when no screen is attached, and the unit allows five starts in fifteen minutes, so a missing display cannot spin in a restart loop. `install.sh` requires `cage` and `cog`.

## Heating

Heating program format: `hh:mm-hh:mm@temp/hh:mm-hh:mm@temp` (24h). `HeatingProgram.TryBuild()` validates intervals are non-overlapping, sorted, and that each interval starts before it ends (an interval crossing midnight is refused rather than silently never matching). `HeatingProgramDaemon` polls every `PollIntervalSeconds` and applies temperature hysteresis with `ToleranceSeconds` delay (600 s in production, `MonitorIntervalSeconds` 10). While an interval is active and the program is not suspended the program owns the boiler: the panel disables the manual buttons and both the API and the Telegram callback refuse the switch. Outside it, the panel and the command announce the change immediately through `BoilerNotifier`, and the monitor skips a state announced in the last 90 seconds.

Antifreeze (`Heating:Antifreeze`) runs before the program: below `ThresholdCelsius` (default 5 °C) the boiler is forced on regardless of the program, of its suspension and of a manual switch-off, and it releases only above the threshold plus 0.5 °C of hysteresis. Antifreeze notifications are rate-limited by `Heating:Antifreeze:NotifyCooldownMinutes` (default 15), and boiler on/off notifications are suppressed when the change is antifreeze-driven. Releasing the antifreeze leaves a running timed switch on. The monitor treats its first observation of boiler, temperature, local sensor and external sensors as a baseline, so the boot state is not re-announced.

The timed manual switch is `ManualHeatingUntilUtc` in `db.json`, started by the `1 h`–`4 h` buttons in `/heating` and in the panel and by the `heating_on_for` AI tool (30 to 240 minutes): it keeps the boiler on until the UTC deadline, then `HeatingProgramDaemon` switches it off and clears it. The deadline survives a deploy or a power cut and the daemon re-asserts the boiler once per process when the deadline is still in the future. The program keeps exactly the precedence it has over a manual switch: the request is refused inside an active interval, and an interval starting during the timer cancels it for good, with a notice on the `heating` topic; start and end are announced there too. While the timer runs, an indefinite `Accendi` is refused and `Spegni` is what clears the deadline. Suspending the program never switches off a running timed switch. `ManualHeatingActive` remains the indefinite manual flag, kept in memory only.

`HeatingMonitorDaemon` only observes and notifies, never actuates: boiler state changes, a boiler running longer than `Heating:BoilerAlert:MaxContinuousHours`, the operative temperature leaving `Heating:TemperatureBand`, and stale external sensors all produce topic notifications with one message per episode. The stale and recovery window is `Heating:SensorAlertMinutes` (10 minutes), independent from the 60-second freshness (`TempSensorsToleranceSeconds`) used by the operational average. External sensors can also post an error report (`temperature: null`, `status`, `error`); it is informational, excluded from the average, shown as an error in the panel sensors and announced once per episode.

## Sensor firmware (OTA)

The ESP32 sensor nodes (`esp32_thermal_sensor`, sibling project) read a DS18B20 or an AM2301B (temperature and humidity, I2C), found at runtime by the same firmware image, and update themselves from the Pi. Their `scripts/publish.ps1` builds the firmware and copies `firmware.bin` and `firmware.json` (build, commit, size, sha256) into `firmware/esp32/` in the content root, gitignored and kept across `install.sh`. The build number is the git commit count of the firmware repository. `FirmwareStore` offers a release only while the binary on disk matches the size and SHA-256 of the manifest, so a half-copied file is never handed out.

Updates are a separate channel from the readings, so a node can report temperatures to one server and take updates from another. The node posts its build (`firmware`) and, after a failed update, `otaRejected` to `POST /api/firmware/esp32/check` every few wake-ups and on every boot that is not a deep-sleep wake; the answer carries an `ota` offer (build, size, sha256, download path relative to the same server) when the published build is newer than the running one and is not the rejected one. The node installs into its inactive app slot and must get a reading accepted in the first boot of the new build, otherwise the bootloader rolls back; once confirmed it checks in again at once, which is what triggers the notification. `SensorFirmwareTracker` keeps the last build of each board (keyed by `boardId`) in `db.json` under `SensorFirmware`: a higher build announces the completed update on the `technical` topic with the sensor location and the new build, a new `otaRejected` announces the rollback, and the first report of a board is only a baseline. Notifications are sent in the background so the sensor gets its response at once.

## Notifications

Every notification is routed by topic through `UserDirectory.Subscribers(topic)`; no chat id is hardcoded. `technical` carries system and sensor events, `heating` the boiler and temperature events, `gates` the openings and the access window. Subscriptions are explicit for every user, admins included. `BotHostedService.NotifyTopicAsync` and the `NotifyTopic` extension are the only senders.

On boot `BotHostedService` sends `Ce sto` immediately, before the slower Telegram setup. It sends it again after a Telegram outage of at least `heartbeatTimeout` (three heartbeats); `me so scocciato, me dò` is sent on shutdown when the process ran longer than 10 minutes. `StartupGate` only keeps the monitor quiet until the setup finishes.

## Gate access

`Gates:RateLimit` limits non-admin users to `MaxOpenings` per `WindowMinutes`; `admin` and `gate_controller` are never limited. Openings are consumed on confirmation, not on command invocation. While the shared window is open, `GateAccessService` records who used the gates in `db.json`; `GateAccessExpiryDaemon` notifies those users when the window closes.

Every opening made with `/openauto` or `/openped` is recorded as a `gates` event, whoever did it. The `gates` topic is notified for non-admin openings, `gate_controller` included; admin openings stay silent on Telegram because the admin knows, but they still land in the panel history.

## Database

Single-file JSON database (`db.json`) written to `AppContext.BaseDirectory` on every `Edit()` call, through a temp file plus atomic replace so a power cut cannot truncate it. Reads and clones on every `Data` access. Serialized with System.Text.Json; unknown fields from older files are ignored. No migrations.

## Crypto trading (removed)

The crypto alerts engine was removed entirely together with its NuGet dependencies: no `CryptoClients.Net`, no exchange SDKs, no trading AI tools, no `/trading` command. Do not reintroduce exchange packages unless the engine comes back as an explicit feature.

## AI usage

`UsageTracker` aggregates input, output and cached input tokens per day in `usage.json` (content root, gitignored), fed by every AI response. Each request's cost is computed when it is recorded, using prices and time multipliers fetched from `{AI:Endpoint}models` every 6 hours by `ModelPricing` (config prices act as fallback). `/status` sums the last 7 days and shows the cost as a percentage of `AI:WeeklyBudgetUsd`.

Text goes to `AI:Model` (DeepSeek, text and images only), voice notes and audio files to `AI:AudioModel` (`mimo-v2.6-flash`, which accepts audio on the same zen endpoint). `AiChatClients` holds both and `AiChatService` picks one per message; both carry the same system prompt, tools and cost accounting, and `VideoNote`/photos are still ignored. An empty `AI:AudioModel` disables voice: the bot says so instead of ignoring the message, and a voice note longer than 600 seconds is refused. Voice is downloaded with `GetInfoAndDownloadFile` and converted to MP3 by `AudioTranscoder` through `ffmpeg`: `Microsoft.Extensions.AI` 10.6 maps only `audio/mpeg` and `audio/wav` to an `input_audio` part and drops any other media type from the request without an error, so the conversion is what keeps the audio from vanishing silently. The audio request carries no reasoning effort, because the audio model advertises no effort levels. `ModelPricing` prices the audio call with the `AI:Model` text prices, so its cost is an estimate. `install.sh` installs `ffmpeg` with `apt-get` when it is missing, after the `--auto` no-op exit so the two-minute check stays quiet.

## Formatting

CSharpier (`.csharpierrc.json`): printWidth 140, tabWidth 4, no tabs.

## Deployment

`install.sh` is the single deployment command: `sudo ./install.sh [--auto|--check|--dry-run] [--branch NAME|--ref SHA] [--no-pull] [--force] [--user NAME]`. It defaults to `release`, fetches and resets, re-executes itself when the release changed `install.sh`, builds fresh into `build.next` as the repository user, installs units, scripts and sudoers, writes `.install-state`, stops the service once, swaps `build.next` into `build`, starts once, waits for `/api/health` and rolls back to `build.old` on failure. Runtime files are preserved. `--no-pull` builds the current checkout; `--force` discards dirty tracked changes; a dirty worktree is refused otherwise. `patch.sh` no longer exists.

Systemd watchdog polls `GET /api/health` every 10 minutes; restarts the service if it fails. It passes `X-Api-Token` when `API_TOKEN` is set in `.env`.

`uninstall.sh` removes the six systemd units with their drop-ins, the updater sudoers rule, the generated scripts and `build/`. `--purge` also deletes `.env` and the runtime files, `--delete-repo` removes the checkout, `--dry-run` prints the actions. It never removes `cage`, `cog` or the system user.

## Runtime state location

`db.json`, `users.json`, `usage.json` and `panel.db` live at `IHostEnvironment.ContentRootPath`, which is the repository root because `run.sh` starts the app from there. The first start migrates a copy found inside the publish folder (`build/`), so replacing the publish folder on update never destroys runtime state.

## Auto update

`release` is a fast-forward-only branch. The CI job `promote-release` moves it to the verified `main` commit only after the Release build and the tests pass, and refuses when `release` contains commits that are not in `main`. The workflow runs on pushes to `main` and on pull requests, so pushing `release` does not re-trigger it.

`install.sh` installs `poderebot-update.service` + `poderebot-update.timer`, which runs `install.sh --auto` every `UPDATE_INTERVAL` (default 2 minutes) as root, plus `/etc/sudoers.d/020-poderebot-update` and `.install-state` with the fingerprints of `install.sh` and the installed units.

`--auto` fetches `release`, re-executes the new `install.sh` when it changed, installs changed units and sudoers, and builds only when the running build SHA (`version.json`) or the installation differs from the target. A no-op run still writes `lastRunUtc` in `update-state.json`, so `Ultima verifica` in the panel always moves. `version.json` carries the built SHA and UTC build time; `UpdateStateStore` reads it first from `AppContext.BaseDirectory` and then from the content root, falling back to the camelCase `update-state.json`. The panel shows the SHA as `Versione`, the build time as `Aggiornato` and the last run as `Ultima verifica`.

The deploy core is the generated `update.sh` (called with `--no-lock` while `install.sh` holds the lock). It builds beside the running service, stops the watchdog timer, swaps `build` with `build.old`, restarts, checks `/api/health` and rolls back the build and SHA on failure. A failed SHA is recorded and not retried automatically; the manual `install.sh` forces a retry. `install.sh --check` reports running and target SHAs and writes the check date.

## Hardware

`hardware/` carries the electrical design of the interface board: one self-contained folder per board revision (`rev-a/` … `rev-d/`, each with its KiCad 10 project, scripts, fab files, case and docs), the documents shared by all revisions in `docs/`, shared tools in `scripts/`, and the ESP32 probe-node case in `sensore-esp32/`. Read `hardware/README.md` first: it names the current revision, which is **rev D**. A superseded revision is never edited; fixes go into a new revision folder.

The board is a HAT stacked on the Pi 3 B+ through a 2x20 socket, with six soldered Finder 32.21 relays driven by a TBD62083APG (DMOS, pin-compatible with the ULN2803A symbol in the schematic; the Darlington drop left the 3.9 V coils without margin), active high. Placement and routing are generated by `kicad/layout.py` and `kicad/route.py` in each revision folder; the PCB is never edited by hand. Purchase fields live in `kicad/mpn.json` and are written into the schematic with the `bom` skill; the board must never carry mains. Since rev D the silkscreen and net names are generic (`K1_NO`, `OC1`, `SIG`…), and the farm usage of each terminal lives in `rev-d/pinout.md`. The boiler's on/off thermostat input (X2M 5-6) measured 260 V DC and never goes on the board: K4/J5 either close the boiler's low-voltage OpenTherm input X1M 3-4 (mode A), or through jumpers J7.1→J5.2 and J5.1→J7.5 switch 5 V to a DIN interface relay in the mains wall box (mode B, ADR-006), or J10 drives an external relay module from GPIO18 through R9, fitted only for that case (mode C). `Pins:Heating` is unchanged. It is SELV only (5 V, 3.3 V, dry contacts): the 230 V for the garden lights stays in a separate wall box reached by a 5 V control cable. `hardware/rev-d/pinout.md` is the single source of truth for the pin map and must stay aligned with `Pins` in `appsettings.json`.

```powershell
$py = 'C:\Users\matteo\AppData\Local\Programs\KiCad\10.0\bin\python.exe'
pwsh hardware/rev-d/scripts/build.ps1 -Erc -Netlist             # schematic check and netlist
& $py hardware/rev-d/kicad/layout.py; & $py hardware/rev-d/kicad/route.py
pwsh hardware/rev-d/scripts/build.ps1 -Drc -Gerbers -Svg -Step -Bom
pwsh hardware/scripts/diagrams.ps1                              # block diagram SVG from Graphviz
```

KiCad's pcbnew Python API: never call `GetWidth()` on a via without a layer argument (`GetWidth(pcbnew.F_Cu)`); without it KiCad opens a modal assert dialog that freezes the process.

## What is NOT here

- CI runs `dotnet build -c Release` and `dotnet test` on every push (`.github/workflows/ci.yml`)
- No CD: deployment is through `install.sh` (manual or timer `--auto`)
- No code generation, no migrations, no build artifacts to commit
- No monitoring, no structured logging export
