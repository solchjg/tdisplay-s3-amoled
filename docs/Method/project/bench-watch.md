# Bench watch and hardening

Two loggers and a hardening list for the testbench host and the laptop that
carries the connector to it. Both scripts are in `tools/outdoor-node/`; the
outdoor node installs `bench-watch` through `setup-node.sh`
([outdoor-node-build.md](outdoor-node-build.md)).

## The bench logger (Pi or PC running the testbench)

```bash
sudo install -m 755 tools/outdoor-node/bench-watch.sh /usr/local/bin/bench-watch.sh
sudo install -m 644 tools/outdoor-node/bench-watch.service /etc/systemd/system/bench-watch.service
sudo systemctl daemon-reload
sudo systemctl enable --now bench-watch
```

The unit logs to `/data/bench-watch` (the outdoor node's data partition); on a
bench with no `/data`, drop its `Environment=LOG_DIR=` line and it logs to
`/var/log/bench-watch`.

Make the kernel log survive reboots too, so the minutes before a crash are kept:

```bash
sudo mkdir -p /var/log/journal
sudo sed -i 's/^#\?Storage=.*/Storage=persistent/' /etc/systemd/journald.conf
sudo systemctl restart systemd-journald
```

Log lines (`bench-YYYY-MM-DD.log`):

| Tag | Meaning |
|---|---|
| `TICK` | Every 30 s: uptime, Pi throttle flags, SoC temperature, load, free memory, gateway ping, testbench API answer, number of serial devices |
| `GONE` / `NEW` | A serial device disappeared or appeared (by-id name and tty) |
| `THROTTLE` | The Pi reported under-voltage, capping or throttling (decoded) |
| `EVENT` | A kernel line about USB, over-current, voltage, hubs or network links |
| `START` / `STOP` | The logger started (with the boot time) or stopped |

After a drop, these show what happened:

```bash
grep -hE 'GONE|NEW|THROTTLE|EVENT|FAIL|START' <log dir>/*.log | tail -50
journalctl -k -b -1 | tail -100     # kernel log of the boot before a crash
last -x | head                       # reboots and shutdowns
```

A `GONE` with an `EVENT ... USB disconnect` and no `THROTTLE` points at the
cable, the board or the port. `GONE` together with `under-voltage` or
`over-current` points at power. A `START` with no `STOP` before it means the
host crashed or lost power.

## The link logger (laptop)

```bash
bash tools/outdoor-node/link-watch.sh &    # log: ~/bench-link-YYYY-MM-DD.log
```

It logs a line every 15 s while the bench is unreachable, and once a minute
otherwise, plus suspend, resume and Wi-Fi events. If the laptop log shows
`ping=FAIL` while the bench log keeps ticking, the problem is the laptop or
Wi-Fi, not the bench.

## Hardening, most effective first

1. **Power the boards from a powered USB hub**, not straight from the host.
   A Pi 4 limits all four USB ports to 1.2 A combined, and a cellular modem
   with no battery can exceed that in a transmit burst. Fit a modem board's
   battery for soak runs as well: it covers the peaks.
2. **Give the Pi 4 the official 5.1 V 3 A supply** and a short, thick cable.
   `vcgencmd get_throttled` must read `0x0`; `0x50005`, for example, means
   under-voltage and throttling, both now and since boot.
3. **Use a hub that `uhubctl` supports** (per-port power switching) so a
   stuck port can be power-cycled remotely:
   `sudo uhubctl -l <hub> -p <port> -a cycle`.
4. **Use Ethernet for the bench**, not Wi-Fi. If it must be Wi-Fi, turn off
   power saving: `sudo iw wlan0 set power_save off`.
5. **Keep the laptop awake** while it carries the connector: turn off suspend
   on lid close and on idle, and turn off Wi-Fi power saving. Better still,
   run the connector on the Pi itself so the laptop is out of the path.
6. **Turn on the hardware watchdog** on the Pi, so a hang reboots it instead
   of leaving it dead until someone notices. In `/etc/systemd/system.conf`,
   set `RuntimeWatchdogSec=15` and reboot.
7. **Boot the Pi from an SSD**, or at least a high-endurance SD card. Logging
   all night wears ordinary SD cards, and a failing card gives random hangs.
8. **Use short data-rated USB cables with ferrites**, and label each with its
   slot. Charge-only cables and long runs give intermittent enumeration.
9. **Pin slot names to physical ports** (udev rules on `ID_PATH`) so a
   replugged board comes back on the same slot.
