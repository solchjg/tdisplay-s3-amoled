"""Host tier: the FeatherS3D low-power build's pins and power steps (FSD §40).

Reads board.h's FeatherS3D block, the merged sdkconfig fragments and the
sources that switch the two supplies, so a moved pin or a supply step out of
order fails here before the bench.
"""

import ast
import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]


def board(name):
    h = (ROOT / "components/board/include/board.h").read_text()
    fs3 = h.split("#if CONFIG_APP_BOARD_FEATHERS3", 1)[1].split("#elif", 1)[0]
    defs = dict(re.findall(r"#define (BOARD_\w+) (\S+)", fs3))

    def value(n):
        v = defs[n]
        return value(v) if v in defs else int(v.strip("()"))
    return value(name)


def config(*fragments):
    values = {}
    for f in fragments:
        for line in (ROOT / f).read_text().splitlines():
            m = re.match(r"CONFIG_(\w+)=(.*)", line)
            if m:
                values[m.group(1)] = m.group(2)
    return values


def body(path, signature):
    src = (ROOT / path).read_text()
    return src.split(signature, 1)[1].split("\n}\n", 1)[0]


FS3 = ("sdkconfig.defaults", "sdkconfig.feathers3")


# TC-FS3-01 · FR-40.1, §40.2: the board chosen at build time, its key on GPIO 1
def test_board_chosen_and_key_on_gpio_1():
    c = config(*FS3)
    assert c["APP_BOARD_FEATHERS3"] == "y"
    assert c["SETUP_CHECK_KEY_GPIO"] == "1"
    assert c["DEEP_SLEEP_WAKE_GPIO"] == "1"
    assert "APP_BOARD_FEATHERS3" not in config("sdkconfig.defaults")


# TC-FS3-01 · §40.2: the two buses and what each carries
def test_buses():
    assert (board("BOARD_ALWAYS_SDA"), board("BOARD_ALWAYS_SCL"), board("BOARD_ALWAYS_PORT")) == (8, 9, 0)
    assert (board("BOARD_SENSOR_SDA"), board("BOARD_SENSOR_SCL"), board("BOARD_SENSOR_PORT")) == (16, 15, 1)
    for part in ("CLOCK", "NOTECARD", "GAUGE"):  # I2C1, always on
        assert board(f"BOARD_{part}_SDA") == 8 and board(f"BOARD_{part}_PORT") == 0
    assert board("BOARD_LOOP_SDA") == 16 and board("BOARD_LOOP_PORT") == 1  # I2C2, switched
    assert board("BOARD_SENSOR_SUPPLY") == 39 and board("BOARD_SENSOR_SUPPLY_MS") == 10
    assert board("BOARD_LOOP_SUPPLY") == 18
    assert board("BOARD_HAS_MODEM") == 0 and board("BOARD_HAS_NOTECARD") == 1


# TC-FS3-01 · §40.2: the displays on SPI2 and their supply's CTRL
def test_display_pins():
    assert (board("BOARD_OLED_SCK"), board("BOARD_OLED_MOSI")) == (36, 35)
    assert (board("BOARD_OLED_CS"), board("BOARD_OLED_DC"), board("BOARD_OLED_RST")) == (11, 6, 12)
    assert (board("BOARD_EPD_CS"), board("BOARD_EPD_BUSY"), board("BOARD_EPD_RST")) == (5, 10, 7)
    assert board("BOARD_DISPLAY_SUPPLY") == 17
    assert board("BOARD_ANTENNA_SELECT") == 41
    assert board("BOARD_LED") == -1


# TC-FS3-02 · FR-40.3: LDO2 on before the clock and the first reading, off
# (and held) before deep sleep
def test_switched_bus_on_before_readings_off_in_sleep():
    main = body("main/app_main.c", "void app_main(void)")
    assert main.index("sensor_supply_on();") < main.index("rtc_boot(")
    assert main.index("sensor_supply_on();") < main.index("take_reading();")
    assert "deep_sleep_on_prepare(sensor_supply_off_cb, NULL)" in main
    on = body("main/app_main.c", "static void sensor_supply_on(void)")
    assert on.index("gpio_set_level(BOARD_SENSOR_SUPPLY, 1)") < on.index("BOARD_SENSOR_SUPPLY_MS")
    off = body("main/app_main.c", "static esp_err_t sensor_supply_off_cb(void *arg)")
    assert off.index("gpio_set_level(BOARD_SENSOR_SUPPLY, 0)") < off.index("gpio_hold_en(BOARD_SENSOR_SUPPLY)")
    assert "gpio_deep_sleep_hold_en()" in off


# TC-FS3-03 · FR-40.4, FR-40.5, FR-40.8: the display supply on before the
# detection with its 100 ms wait, every line an input before it goes off, and
# never on a timer wake
def test_display_supply_steps():
    cell = "components/lcd/lcd_cell.c"
    on = body(cell, "static void supply_on(void)")
    assert on.index("supply_ctrl(1)") < on.index("pdMS_TO_TICKS(100)")
    off = body(cell, "static void supply_off(void)")
    for line in ("OLED_SCK", "OLED_MOSI", "OLED_CS", "EPD_CS", "OLED_DC", "OLED_RST", "EPD_RST"):
        assert f"BOARD_{line}" in off
    assert "GPIO_PULLUP_DISABLE" in off and "GPIO_PULLDOWN_DISABLE" in off
    assert off.index("gpio_config(&in)") < off.index("supply_ctrl(0)")
    detect = body(cell, "void lcd_detect(")
    assert detect.index("supply_on()") < detect.index("oled_present()")
    sleep = body(cell, "esp_err_t lcd_sleep(void)")
    assert sleep.index("epaper_sleep()") < sleep.index("supply_off()")
    choose = body("main/app_main.c", "static void display_choose(void)")
    assert "wake != DL_WAKE_TIMER" in choose


# TC-FS3-04 · FR-40.6: the analog (GPIO 18) and serial (GPIO 33) supplies low
# from boot, before the loop is set up, and held low through deep sleep
def test_field_supplies_off_in_sleep():
    assert board("BOARD_LOOP_SUPPLY") == 18 and board("BOARD_SERIAL_SUPPLY") == 33
    main = body("main/app_main.c", "void app_main(void)")
    assert main.index("field_supplies_off();") < main.index("addons_setup();")
    boot = body("main/app_main.c", "static void field_supplies_off(void)")
    assert boot.index("gpio_hold_dis(") < boot.index("gpio_set_level(FIELD_SUPPLY[i], 0)")
    src = (ROOT / "main/app_main.c").read_text()
    assert "FIELD_SUPPLY[] = {BOARD_LOOP_SUPPLY, BOARD_SERIAL_SUPPLY}" in src
    off = body("main/app_main.c", "static esp_err_t sensor_supply_off_cb(void *arg)")
    assert off.index("gpio_set_level(FIELD_SUPPLY[i], 0)") < off.index("gpio_hold_en(FIELD_SUPPLY[i])")
    assert off.index("gpio_hold_en(FIELD_SUPPLY[i])") < off.index("gpio_deep_sleep_hold_en()")


# TC-FS3-04 · FR-40.3: the loop shares the switched bus with the BME280 here,
# so a loop reading leaves the bus's pins with the I2C controller
def test_loop_keeps_the_shared_bus():
    fb = body("components/loop/loop.c", "static esp_err_t float_bus(void)")
    assert fb.index("#if BOARD_LOOP_PORT == BOARD_SENSOR_PORT") < fb.index("return ESP_OK;") < fb.index("gpio_config(")


SUPPLY_DRIVERS = ["components/lcd/lcd_cell.c", "commissioning/fs3-survey/main/main.c",
                  "commissioning/ws-epaper-probe/main/main.c", "commissioning/feathers3-probe/main/main.c"]


# TC-FS3-06 · FR-40.4: the carrier's TPS22917 latches through its own output,
# which takes about 4 ms to rise and longer to discharge, so CTRL is driven for
# 50 ms before it floats. A 10 ms delay is one 100 Hz tick: 0 to 10 ms.
@pytest.mark.parametrize("path", SUPPLY_DRIVERS)
def test_display_supply_held_until_it_latches(path):
    ctrl = body(path, "static void supply_ctrl(int level)")
    held = ctrl.split("gpio_set_level(", 1)[1].split("GPIO_MODE_INPUT", 1)[0]
    ms = re.search(r"(?:pdMS_TO_TICKS|wait_ms)\((\d+)\)", held)
    assert ms and int(ms.group(1)) >= 50


def carrier_pins():
    """{net: GPIO} from the carrier's netlist.py: the Feather's two headers."""
    src = (ROOT / "hardware/fs3-survey-carrier/netlist.py").read_text()
    env = {"GND": "GND", "V33": "+3V3", "LDO2": "+3V3_LDO2", "VBAT": "VBAT"}
    lists = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "").startswith("FEATHER_"):
            lists[node.targets[0].id] = [env[e.id] if isinstance(e, ast.Name) else e.value
                                         for e in node.value.elts]
    pins = {}
    for side in ("LONG", "SHORT"):
        nets, names = lists[f"FEATHER_{side}"], lists[f"FEATHER_{side}_PIN"]
        assert len(nets) == len(names)
        pins.update({net: int(name[2:]) for net, name in zip(nets, names) if name.startswith("IO")})
    return pins


# TC-FS3-07 · §40.2: the survey carrier's nets land on the pins the build uses
def test_carrier_matches_the_build():
    pins = carrier_pins()
    for net, name in {"DISP_CTRL": "DISPLAY_SUPPLY", "ANA_EN": "LOOP_SUPPLY", "SER_EN": "SERIAL_SUPPLY",
                      "SCK": "OLED_SCK", "MOSI": "OLED_MOSI", "IO11": "OLED_CS", "IO12": "OLED_RST",
                      "EPD_DC": "OLED_DC", "EPD_CS": "EPD_CS", "EPD_RST": "EPD_RST", "EPD_BUSY": "EPD_BUSY",
                      "SDA1": "ALWAYS_SDA", "SCL1": "ALWAYS_SCL"}.items():
        assert pins[net] == board(f"BOARD_{name}"), net
    assert pins["KEY"] == int(config(*FS3)["SETUP_CHECK_KEY_GPIO"])


# TC-FS3-07 · the same for the site survey, which also uses the card and the key's LED
def test_carrier_matches_the_survey():
    src = (ROOT / "commissioning/fs3-survey/main/main.c").read_text()
    survey = {k: int(v) for k, v in re.findall(r"#define (\w+) (\d+)\b", src)}
    pins = carrier_pins()
    for net, name in {"DISP_CTRL": "PIN_SUPPLY", "SCK": "PIN_SCK", "MOSI": "PIN_MOSI", "MISO": "PIN_MISO",
                      "SD_CS": "PIN_SD_CS", "EPD_CS": "PIN_CS", "EPD_DC": "PIN_DC", "EPD_RST": "PIN_RST",
                      "EPD_BUSY": "PIN_BUSY", "KEY": "PIN_KEY", "KEY_LED": "PIN_KEY_LED", "IO0": "PIN_BOOT",
                      "SDA1": "I2C1_SDA", "SCL1": "I2C1_SCL"}.items():
        assert pins[net] == survey[name], net


# TC-FS3-08 · on the carrier the probe's pin walk is off by default: it would
# switch the add-on boards' supplies and drive against the serial isolator
def test_probe_walk_off_on_the_carrier():
    k = (ROOT / "commissioning/feathers3-probe/main/Kconfig.projbuild").read_text()
    carrier = k.split("config PROBE_CARRIER", 1)[1].split("\nconfig ", 1)[0]
    assert "default y" in carrier
    walk = k.split("config PROBE_WALK_S", 1)[1].split("\nconfig ", 1)[0]
    assert walk.index("default 0 if PROBE_CARRIER") < walk.index("default 8")
