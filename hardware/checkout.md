# Checkout: the carrier, the analog board and the serial board

What to check on the three boards ([README](README.md)) when they arrive, in order:
receiving inspection, the boards unpowered, each board powered alone, isolation, the
boards together on the bench, then the sleep current. A board passes a step before it
goes on to the next one. Record each result in the boxes and in the board's notes. Draft
FSD §40.2's changes ([below](#after-checkout)) only once every step has passed.

Bench equipment: a current-limited bench supply, a multimeter with a µA range, a 500 V
insulation tester, a scope (or a logic analyser) for the serial line, a 4-20 mA
calibrator, a 0 – 5 V reference, a loupe or microscope, isopropyl alcohol.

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
      it to GND turns VSW off, and it stays off.
- [ ] RST and GPIO 0 sit near 3.0 V through R10 and R11 with 3.3 V on the 3V3 pin.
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

## 6. Together on the bench

The FeatherS3D in its sockets, both add-on boards on J12 and J13 with straight XH leads,
the firmware's FeatherS3D build (FSD §40) or the probe programs under `commissioning/`.

- [ ] `feathers3-probe`: the always-on bus (0x36, 0x32, 0x17) and, with LDO2 on and
      GPIO 18 high, the switched bus with the analog board's ADS1115 at 0x49; with GPIO 18
      low, no 0x49 and the bus still works.
- [ ] The displays through VSW (`fs3-epaper-probe`, `fs3-oled-probe`), the microSD, the key
      and its LED.
- [ ] The bench lines (C-40.9): the board reset and put in download mode from the bench,
      and woken from sleep by RST, through D3 and D4.
- [ ] The loop (NFR-29.1): the calibrator at 4, 8, 12, 16 and 20 mA, each value within
      ±0.25 % of span.
- [ ] The probe channel (FR-40.9): the reference at 0, 1.25, 2.5, 3.75 and 5 V, each `volt=`
      within 12.5 mV.
- [ ] The serial port (FR-40.12): the MB7569 aimed at a board 1.00 m away, L37 within
      0.02 m; with the board removed beyond its range, L38 `nonum`.

## 7. Sleep current (NFR-40.1)

As in [Measuring the sleep current](../docs/Method/project/feathers3-build.md#measuring-the-sleep-current),
with the build asleep and GPIO 18 and GPIO 33 held low:

- [ ] The carrier alone with the 36 µA set of parts: within a few µA of 36 µA.
- [ ] Plus the analog board, then plus the serial board: each adds under about 1 µA
      (R1's pull-down is idle, Q1 off).
- [ ] The displays fitted, VSW off.

Add each figure to the sleep-current table in
[feathers3-build.md](../docs/Method/project/feathers3-build.md#sleep-current-part-by-part).

## After checkout

With every step passed and S1 – S10 settled, draft FSD §40.2's changes for the user's
approval: the carrier's TPS22917 in place of the Pololu #2808, the ISO1642 in both add-on
boards, the MT3608 front end, the isolated DC-DCs as fitted (S1, S3), and C-40.6's
reading of the converters' ratings. The tests that remain (steps 4 – 7) go into
`testing/test-plan.yaml` with the requirements they verify.
