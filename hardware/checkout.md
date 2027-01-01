# Checkout: the carrier, the analog board and the serial board

What to check on the three boards ([README](README.md)) when they arrive, in order:
the bench set up, receiving inspection, the boards unpowered, each board powered alone,
isolation, the FeatherS3D and the Notecarrier-X moved onto the carrier, the add-on boards
on the bench, then the sleep current. A board passes a step before it goes on to the
next one.

**The carrier alone** needs only its own rows of steps 0, 1, 3 and 4, then steps 6 and 8.
The analog and serial boards (steps 2, 5 and 7) can wait; leave J12 and J13 empty until
they pass step 5. Record each result in the boxes and in the board's notes. Draft
FSD §40.2's changes ([below](#after-checkout)) only once every step has passed.

Bench equipment: a current-limited bench supply, a multimeter with a µA range, a 500 V
insulation tester, a scope (or a logic analyser) for the serial line, a 4-20 mA
calibrator, a 0 – 5 V reference, a loupe or microscope, isopropyl alcohol.

## 0. Set up the bench

- [ ] The testbench Pi powered and on the network: `http://192.168.2.230:8080` opens from the
      computer that will flash.
- [ ] The FeatherS3D, still in its old wiring, on its slot's USB data cable. The slot shows
      an ESP32-S3 with MAC `44:1B:F6:DC:A3:78`; do not flash a slot showing another MAC.
- [ ] Images built from the commit that holds this page: `feathers3-probe`, `fs3-epd213-probe` and
      `fs3-survey` from the `Commissioning aids` workflow, the FeatherS3D build from `Build
      Firmware`. Older images drive the display supply for one tick (0 – 10 ms), too short for
      the carrier's switch: do not use them on the carrier.
- [ ] **Baseline.** In the old wiring, run `fs3-survey` once where the Notecard has signal. Keep
      its serial log, `/survey.csv` from the card and its Bluetooth settings: step 6 compares
      with them.
- [ ] Ready: the bench supply, the meter, a straight 8-way PH lead for the e-paper, Qwiic leads,
      four M2.5 posts of 10 mm or more, two jumpers for J26.

## 1. Receiving inspection (every board)

- [ ] Rev A on the silk; the count ordered (the minimum order, usually 5).
- [ ] Each fitted part's marking matches `fab/bom.csv`. List each substitute below with its
      maker, part number and datasheet, then check it against what the design needs from it.
- [ ] Under the loupe: each part inside its silk outline, no bridges, every joint wetted, no
      tombstoned or lifted ends, no solder balls.
- [ ] The 5 mm isolation gap on the analog and serial boards is clear of solder, flux and
      debris on both sides. Clean it with isopropyl alcohol either way.
- [ ] Photograph both sides of one board of each kind for the record.

## 2. The serial board: PCBWay's assembly photos

PCBWay's photos of the serial board show these. Settle each one on the received board
before it is powered.

| # | Part | What the photos show | Check on receipt | Passes when |
|---|------|----------------------|------------------|-------------|
| S1 | U2 | A RECOM **RKZ-0505D/HP** in place of the XP Power IH0505S-H | Its pins: RECOM's 1 +Vin, 2 −Vin, 5 −Vout, 6 Com, 7 +Vout sit where the footprint's pads 1, 2, 4, 5, 6 are (+Vin, −Vin, −Vout unconnected, GNDI, V5I), so it fits if it is the right way round. Its dot is at pad 1 (the square pad) | Dot at pad 1; V5I measured in step 4 |
| S2 | U2 | The RKZ's load regulation is 15 % max from 10 to 100 % load (5 V output); the IH's is ±10 % from 20 to 100 %. Unregulated, it rises at light load. The sensor draws about 68 mA (a third of 200 mA) and −5 V carries nothing | V5I with no sensor and with the MB7569 fitted (step 4) | V5I ≤ 5.5 V in both: the MB7569's and the ISO1642 side 2's limit |
| S3 | U2 | RECOM rates the /HP at 4 kVDC tested for 1 s and 2 kVAC rated for 1 min; C-40.6 asks for 3 kV for 1 minute | Read the rating against C-40.6 (the IH -H's duration is also open, [Before ordering](../docs/Method/project/fs3-survey-carrier.md#before-ordering) item 6). Do not hipot the board to settle it | Your decision: accept the part, or order IH0505S-H |
| S4 | D3 (PESD5V0S1BA, "E6") | Turned about 20° and moved out of its outline; one end looks lifted | Reflow it square. Continuity from each end to its pad's net (STX, GNDI) | Both ends soldered, inside the outline |
| S5 | C8 (10 µF, beside D2) | One terminal dull, greenish | Clean; reflow if it is not wetted | A bright, concave fillet |
| S6 | Q1 ("X1YL") | A solder spike past the tab-side pin. Its marking is not the AO3401A's | Identify the part. No short from the spike to a neighbouring track or via | A P-MOSFET with V<sub>GS(th)</sub> well under 3 V, −20 V or more V<sub>DS</sub>, SOT-23 G-S-D; no short |
| S7 | Q2 ("1AM", MMBT3904) | A solder blob on its single pin (collector, Q1G) | No short to the nearby track | No short |
| S8 | U1 ("A286b7") | The marking is not the one in the BOM's name | Identify the part. V5 in step 4 | V5 4.6 – 4.8 V (0.6 V × (1 + 680k / 100k) = 4.68 V) |
| S9 | U5 pin 1 (ISO1642) | The lead looks bent or smeared | Coplanar with the others; no bridge to pin 2 | Flat, no bridge |
| S10 | D2 (SMAJ6.0CA) | Marked with Littelfuse's logo, "W6" and a date code | Its marking code against Littelfuse's SMAJ table | SMAJ6.0CA (bidirectional, 6.0 V) |

No photos of the analog board or the carrier were seen. On receipt, check whether PCBWay
substituted the analog board's IH0512S-H too (RECOM's RKZ-0512D/HP fits the same pads the
same way as S1). If it did, run S1 and S3 for it, and check that V24 (its +12 V to −12 V)
stays under 28 V at light load: D2 and D3 (SMBJ28CA) start to conduct above that, and
the LM317L is rated for 40 V input to output.

## 3. Unpowered (every board)

With the meter on resistance, then on diode test:

- [ ] **Carrier:** no short between 3V3, LDO2's 3V3, VSW, VBAT and GND. F1 reads under 1 Ω.
      D3 and D4 (BAT43W) conduct from RST and GPIO 0 towards the bench pins only.
- [ ] **Analog board:** no short between VBAT, VSW, V5 and GND on the board side, nor
      between V24, V33I and GNDI on the field side. D1 (SS14) conducts from SW to V5.
- [ ] **Serial board:** no short between VBAT, VSW, V5 and GND, nor between V5I and GNDI.
      D1 as on the analog board. INB (U5 pin 12) reads about 100 kΩ (R16) to GNDI.
- [ ] **Both add-on boards:** open circuit between every board-side point and every
      field-side point, on the meter's highest range.

## 4. Each board powered alone

A bench supply at 3.7 V, limited to 300 mA, stands in for the LiPo.

**Carrier,** before the Feather goes in:

- [ ] With 3.3 V applied at J15 pin 4, VSW reads 0 V.
- [ ] Pulling J1 pin 5 (GPIO 17) briefly to 3V3 turns VSW on, and it stays on. Pulling
      it to GND turns VSW off, and it stays off. Repeat 10 times.
- [ ] RST and GPIO 0 (J1 pins 1 and 3) read about 3.3 V through R10 and R11, with nothing on J14.
- [ ] With jumpers on J26 1 – 2 and 3 – 4, each battery socket's pin 2 reaches its
      board's socket; without them, it does not.
- [ ] With the shared battery: J27 pin 2 reads the Feather's battery voltage and pin 1
      reads GND. Check the lead's polarity with a meter before it goes onto the
      Notecarrier header.

**Analog board,** the supply on J1's VBAT and GND, EN on a jumper to VBAT or GND:

- [ ] EN to GND: VSW and everything on the field side read 0 V; the supply's current is
      under 1 µA (on the meter's µA range).
- [ ] EN to VBAT: V5 about 5.1 V, V24 to GNDI about 24 V, V33I about 3.25 V. The
      switch-on does not trip the supply's 300 mA limit. Record the supply current.
- [ ] Short the loop terminals (J2) through an ammeter and trim RV1 to 25 – 30 mA. Do the
      same at the probe's PV terminal (J3) with RV2, trimmed to about 25 mA.
- [ ] Both shorted at once (C-40.10): V24 stays above 22 V and V33I at 3.25 V.
- [ ] Repeat V5, V24 and V33I at 3.3 V and at 4.2 V on VBAT (a flat and a full cell).

**Serial board,** set up the same way on J1:

- [ ] EN to GND: VSW and V5I read 0 V; the supply's current is under 1 µA.
- [ ] EN to VBAT: V5 4.6 – 4.8 V (S8). V5I with nothing on J2, then with the MB7569
      wired to J2 (S2): 5.5 V or less in both. RNG reads V5I.
- [ ] With the sensor ranging: J1's RX pin (OUTB) carries repeated 9600 baud bursts on
      the scope, high at EN's level (VCC1: the jumper's VBAT here, GPIO 33's 3.3 V on the
      carrier).
- [ ] Repeat V5 and V5I at 3.3 V and at 4.2 V on VBAT.

## 5. Isolation (the analog and serial boards)

- [ ] With the insulation tester at 500 V: over 100 MΩ between J1's GND and each
      field terminal, with the board unpowered and its field terminals joined together
      ([feathers3-build.md](../docs/Method/project/feathers3-build.md#to-check-before-wiring)
      item 5).

## 6. Move the FeatherS3D and the Notecarrier-X onto the carrier

Make every change with USB out and both LiPos unplugged. Stop at the first line that
differs from what is expected.

**6a. Take the old wiring apart**

- [ ] Both USB cables out, then both LiPos unplugged.
- [ ] Remove what the carrier replaces: the Pololu switch, the microSD breakout, the key's
      pull-up and the bench lines' two diodes. No wire is left on the Feather's headers.
- [ ] The Feather has straight male headers on its underside, 16 and 12 pins.

**6b. The Feather alone** (no battery, no Notecarrier, no display, J12 and J13 empty)

- [ ] Seat it with USB-C at the board edge marked `FEATHER: USB-C THIS EDGE`, RST in J1 pin 1.
      Check that no pin is outside its socket.
- [ ] USB in. Nothing warms up, and J15 pin 4 reads 3.3 V.
- [ ] Check the MAC, then flash `feathers3-probe` (its carrier checks are on by default).
      Expect these lines, with no `CHECK` beside them:

| Line | Expect | If not |
|------|--------|--------|
| `carrier pull-ups` | `gpio0=1 gpio1=1 ok` | R11 or R1 |
| `carrier vsw off` | `gpio37=0 gpio38=0 ok` | U1 stays on; R5, R6 |
| `carrier vsw on`, `still on` | `gpio37=1 gpio38=1 ok`; J5 pin 1 reads 3.3 V meanwhile | U1, R4, C2; one pin only: R5 or R6 |
| `carrier vsw off again` | `gpio37=0 gpio38=0 ok` | U1's discharge, R4 |
| `carrier analog board` | `none (fine if J12 is empty)` | — |
| `key gpio1 presses=` | The number of times SW1 was pressed | SW1, C6 |

With no battery the gauge line means little, and with no Qwiic lead `i2c2 on` finds nothing.

**6c. The two I2C buses**

- [ ] USB out. A Qwiic lead from the Feather's I2C2 socket to J9; the BME280 on J10; the RV-8803 on J7.
- [ ] Run the probe again: `i2c1` lists 0x36 and 0x32; `i2c2 on` lists the BME280 (0x76 or
      0x77) and `i2c2 off` lists none.

**6d. The Feather's battery**

- [ ] With the meter: the LiPo's + is on the contact that meets + at the Feather's own socket, through
      J22, J23 and the PH lead. JST-PH leads are sold both ways round, and a reversed cell
      destroys the charger.
- [ ] USB out. The LiPo in J22, the lead from J23 to the Feather, a jumper on J26 1 – 2. The board starts;
      lifting the jumper turns it off.
- [ ] The probe's `gauge mv=` is within 50 mV of the meter's reading at the cell.

**6e. The Notecarrier-X**

- [ ] JP1 is open: J8 pin 2 has no continuity to 3V3.
- [ ] Mount it on the M2.5 posts with nylon screws. Nothing on its underside touches the carrier.
      Fit the LTE and GPS antennas before it has power.
- [ ] Keep its own LiPo: in its own socket, or through J24, J25 and a jumper on J26 3 – 4, with the
      polarity checked as in 6d. Leave J27 empty.
- [ ] A Qwiic lead from its Qwiic socket to J8.
- [ ] The probe's `i2c1` lists 0x36, 0x32 and 0x17 (and 0x6a, its charger).

**6f. The display, the card and the key**

- [ ] USB and both batteries out. The 2.13" HAT on J4 with the straight lead: check that VCC and GND
      reach the same pins at both ends. A FAT32 card in J6, the off-board key on J3.
- [ ] `fs3-epd213-probe`: `wsepaper: sd` mounts, writes and compares; the pages draw cleanly; VSW reads 0 V
      while it sleeps, and the display comes back on each of 10 wakes.
- [ ] `feathers3-probe` again: the off-board key counts, and its LED follows it.
- [ ] The 1.3" OLED, if used, is on J11 and is powered by LDO2, not VSW: `fs3-oled-probe`.

`fs3-epaper-probe` expects the 4.2" module on 3V3 and never turns VSW on, so it cannot check
that module on J4 or J5. The FeatherS3D build does (6h).

**6g. The whole survey**

- [ ] `fs3-survey` with the baseline's settings, in the baseline's place. The log has `nvs ESP_OK`, `spi ESP_OK`,
      `sd mount ESP_OK`, `bme280 found`, both battery voltages and `csv written`.
- [ ] A GPS fix, a cellular network and a Notehub sync, comparable with the baseline. The sync causes no
      second `survey: start` line.
- [ ] Asleep: VSW and LDO2's 3V3 (J10 pin 2) read 0 V and the key's LED is off. The key starts another survey.
- [ ] Once on both batteries with USB out, outdoors.

**6h. The bench lines and the product build**

- [ ] J14 to the slot: EN, BOOT, GND. From the bench: a reset, download mode, and a wake from sleep by RST (C-40.9).
      Then press the Feather's own RST with the bench connected: the program starts, with no
      `waiting for download`.
- [ ] The FeatherS3D build: L50 names each fitted panel (the 4.2" e-paper on J4, the 3.12" OLED on
      J16); the BME280, the clock and the Notecard work as before the move.

**6i. The shared cell (optional, last; C-33.1)**

- [ ] The Notecarrier's own LiPo, J24, J25 and its USB-C all empty, and labelled so.
- [ ] J27's lead: at most 150 mm, at least 22 AWG, polarity checked at the Notecarrier's header before it is joined.
- [ ] A bench supply at 3.5 V, 3 A limit, in place of the cell in J22: a forced Notecard sync completes with no
      second start line. Only then fit the cell.

## 7. The add-on boards on the bench

One board at a time, with steps 1 – 5 passed. USB and batteries out to plug in; a LiPo fitted
in J22, since both boards run from VBAT.

- [ ] The analog board on J12, `feathers3-probe`: `carrier analog board found` (0x49 with GPIO 18 high,
      gone with it low), and the BME280 answers both times.
- [ ] The loop (NFR-29.1), with the FeatherS3D build and `loop` `in`: the calibrator at 4, 8, 12, 16 and
      20 mA, each value within ±0.25 % of span.
- [ ] The serial board on J13: `fs3-survey` and the FeatherS3D build run as before, with V5I at 0 V.

These wait for firmware: the FeatherS3D build has neither input yet (Phase 21).

- [ ] The probe channel (FR-40.9): the reference at 0, 1.25, 2.5, 3.75 and 5 V, each `volt=`
      within 12.5 mV.
- [ ] The serial port (FR-40.12): the MB7569 aimed at a board 1.00 m away, L37 within
      0.02 m; with the board removed beyond its range, L38 `nonum`.

## 8. Sleep current (NFR-40.1)

As in [Measuring the sleep current](../docs/Method/project/feathers3-build.md#measuring-the-sleep-current),
with the build asleep and GPIO 18 and GPIO 33 held low:

- [ ] The carrier with the 36 µA set of parts (6e's, no display): within a few µA of 36 µA. About 0.3 mA more
      points to an unpowered Notecarrier; about 3 mA more, to VSW left on.
- [ ] Plus the analog board, then plus the serial board: each adds under about 1 µA
      (R1's pull-down is idle, Q1 off).
- [ ] The displays fitted, VSW off.

Add each figure to the sleep-current table in
[feathers3-build.md](../docs/Method/project/feathers3-build.md#sleep-current-part-by-part).

## After checkout

With every step passed and S1 – S10 settled, draft FSD §40.2's changes for the user's
approval: the carrier's TPS22917 in place of the Pololu #2808, the ISO1642 in both add-on
boards, the MT3608 front end, the isolated DC-DCs as fitted (S1, S3), and C-40.6's
reading of the converters' ratings. The tests that remain (steps 4 – 8) go into
`testing/test-plan.yaml` with the requirements they verify.
