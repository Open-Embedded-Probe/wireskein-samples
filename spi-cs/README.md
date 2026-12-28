# SPI: CS let go after every byte

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How SPI works](../spi-clean/#first-how-spi-works)

[![SPI: CS let go after every byte](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-cs/spi-cs.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-cs/spi-cs.wireskein) ・ [spi-cs.wireskein](spi-cs.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The same bytes as in [the normal sample](../spi-clean/), but the master lets CS go after each one. A rising CS ends the command. So the chip sees `9F` and nothing more, then `00`, a command of its own, and again `00`. It never gets to the point where it would answer, and MISO stays high.

## What to look at

- CS rises between the bytes. In the normal sample it stays low from the command to the last byte of the answer.
- The master's bytes, the clock and the mode are all right. Read only the bytes and you will not find the fault: **look at CS**.
- WireSkein shows one transfer for each byte, and that is what the chip sees too. It frames the place on CS by itself (*CS let go after every byte*).

## Usual causes, and what to do

- `digitalWrite(CS, …)` stands inside the function that sends one byte. Put it around the whole exchange: low, the command, the address, the data, high.
- The SPI peripheral drives CS by itself and lets it go when its buffer runs empty (hardware NSS, "pulse mode"). Drive CS as an ordinary output, or set the peripheral to keep it low.
- A driver that takes one transfer for the command and another for the answer. Under Linux, put both into one message (`SPI_IOC_MESSAGE(2)`), or set `cs_change` accordingly.
- Some chips do want CS to rise after each word (many ADCs and shift registers). The datasheet's timing diagram tells.
