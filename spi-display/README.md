# SPI: drawing on a display

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How SPI works](../spi-clean/#first-how-spi-works)

[![SPI: drawing on a display](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-display/spi-display.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-display/spi-display.wireskein) ・ [spi-display.wireskein](spi-display.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A small colour display (ILI9341, ST7789 and the like) on SPI at 2 MHz, mode 0. The master draws a red square of 4 by 4 pixels, in three transfers: which columns (`2A`), which rows (`2B`), the pixels (`2C`).

## What to look at

- A display has one more line: **D/C** (also RS or A0). It is low while a command is sent and high while what goes with it is sent. The bytes alone do not tell them apart: `00` may be either.
- WireSkein finds which line is D/C and marks the commands: `CMD 2A`, or `C 2A` where there is little room. Zoomed out, a transfer reads `2A: 00 10 00 13`, columns 16 to 19.
- After `2C` come the pixels, two bytes each. `F8 00` is red: five bits of red, six of green, five of blue.
- Nothing comes back, so many modules have no MISO pin. A display that stays white says nothing about why: look here first.

## When your display stays blank or shows the wrong thing

| What you see | What to check |
|---|---|
| Nothing at all, though the bytes are right | **D/C**: does it go low for the first byte of each transfer? With the wrong pin number in the program it never moves, and every command is taken for data |
| Nothing at all, and D/C is right | The reset pin and the backlight, then the `11` (wake up) and `29` (display on) at the start. If the recording holds the start and one of the two is missing, WireSkein marks the picture as sent to a display that is still off |
| Red and blue are swapped | The order of the colours: the value sent with `36` |
| Every colour is wrong, white and black are right | The two bytes of each pixel are swapped: `00 F8` for red |
| The picture is off by a few pixels | The columns and rows sent with `2A` and `2B`: some modules begin at another number than 0 |
