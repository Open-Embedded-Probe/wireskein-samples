# SPI: the wrong mode

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How SPI works](../spi-clean/#first-how-spi-works)

[![SPI: the wrong mode](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-mode/spi-mode.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-mode/spi-mode.wireskein) ・ [spi-mode.wireskein](spi-mode.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The master of [the normal sample](../spi-clean/) set to mode 1, with the same chip, which knows modes 0 and 3. The chip never answers: MISO stays high. The mode says at which edge of the clock a bit is read ([the four modes](../spi-clean/#first-how-spi-works)).

In mode 1 the master changes its data at the rising edge and means it to be read at the falling one. The chip reads at the rising edge, just as the data changes, and gets the bit before:

| | Bits | Byte |
|---|---|---|
| The master sends | 1001 1111 | `9F`, "who are you?" |
| The chip reads | 0100 1111 | `4F`, no command it knows |

WireSkein shows `9F`: it reads each bit where the data is still, at the falling edge. It also points out that nothing came back (*No answer to 9F*).

## What to look at

- Zoom in on one byte. **MOSI changes exactly at the clock's rising edges.** In the normal sample it changes at the falling ones.
- MISO never moves, though CS, the clock and the bytes all look right.
- With other chips you see an answer instead of silence, but shifted by one bit: every byte twice or half of what it should be.

## Usual causes, and what to do

- The mode in the code does not fit the chip. Its datasheet says "modes 0 and 3" or shows the clock with the data; most chips take 0. In Arduino it is the third argument of `SPISettings`.
- Mode numbers differ between makers. Go by CPOL (the clock's rest level) and CPHA (0: read at the first edge). On some parts, TI's for example, the bit is the other way round (CKPH).
- Another device on the bus set its own mode and did not put it back. Set the mode before each transfer (`SPI.beginTransaction`).
- If the data changes near the edge it is read at, it may work on the desk and fail when it is warm. "It works" is no proof of the right mode.
