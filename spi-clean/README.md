# SPI: a flash chip read and written

[日本語](README.ja.md)

[![SPI: a flash chip read and written](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/spi-clean/spi-clean.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/spi-clean/spi-clean.wireskein) ・ [spi-clean.wireskein](spi-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A flash chip on SPI at 1 MHz, mode 0. The master asks for the chip's identity (`9F`), allows writing (`06`), writes 16 bytes (`02`), and reads them back (`03`). Compare the other SPI samples with this one: the same master and the same chip, with one thing wrong.

## What to look at

- CS goes low, the clock runs, CS goes high: one **transfer**. Its first byte is the command.
- Both directions run at once. While the master sends the command, the chip has nothing to say yet, so MISO is `FF`. While the chip answers, the master sends zeros nobody reads.
- `9F`, then `EF 40 18` on MISO: a Winbond chip of 16 MB. **If you can read a chip's identity, the wiring and the mode are right.** It is the first thing to try.
- Mode 0: the clock rests low, and each bit is read at the **rising** edge. The data changes at the falling edge, so it has settled for half a clock when it is read.
