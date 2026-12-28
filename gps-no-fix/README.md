# GPS: the position never comes

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![GPS: the position never comes](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/gps-no-fix/gps-no-fix.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/gps-no-fix/gps-no-fix.wireskein) ・ [gps-no-fix.wireskein](gps-no-fix.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A GPS module (a NEO-6M, say) is connected, but latitude and longitude stay 0, or nothing is shown at all.

First tell apart whether it is **the wiring or the radio signal**. In this recording the module works and sends its lines every second, but what they say is "no position yet". The wiring and the speed are right. What is missing is **the signal from the sky**.

## First: what a GPS module sends

A GPS module listens to satellites, works out where it is, and keeps sending the result over a UART. You do not have to ask: a few lines arrive every second. The speed is mostly 9600 baud, and 38400 for some newer modules.

Each line is called a **sentence**, and its form is set by a standard, **NMEA 0183**.

```
$GNGGA,031530.00,,,,,0,00,99.99,,,,,,*7C
```

- It starts with `$`, and the values are separated by commas. Where there is no value yet, only the commas are there.
- Of the first five letters, two say which satellites (`GP`: GPS; `GN`: several systems together) and three say what the sentence is about.
- The two characters after `*` are a **checksum**. If a character is damaged on the way, it no longer fits.

These three matter most.

| Kind | What is in it | Is there a position? |
|---|---|---|
| `GGA` | time, position, how many satellites were used, height | not yet if the sixth value is `0` |
| `RMC` | date and time, position, speed | not yet if the second value is `V`; `A` means yes |
| `GSV` | the satellites in view and how strong each is | (has no position) |

To work out a position, the module must hear **four satellites or more** at once.

## What to look at

- Three sentences are read, and their checksums are right. So the module has power, its TX is connected, and the speed is right.
- `GGA` says `no fix, 0 satellites`, and `RMC` says `no fix` too. WireSkein marks the stretch *no position yet*.
- `GSV` lists only 2 satellites. The last value of each is how strong it is (in dB-Hz): just 18 and 21. For a position you normally need several of 30 or more.
- The time is there already. A single satellite, or the clock inside the module, is enough for that. **Seeing a time does not mean there is a position.**

## Compare: with a position

[![With a position: 8 satellites in view](gps-found.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/gps-no-fix/gps-found.wireskein)

This is the same module under an open sky, some time later ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/gps-no-fix/gps-found.wireskein) ・ [gps-found.wireskein](gps-found.wireskein)). It sees 8 satellites, some of them around 40, and both `GGA` and `RMC` have a position.

## What to do

1. **Go where the sky is visible.** Inside a building the signal often does not reach it, even at a window. Do the first test outdoors.
2. **Turn the antenna up.** The flat face of a square ceramic antenna must point **straight up**. Upside down it hears almost nothing. If the antenna plugs into a tiny connector, check that it has clicked in.
3. **Wait.** After the very first power-on, collecting the satellites' data takes from 30 seconds to a few minutes. Turning the power off starts it over. A module with a backup battery is faster the next time.
4. **Keep away from other radio sources**: a Wi-Fi antenna, or a running microcontroller or display right next to it.

## If nothing can be read

If there are no sentences at all, the problem is the connection and not the position.

- **The line stays high**: you are looking at the module's RX, not its **TX**, or it has no power. The module's TX goes to the microcontroller's **RX**.
- **Garbled characters**: the speed is wrong. Try 9600 and 38400.
- **Some lines have a wrong checksum**: your program may be too slow to take the characters and loses some. If they are all right on the wire, as here, the cause is in the program. Do not stop it with a long `delay()`, and read what has arrived often.

## If the position is tens of kilometres off

NMEA writes a latitude as **degrees and minutes run together**. `3530.0000` is neither 35.30 degrees nor 3530: it is **35 degrees and 30.0000 minutes**. To get the degrees a map wants, divide the minutes by 60 and add them.

35 + 30.0000 / 60 = 35.5 degrees

Get this wrong and the map shows a place from a few to tens of kilometres away. Libraries such as TinyGPS++ do this for you. With them, check `gps.location.isValid()` before you use the values.
