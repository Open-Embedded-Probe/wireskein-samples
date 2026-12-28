# I2C: a real temperature and humidity sensor

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: a real temperature and humidity sensor](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-sensor/i2c-sensor.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-sensor/i2c-sensor.wireskein) ・ [i2c-sensor.wireskein](i2c-sensor.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

**Taken from real hardware**: the SHT30 sensor (address 0x44) of an M5Stack ENV III unit gives the result of a measurement (100 kHz, captured at 2 MS/s). A little earlier the controller wrote the command to measure, `0x2C 0x06`.

## What to look at

- The six bytes after `R 0x44` are the answer: **temperature (2 bytes), a check byte, humidity (2 bytes), a check byte**.
- The temperature is `0x5E6D`. By the data sheet's formula, −45 + 175 × 0x5E6D ÷ 65535 = **19.55 °C**.
- The humidity is `0xA376`: 100 × 0xA376 ÷ 65535 = **63.85 %**. The microcontroller's program printed the same values.
- The third byte, `0xFC`, and the sixth, `0x0D`, are a CRC-8 (polynomial 0x31, starting at 0xFF) of the two bytes before each. If it matches, nothing was damaged on the way.
- SDA has three thin highs of about 1 µs (at 232, 412 and 592 µs), each just after an ACK: **the moment the line passes from the controller to the sensor**, neither pulling it down. SCL is low then, so nothing is misread.
- The NAK after the last byte is normal: the controller says it needs no more.

## When the value looks wrong

- Work the value out by hand from the six bytes. **If the bytes on the wire are right, the fault is in the program's arithmetic**: the order of the high and low bytes, a sign, a factor in the formula.
- If a CRC does not match, suspect the wires: compare with [a weak pull-up](../i2c-weak-pullup/) and [spikes](../i2c-spikes/).
- If `R 0x44` gets a NAK, the measurement is not finished yet, or [the device is not found](../i2c-nak/).
