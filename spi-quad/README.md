# SPI: a flash read over four lines (quad SPI)

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How SPI works](../spi-clean/#first-how-spi-works)

[![SPI: a flash read over four lines](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-quad/spi-quad.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-quad/spi-quad.wireskein) ・ [spi-quad.wireskein](spi-quad.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

What a microcontroller that runs its program from a flash chip does as it starts. It reads the chip's identity (`9F`) over one line, as in [the other SPI samples](../spi-clean/), and then its program over four (`EB`). Four lines carry 4 bits a clock where one carries 1: these 16 bytes take 32 clocks, not 128.

The lines are called IO0 to IO3. IO0 and IO1 are MOSI and MISO, used both ways here. IO2 and IO3 are the chip's write-protect and hold pins, which change their role.

## What to look at

- **A command is not in bytes any more.** Each part of it has its own number of lines, written `1-4-4` for command, address and data:

| Part | Lines | Clocks | Here |
|---|---:|---:|---|
| Command | 1 (IO0) | 8 | `EB`, *fast read quad I/O* |
| Address | 4 | 6 | `001000`, then `001010` |
| Mode bits | 4 | 2 | `FF`: the next read starts with a command again |
| Dummy | – | 4 | nobody drives the lines; the chip fetches the data |
| Data | 4 | 2 a byte | the program, here text |

- Each clock gives half a byte: IO3 is its highest bit, IO0 its lowest. The high half comes first.
- One line by itself says nothing. Looked at as plain SPI, this is 52 clocks, no whole number of bytes, and rubbish on every line.
- The second read begins where the first one ended (`001000` + 16 bytes = `001010`). WireSkein tells IO1, IO2 and IO3 apart by such things. Where nothing tells, it says that their order is assumed; name the channels `IO0` to `IO3` and it takes them so.

## When it does not work

- **The identity reads, the quad read does not**: IO2 and IO3 are still write protect and hold. Many chips have a *quad enable* (QE) bit in a status register to be set first, each maker's at another place.
- **The data is shifted by a few half bytes**: the number of dummy clocks does not match. It depends on the command, on the chip and on the clock's speed; the datasheet has a table.
- **It works until a reset, then not even the identity reads**: the chip was left in *continuous read* (mode bits `A0`), and takes the first clocks for an address. Eight clocks with CS low and every line high end it.
- IO2 and IO3 are swapped: text and numbers with those two bits wrong, everything else right.
