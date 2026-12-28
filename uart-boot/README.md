# UART: rubbish at start-up only

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![UART: rubbish at start-up only](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-boot/uart-boot.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-boot/uart-boot.wireskein) ・ [uart-boot.wireskein](uart-boot.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A board with an ESP8266 (a D1 mini, a NodeMCU) is reset, and the serial monitor begins with characters that mean nothing. What follows is fine:

```
rl l| là|lìb|ìrcbòoolnn
start
temp=25.5
humi=48.2
```

Nothing is broken, and no wire is wrong. **Only the first part is sent at another speed.**

## Why the speeds differ

After power-on or a reset, two programs run one after the other:

| | Program | Speed |
|---|---|---|
| 1 | The start-up program that is in the chip from the factory (the boot ROM) | **74880 baud** |
| 2 | The program you wrote | What `Serial.begin()` says: 115200 baud here |

The odd number 74880 comes from the clock. The boot ROM makes 115200 baud as if the board had a crystal of 40 MHz. Most ESP8266 boards have one of 26 MHz, so what comes out is 115200 × 26 ÷ 40 = 74880.

A serial monitor set to 115200 baud can read the second part only.

## What to look at

- The bits are not equally wide in the two parts: 13.4 µs in the first, 8.7 µs in the second.

[![Where the speed changes: wide characters on the left, narrow ones on the right](zoom.svg)](zoom.svg)

- WireSkein measures the speed of each part, also where it changes on the way, and reads both. So the rubbish turns into text:

```
 ets Jan  8 2013,rst cause:4, boot mode:(3,6)

wdt reset
load 0x4010f000, len 3460, room 16
```

(On a real board the pause between the two is longer. It is made short here so that both fit in the picture.)

## What the rubbish says

It says **why the board started again**. If your board restarts by itself, this is the most useful part of all.

The number after `rst cause` is the reason for the reset:

| Number | Reason | Where to look |
|---|---|---|
| 1 | Power came on | If you did not switch it on, the supply drops out for a moment |
| 2 | The reset pin went low | The reset button, the programming circuit, noise on the wire |
| 3 | The program reset itself | `ESP.restart()`, an error in the program |
| 4 | **The watchdog**: the program did not get on for too long | A long `while`, or a place that waits for ever. Put `delay(0)` or `yield()` inside |

Here it is 4, and the next line says `wdt reset` (a reset by the watchdog) as well.

The first number of `boot mode` is how it started. 3 runs the program you wrote. 1 waits for a new program to be sent, and yours does not run: that happens when GPIO0 is low at start-up.

## What to do

- **Leave it**, if only people read it. It does no harm.
- **To read it**, set the serial monitor to 74880 baud. To read both parts, use `Serial.begin(74880)` in your program too.
- **If another device listens to TX**, it gets the rubbish as well. In the device, drop every line that does not begin as it should. On an ESP8266, `Serial.swap()` after start-up moves the sending to another pin (GPIO15). A device connected there never sees the start-up text.

The boot ROM of an ESP32 sends at 115200 baud, so this does not normally happen there. If the text is rubbish all the time, the cause is another one: see [the speed is a little off](../uart-baud/README.md) or [upside down](../uart-inverted/README.md).
