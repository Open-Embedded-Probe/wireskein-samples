# TM1637: a display that only looks like I2C

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![TM1637: a display that only looks like I2C](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/tm1637/tm1637.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/tm1637/tm1637.wireskein) ・ [tm1637.wireskein](tm1637.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A four digit clock display with a TM1637, showing `12:34`. It has two wires, CLK and DIO, and on a logic analyzer they look like I2C: a start, bytes with an acknowledge after each, a stop. An I2C scan does not find it, and an I2C library cannot drive it.

## What to look at

- **There is no address.** The first byte is a command already: `40` (digits follow), `C0` (from the first digit on), `8F` (display on, full brightness).
- **Each byte is sent lowest bit first**, the other way round from I2C. Read as I2C, `40` is a write to the address `0x01`.
- WireSkein sees from the commands that it is a TM1637 and writes what the display shows: `"12.34"`. The point is the colon: it is the eighth segment of the second digit.
- One digit is one byte, one bit for each segment: `06` lights the two on the right, a `1`.

## What to do

- Use a library made for the TM1637, on any two pins. It cannot share its wires with I2C devices: they would take its commands for addresses.
- Nothing lights up? Look at the ninth clock of each byte. If DIO stays high there, the chip did not answer: check the supply, the ground, and that CLK and DIO are not swapped.
- It answers, but stays dark? Look for the last command: `80` to `87` is *off*, `88` to `8F` is *on*.
