# I2C: nobody answers the address

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: nobody answers the address](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-nak/i2c-nak.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-nak/i2c-nak.wireskein) ・ [i2c-nak.wireskein](i2c-nak.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The master calls 0x48 three times and nobody answers. This is the most common I2C trouble, and the waveform is electrically fine.

## What to look at

- In the ninth bit (marked *no ACK*) SDA stays high. A device that is there would pull it low.
- The master gives up at once with a stop (P), then tries again.
- The clock, the levels and the rises are all as in [a normal read](../i2c-clean/). So the wires reach the logic analyzer, and the master and the pull-ups work.
- A NAK is not always a fault: compare the one after the *last byte* of a normal read.

## Usual causes and what to do

- The address is wrong. Look at the device's address pins (A0 to A2), and whether the datasheet gives the address in 7 bits (0x48) or 8 (0x90). Giving 0x90 to a library that wants 0x48 is the classic mistake. If you do not know the address, [look for it with a scanner](../i2c-scan/).
- The device has no power or ground, or is held in reset.
- Its SDA or SCL is not connected, or the two are swapped **at the device**. Probe at the device's own pins.
- It is busy: an EEPROM does not answer for some 5 ms after a write ([read straight after a write, it gives 255](../eeprom-busy/)), and a sensor may need time after power-on. Then a later try is answered.
