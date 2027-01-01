# components/

The layer and loop rules, and `device_logic`, are in the root `CLAUDE.md`; this file is the detail of each
other app component.

- `components/lcd/` (L1) — this app's text display, composed from the L0
  parts below. Every call returns `esp_err_t`; it never retries or aborts
  (policy belongs to the logic layer). The layout (`lcd_layout.c`) is a pure core.
  On the cellular build it drives the 3.12" SSD1322 OLED instead (`lcd_oled.c`, FSD
  FR-35.16: six rows of 6 × 10 cells, `lcd_oled_layout.c` pure) through the shared `ssd1322`.
  Until the SSD1322 arrives, the bench build `sdkconfig.standin` (FR-35.22, never released)
  draws them on the 1.3" OLED on the sensor bus at 0x3C instead (`lcd_standin.c`, joining the
  bus's I2C controller; `lcd_standin_core.c` pure).
  The cellular build's optional 4.2" e-paper (FR-35.15, FR-35.24) is `lcd_epaper.c` over the
  shared `ssd1683` on the OLED's SPI2 lines (its own CS, BUSY, RST): its pure layout and
  refresh rule in `lcd_epaper_layout.c` (lines 1 – 5 in 12 × 24, line 6 and the status block
  in 8 × 16; a full refresh first, partial ones at most every 5 s, sent by `lcd_flush` each
  tick), and the sleep screen (`lcd_final`) before the controller's deep sleep. `lcd_cell.c`
  draws a window on the panel `lcd_use` names; which one is `device_logic`'s
  `dl_display_choose` (FR-35.2), from the panels `lcd_detect` finds (FR-35.25: the e-paper by its
  BUSY pulse, the OLED by a 10 kΩ on its CS) whose `epaper` and `oled` settings, kept with the
  modem's in `uplink`, are `on`.
- `components/setup_check/` (L1) — the setup check (FSD §24): the pending mark
  in NVS and the keys that end the hold (user key GPIO 21, BOOT GPIO 0); `setup_check_core.c` is the pure debouncer.
  When to hold is `device_logic`'s `dl_hold_step`.
- `components/web_log/` (L1) — the `web:` serial log lines (FSD §7); `web_log_format.c` is the pure core.
  On the cellular build every line is also noted for the e-paper's status block (FR-35.24,
  `web_log_status.c` pure), kept in RTC memory.
- `components/weather/` (L1) — the BME280 task's readings and period averages (FSD §23): kept in RTC
  memory, shown on line 4, logged (L21/L22), served at `/api/readings`;
  `weather_core.c` is the pure core. The sensor driver is `shared/components/bme280/`.
- `components/history/` (L1) — the reading history (FSD §27): each kept reading (24 bytes) appended to the
  `history` partition (2 MB) through the shared `flash_ring`, an old 16-byte history erased once (L36), served as CSV at `/api/history`
  (`?from=&to=` dates) and paged over BLE; `history_core.c` is the pure core.
- `components/loop/` (L1) — the 4-20 mA loop input (FSD §29): settings in NVS, the
  GPIO 3 supply (also the isolator's VCC1), the loop ADS1115 on its own bus (I2C port 1, GPIO 15/16; shared
  `ads1115`, scaled by shared `loop420`) read after
  each BME280 reading through `weather_set_ext`; `loop_core.c` is the pure core (settings,
  L34/L35). Its value is add-on slot 2 of §29.2: a float (NaN for none) in every reading,
  average, history record, `ext` in `/api/readings`, line 6, the summary and the §28 verdict;
  an add-on that is off shows nowhere.
- `components/sampling/` (L1) — sampling setups (FSD §28): the selection (`std`, `fine`, `slow`,
  `custom`, plus the `quick`, `cycle` and `gps` tests, `gps` the FR-33.20 search) from the portal form or a BLE write, kept in NVS;
  the run of tests in RTC memory; `sampling_core.c` is the pure core (selection, test progress,
  verdict, L32/L33). The double press of the user key is `setup_check_core`'s `sk_taps_sample`.
- `components/summary/` (L1) — the summary email (FSD §25): mail settings from
  the portal form in NVS, the due rule, the message (`summary_core.c` pure), sent
  through the shared `mail_tx`; a timer wake starts WiFi only for a due summary.
- `components/notify/` (L1) — push alerts (FSD §31): ntfy settings from the portal form or a BLE
  write in NVS, the condition state (limits with hysteresis, failures, one retry) in RTC memory,
  titles and bodies (`notify_core.c` pure), sent through the shared `ntfy_tx`; a timer wake starts
  WiFi only for due alerts or a due summary.
- `components/uplink/` (L1) — the cellular uplink (FSD §33): the §33.3 settings from the
  portal form or a BLE write and the GPS place in NVS, and the Notecard requests (setup,
  `note.add`, `card.time`, location) over the shared `notecard` (Blues' note-c, vendored) on
  the BME280's bus; `uplink_core.c` is the pure core (settings, which path each send takes,
  the `alert.qo` and `mail.qo` bodies, the clock and GPS steps, notes of at most 100
  readings, line 6 during the search). With `uplink` `cell`, alerts and email go out as
  notes and a timer wake never starts WiFi; the ThingsBoard notes wait for §32.
- `components/rtc_clock/` (L1) — the optional hardware clock (FSD §39): the shared `rv8803`
  on the sensor bus, read at boot to set the clock (L20 `src=rtc`, a sync for FR-22.3),
  written after every network sync and the phone's time (the BLE page's `control` `time=`,
  L20 `src=phone`), its drift logged and trimmed (L55); `rtc_clock_core.c` is the pure core.
  With no RTC answering, nothing changes and nothing is logged.
- `components/board/` (L0) — the build-time board choice (`CONFIG_APP_BOARD_*`, FSD §35,
  FR-35.5, §40, FR-40.1) and `board.h`, the pins and buses this app wires on each board. On the
  FeatherS3D the BME280 and the loop share the switched bus (I2C2, LDO2 on GPIO 39, FR-40.3) and the
  RTC, the Notecard and the board's MAX17048 the always-on bus (I2C1); it shows its lines on the
  cellular build's e-paper or OLED through a switched supply (FR-40.4, in `lcd_cell.c`).
- `components/modem_link/` (L1) — the cellular build's link over the Waveshare board's SIM7670G
  (FSD §35): the shared `sim7670`, its supply switched on by GPIO 21 (the board's 4G switch off),
  an attach with the network lock (LTE Cat-1 has no PSM), PPP as the default route for the
  existing senders, then `AT+CPOF` and the supply cut (FR-35.23); the network's time after
  registering and the GPS search with the modem's GNSS (LTE off while it runs). The project's
  `CMakeLists.txt` keeps it, `sim7670`, `sim7080` and `max17048` out of the T-Display build; `main`
  links it only with the Waveshare board.
- `components/settings_card/` (L1) — settings from microSD on the cellular build (FSD
  FR-35.4, FR-35.19, FR-35.20): on a boot that is not a timer wake, the always-powered slot
  mounted, `/settings.txt` read and applied as a BLE `settings` write, `/settings.done` without
  secrets and `/settings.result` written, unmounted; `settings_card_core.c` is the pure core
  (the file as the BLE body, the `.done` text).
- `components/ble_settings/` (L1, pure) — BLE setup (FSD §26): what a `settings`
  write means in each window (absent secrets keep the stored ones in a key
  window), the `settings` read without secrets, the field rules the page checks
  (`bset_form`), and `info`. The transport is the
  shared `ble_setup`; when a window opens and closes is `device_logic`'s
  `dl_ble_step`.
