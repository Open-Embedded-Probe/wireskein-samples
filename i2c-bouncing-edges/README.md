# I2C: bouncing edges show clocks that are not there

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: bouncing edges show clocks that are not there](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-bouncing-edges/i2c-bouncing-edges.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-bouncing-edges/i2c-bouncing-edges.wireskein) ・ [i2c-bouncing-edges.wireskein](i2c-bouncing-edges.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

**Taken from real hardware**: a microcontroller (CH32X035) calls address 0x42. Nothing is connected there, so ending in a NAK is right (about 100 kHz, captured at 100 MS/s). The pull-ups are very weak, about 45 kΩ.

The whole looks clean. The seventh rise of SCL, enlarged, does not:

![The rise of the seventh clock, enlarged](zoom.svg)

## What to look at

- Within some 0.05 µs there are **two thin pulses of 10 to 20 ns**. The line rises slowly, stays near the analyzer's threshold for long, and a little noise takes it back and forth across.
- Nine clocks become eleven if every edge is counted. The extra ones shift the bits, and **some software then reads a wrong address or a wrong ACK**.
- The rise of the final P (stop), at 131.6 µs, has a thin pulse too.
- WireSkein ignores pulses that are too short, as the input of an I2C device does, and reads `W 0x42 NAK`. The bus itself works.

## Usual causes and what to do

- Weak pull-ups or long wires. A faster rise is the real cure: see [a weak pull-up](../i2c-weak-pullup/).
- The capture is faster than it needs to be. For I2C at 100 kHz, 2 to 10 MS/s is plenty; at such a rate most of the thin pulses are never seen.
- If the software has a glitch filter, set it to about 50 ns, the width the inputs of 400 kHz devices ignore by the I2C specification.
- A long or loose ground lead on the analyzer adds noise around the threshold.
