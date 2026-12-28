# SPI: one pulse too many on the clock

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How SPI works](../spi-clean/#first-how-spi-works)

[![SPI: one pulse too many on the clock](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-glitch/spi-glitch.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-glitch/spi-glitch.wireskein) ・ [spi-glitch.wireskein](spi-glitch.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

Sixteen bytes are being read from a flash chip when a motor's wire next to CLK switches. It puts one pulse, about 0.1 µs wide, on CLK while the clock is low. Master and chip are those of [the normal sample](../spi-clean/); only the pulse is new.

The chip counts it as a clock and gives its next bit one clock too soon. The master counts only the clocks it sent, so from there on every bit it reads is the one after the bit it means:

| | 4th byte | 5th byte | 6th byte |
|---|---|---|---|
| In the memory | `65` (e) 0110 0101 | `53` (S) 0101 0011 | `6B` (k) 0110 1011 |
| What the master reads | `6A` (j) 0110 1010 | `A6` 1010 0110 | `D6` 1101 0110 |

The first three bytes (`57 69 72`, "Wir") are right. After the pulse everything is shifted until CS goes high.

[![The pulse, zoomed in](zoom.svg)](zoom.svg)

WireSkein leaves the thin pulse out as the master does, so the bytes shown are exactly the ones the master received.

## What to look for

- WireSkein finds the extra pulse by itself and frames it (*Thin pulse 100 ns*).
- **The data is right up to one place and wrong from there on.** The wrong bytes are about twice the right ones (`53` → `A6`, `6B` → `D6`): the mark of a shift by one bit.
- The next read, after CS has gone low again, starts right: the chip counts its bits anew when CS goes high.
- If it breaks at the same place every time, it is not noise. Look at [the mode](../spi-mode/) or at [ringing on the wire](../spi-ringing/) first.

## Usual causes and what to do

- Keep CLK away from the wires of motors, relays and switching supplies. Running side by side over a distance is the worst case.
- Run a ground wire right next to CLK. In a ribbon cable, alternate signals and ground.
- Put 22 to 47 Ω in series with CLK and, if needed, some tens of pF at the chip, to swallow thin pulses. Too much slows the clock's edges.
- **Guard against it in software too.** Read in short pieces: a shift ends with the next CS. Give data that matters a CRC and read it again when it does not match.

## To catch it on your own lines

Nobody knows when the next stray pulse comes. [Catching a fault that happens only now and then](../rare-fault/) explains two ways: a long recording, and waiting with a trigger.
