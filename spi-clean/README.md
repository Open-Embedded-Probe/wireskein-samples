# SPI: a flash chip read and written

[All samples](../README.md) ・ [日本語](README.ja.md)

[![SPI: a flash chip read and written](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-clean/spi-clean.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-clean/spi-clean.wireskein) ・ [spi-clean.wireskein](spi-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A flash chip on SPI at 1 MHz, mode 0. The master asks for the chip's identity (`9F`), allows writing (`06`), writes 16 bytes (`02`), and reads them back (`03`). Compare the other SPI samples with this one: the same master and the same chip, with one thing wrong.

## First: how SPI works

SPI **sends in both directions at once, in step with a clock**. It needs more wires than I2C, and is faster for it.

| Line | Other names | What it does |
|---|---|---|
| CS | SS, NSS | Selects a part. The part listens only while it is low |
| CLK | SCK, SCLK | The clock. It says when to read a bit |
| MOSI | SDI, DI, COPI | Data from the master to the part |
| MISO | SDO, DO, CIPO | Data from the part to the master |

- The side that makes the clock is the **master** (usually the microcontroller). Two parts get a CS each and share the other three lines.
- Each clock carries one bit on MOSI and one on MISO. **You cannot send in one direction alone.** The direction that is not needed carries values without meaning.
- Four **modes** say at which edge of the clock a bit is read. Master and part must use the same one.

| Mode | CPOL, CPHA | CLK at rest | Read at the |
|---|---|---|---|
| 0 (the most common) | 0, 0 | Low | Rising edge |
| 1 | 0, 1 | Low | Falling edge |
| 2 | 1, 0 | High | Falling edge |
| 3 | 1, 1 | High | Rising edge |

## What to look at

- CS goes low, the clock runs, CS goes high: one **transfer**. Its first byte is the command.
- Both directions run at once. While the master sends the command, the chip has nothing to say yet, so MISO is `FF`. While the chip answers, the master sends zeros nobody reads.
- `9F`, then `EF 40 18` on MISO: a Winbond chip of 16 MB. **If you can read a chip's identity, the wiring and the mode are right.** It is the first thing to try.
- Mode 0: the clock rests low, and each bit is read at the **rising** edge. The data changes at the falling edge, so it has settled for half a clock when it is read.
