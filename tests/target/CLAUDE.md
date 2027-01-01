# tests/target/

Test builds sharing the shipped components; test artefacts only, never released.

- `tests/target/lcd_fault/` — shipped `main/` with `lcd` replaced by a
  fault-injection stub (variants `sdkconfig.init`, `sdkconfig.write5`); test
  artefact only, never released.
- `tests/target/sleep/` — shipped `main/` with a stand-in task that sleeps
  `SLEEP_S` (10 or 300) seconds twice per power-on (FSD §21.3); test artefact only.
- `tests/target/mail_fast/` — shipped `main/` with one `mail_every` unit worth 5
  minutes instead of an hour (FSD §25); test artefact only.
- `tests/target/hang/` — shipped `main/` with a test-only hang (`app` task or `http`
  handler) for the watchdog tests; `tests/target/no_network/` — shipped `main/` that
  never starts a station attempt (FR-5.24 rollback); test artefacts only.
