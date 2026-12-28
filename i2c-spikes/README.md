# I2C: spikes from a neighbouring wire

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: spikes from a neighbouring wire](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-spikes/i2c-spikes.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-spikes/i2c-spikes.wireskein) ・ [i2c-spikes.wireskein](i2c-spikes.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The same exchange as [a normal read](../i2c-clean/), beside a wire whose fast edges leak into SCL and SDA. 14 spikes of about 0.1 µs are on the lines.

**Why they get in**: two wires side by side act as a small capacitor. When the voltage on one changes suddenly, part of the jump reaches the other. While SCL and SDA are high, only the pull-up resistors hold them, and those pull back weakly, so the spikes remain clear to see. More in [a neighbouring wire leaks in](../noise/#a-neighbouring-wire-leaks-in).

## What to look at

- Thin vertical lines on SCL and SDA where nothing should change. WireSkein finds them by itself (the *Thin pulse* and *Bouncing edge* frames); zoom in on one to see its shape: a sudden jump, then a quick return.
- The voltage lines tell a spike from a real edge: a real rise is rounded by the pull-up and stays up.
- A spike on SCL can count as an extra clock, and every bit after it is off by one. A spike on SDA while SCL is high can look like a start or a stop.
- WireSkein still reads the bytes: it ignores pulses this short beside the bus's clock. Your microcontroller may not. An I2C input made for 400 kHz must ignore spikes up to 50 ns; these are longer.

## Usual causes and what to do

- SCL or SDA runs beside a fast wire (SPI clock, PWM, a motor's supply). Move them apart, or put a ground wire between them.
- Long jumper wires with one ground at the far end. Shorten them, and add a ground wire beside the signals.
- The logic analyzer's own leads: check that its ground is connected near the signals before blaming the circuit ([connecting the instrument](../connecting/#gnd-near-and-short)).
- A smaller pull-up (2.2 kΩ to 4.7 kΩ) also makes the high level harder to disturb.

## To catch it on your own lines

Nobody knows when the next spike comes. [Catching a fault that happens only now and then](../rare-fault/) explains two ways: a long recording, and waiting with a trigger.
