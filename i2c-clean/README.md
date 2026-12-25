# I2C: a normal read

[日本語](README.ja.md)

[![I2C: a normal read](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/i2c-clean/i2c-clean.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://raw.githubusercontent.com/open-embedded-probe/wireskein-samples/main/i2c-clean/i2c-clean.wireskein) ・ [i2c-clean.wireskein](i2c-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

An LM75 temperature sensor (address 0x48) is asked for its temperature at 100 kHz. Compare the other I2C samples with this one: they are the same exchange with one thing wrong.

## What to look at

- **S** (start): SDA falls while SCL is high. **P** (stop): SDA rises while SCL is high. At any other time SDA changes only while SCL is low.
- Each byte is 8 bits and a ninth, the acknowledge. The receiver pulls SDA low (0) in the ninth to say "received".
- `W 0x48`, `0x00`: the master chooses register 0, the temperature.
- The second S, with no P before it, is a *repeated start*: the direction changes to read without letting go of the bus.
- `R 0x48`, `0x19`, `0x80`: the sensor answers 0x1980, which is 25.5 °C.
- The **NAK** after the last byte is normal: the master says "no more, thank you".
- On the voltage lines, the falls are sharp and the rises are rounded. A transistor pulls the line down; only the pull-up resistor (4.7 kΩ here) brings it up.
