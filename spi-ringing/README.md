# SPI: the clock rings on a long wire

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How SPI works](../spi-clean/#first-how-spi-works)

[![SPI: the clock rings on a long wire](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-ringing/spi-ringing.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-ringing/spi-ringing.wireskein) ・ [spi-ringing.wireskein](spi-ringing.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The master of [the normal sample](../spi-clean/) asks the same chip who it is, now over a long wire. The chip does not answer: MISO stays high.

The clock's edges are steep, and at the end of the wire they overshoot and swing back. After each rising edge the voltage falls below 1.5 V for a moment and rises again. The chip counts that as one more clock and reads every bit twice:

| | Bits | Byte |
|---|---|---|
| The master sends | 1001 1111 | `9F`, "who are you?" |
| The chip reads | 1100 0011 1111 1111 | `C3 FF`, no command it knows |

[![One clock, larger](zoom.svg)](zoom.svg)

WireSkein leaves out edges this close together. It shows the bytes as the master sent them, and the clock's own speed, 1 MHz. It calls the bus *likely*, not *confirmed*, only because this recording is short: 13 bytes, most of them zeros.

**Why it swings**: a change of voltage travels along the wire like a wave and bounces back at its end (a reflection). The returning wave adds to the voltage there, which overshoots and falls back again and again. The steeper the edge and the longer the wire, the more you see of it. More in [the edge rings](../noise/#the-edge-rings).

## What to look at

- WireSkein frames the widest swing on CLK by itself (*Ringing 2.58 V*); the other edges swing the same way.
- Zoom in on one clock. **The dip right after the rise should not be there.** A logic analyzer, or a chip, with its threshold at 1.5 V sees a low there, 10 ns wide.
- The digital line under CLK is clean: WireSkein puts a gap between its two thresholds (the dashes), and the dip does not reach the lower one. Many inputs have less of a gap. Where the swings are wider and the digital line gets extra pulses too: [what a signal is](../signal/README.md#the-worst-case-a-swing-crosses-the-threshold).
- **You need a fast capture to see it** (this one is 200 MS/s). At 24 MS/s most of these pulses fall between two samples, and the few that show look like stray noise. An oscilloscope shows them best.
- The data line rings too, but it does no harm: it is read long after it changes.

## Usual causes, and what to do

- A resistor of 22 to 47 Ω in series with the clock, **at the master's end**, is the usual cure.
- Shorten the wire, and run a ground wire next to the clock. One ground wire far away makes it worse.
- Turn the pin's drive strength or slew rate down (`gpio_set_drive_capability` on an ESP32, `OSPEEDR` on an STM32).
- **A slower clock does not help.** The edges are as steep as before, and it is the edges that ring. If the fault stays the same at 100 kHz, suspect ringing.
