# Hand flash on the bench Pi (Waveshare SIM7670G board)

The bench's `/api/flash` can't flash the Waveshare ESP32-S3-SIM7670G-4G board:
any reset of the ESP32-S3 (esptool's DTR/RTS or the RESET key) knocks the
board's CH343 off USB for about a second, and the bench re-grabs the port when
it returns. So: hold BOOT by hand, stop the bench service, flash with no
resets. `<dir>` is a build folder holding the bootloader, partition table and app images.

1. Laptop: `scp -r <dir> sadmin@192.168.2.230:~/`
2. Pi: `sudo systemctl stop rfc2217-portal`
3. Hold BOOT, tap RESET, keep holding BOOT, wait about 3 s; `ls /dev/ttyACM*`.
4. Still holding BOOT:
   `cd ~/<dir> && esptool --chip esp32s3 -p /dev/ttyACM0 --before no-reset --after no-reset -b 460800 write-flash --flash-mode dio --flash-freq 80m --flash-size 16MB 0x0 bootloader.bin 0x8000 partition-table.bin 0x10000 <app>.bin`
   (the offsets and the app image's name are in the build's `flash_args`)
   Release BOOT once it prints "Connected".
5. Pi: `sudo systemctl start rfc2217-portal`, then press RESET (without BOOT).

Port busy: `sudo fuser -v /dev/ttyACM*`. Fit the 18650 with the power switch
on: on USB alone the modem's start-up can brown the board out.
