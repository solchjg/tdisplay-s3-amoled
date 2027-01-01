# Commissioning programs

Bring-up and hardware-check programs (FSD Phase 2 and the later commissioning
phases), each a standalone ESP-IDF project built by `.github/workflows/commissioning.yml`.
None of them is ever released.

- `{forward-path,lcd-probe,wifi-probe,button-probe}/` — Phase 2 bring-up programs.
- `notecard-probe/` — the Notecard bring-up (FSD §33, Phase 15: bus, version, transport, note timing, optional sync and GPS).
- `sat-probe/` — the satellite trial (no FSD section yet): the pure `sat_day` packer of the compact `day.qo` note (24 hourly loop averages, 57 bytes), the Notehub route's `route.jsonata`, `tools/sat_ref.py` (reference decoder and sample-data generator, which also writes `main/sample_days.h`) and the program that sends those days through the Notecard over `cell` or `ntn` (Skylo), showing each step on the AMOLED (the `ntn` build waits for a key press before it sends, for a run on batteries outdoors), held together by `tests/host/test_sat_day.py`.
- `feathers3-probe/` — the FeatherS3D's hardware check (FSD §40, Phase 21: chip, MAC and PSRAM in the package (none, so GPIO 33 – 37 are free), both STEMMA buses and the MAX17048, LDO2 switched by GPIO 39, the user key, the pin walk and the sleep current; by default also the survey carrier's pull-ups, latching display supply, analog board and key LED, with the pin walk off: turn `PROBE_CARRIER` off for a bare board).
- `rtc-probe/` — the hardware clock check (FSD §39: found, flags, rate over 24 h, trim direction).
- `loop-probe/` — the 4-20 mA loop hardware check (FSD §29, run before its bench tests).
- `ws-probe/` — the Waveshare SIM7670G board's hardware check (FSD §35, Phase 17: chip and MAC, the sensor bus and fuel gauge, microSD and card detect, the modem over UART 1 with its GPIO 21 supply, GNSS, the off-board key, the pin walk and the sleep current, `docs/Method/project/ws-probe.md`).
- `oled-probe/` — the 1.3" OLED stand-in alone on the Waveshare board (FR-35.22): every 3 s an I2C scan of GPIO 15/16 in both pin orders and a test pattern on a panel at 0x3C/0x3D, the modem kept off.
- `ws-epaper-probe/` — the Waveshare 4.2" e-Paper Module (V2, SSD1683) on the Waveshare board (§36): a full refresh, five timed partial refreshes and the controller's deep sleep every 30 s, the modem kept off.
- `fs3-epaper-probe/` — the same program with the FeatherS3D's pins (§40.2), BUSY also read with each pull to tell an open line from a driven one.
- `fs3-oled-probe/` — `oled-probe`'s program for a 0.96" Qwiic OLED on the FeatherS3D's switched socket I2C2 (LDO2 on GPIO 39): scan, the three test patterns, then the panel and LDO2 off and 60 s of deep sleep for the sleep current.
- `fs3-epd213-probe/` — `ws-epaper-probe`'s program for Waveshare's 2.13" e-Paper HAT (V3, 250 × 122, SSD1680) on the FeatherS3D's e-paper pins, drawn in landscape with a corner mark, driven with Waveshare's V3 sequence (software full and partial waveforms), then a "Sleeping" page, its lines made inputs and its supply (the Pololu switch, GPIO 17) cut for 60 s of deep sleep.
- `fs3-survey/` — a site survey for a field demo on the FeatherS3D (no FSD section; its Waveshare successor is FSD §43, draft): on a power-up or reset a Bluetooth setup window (the shared `ble_setup`, `FS3-…`, passkey on the panel; site, satellite on/off, GPS and satellite limits and the screen, kept in NVS), then GPS, the network the Notecard registers on, the satellite check, the BME280 and both batteries; the result on the 2.13" e-paper or the 1.3" OLED on I2C2 (the `display` setting), a line in `/survey.csv` on the microSD, then deep sleep until a key press, which skips a step while surveying (`survey_core.c` pure: carrier names, the screen and CSV lines, the settings, held by `tests/host/test_survey_core.py`).
- `ws-lcd-probe/` — the Waveshare 1.9" LCD module (170 × 320, ST7789) on the Waveshare board through the shared `st7789`'s SPI mode, on SPI2 beside the OLED on the e-paper's cable (CS 3, RST 20, BL 1; CS 19 and RST, BL on 3V3 by menuconfig) (no FSD section: the panel is for another project): timed fills, a frame with corner marks, colour bars, a moving box's frame rate, the modem kept off.
- `modem-probe/` — the LTE-M modem evaluation on a LilyGO T-SIM7080G-S3 (no FSD section yet, `docs/Method/project/lte-m-modem.md`).
- `epaper-probe/` — the e-paper bring-up on an Elecrow CrowPanel ESP32 E-Paper 4.2" (SSD1683 panel, Qwiic bus, sleep current; no FSD section yet, `docs/Method/project/crowpanel-epaper.md`).
- `common/oled/` — the modem probe's SSD1306 status screen.

Doc paths are from the repository root. The LoRaWAN site survey for the Heltec lives in `solchjg/lora`.
