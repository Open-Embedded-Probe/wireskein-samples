# I2C: two sensors with the same address, behind a switch

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: two sensors with the same address, behind a switch](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-switch/i2c-switch.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-switch/i2c-switch.wireskein) ・ [i2c-switch.wireskein](i2c-switch.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

Two temperature and humidity sensors of the same kind (SHT40, address `0x44`). Two parts with one address cannot share a bus, so an I2C switch (TCA9548A, `0x70`) stands between, with one sensor on each of two channels. This is how it should look.

## What to look at

[![The switch set to channel 0, then the sensor told to measure](zoom.svg)](zoom.svg)

- **Before each talk with a sensor, one byte is written to the switch.** `01` to `0x70` is channel 0, `02` is channel 1. The bit's place chooses, not the number: channel 2 is `04`, channel 3 is `08`.
- **What is said to the two sensors looks exactly the same.** Only the byte last written to the switch tells which one it is.
- **WireSkein gives each channel a row**: `SHT4x 0x44 ch 0` says 21.40 °C, `SHT4x 0x44 ch 1` says 27.80 °C.
- The switch stays on a channel until it is written again.

## When something is wrong

- **Both sensors always say the same.** The switch is not switched. Look for a write to `0x70` before each reading.
- **The two values are swapped.** The switching is one step late. Switch before the measurement is started, not after it is read.
- **The value is neither sensor's, or its check (CRC) fails.** With two channels chosen at once (`03`), both sensors answer at the same time and their bits mix. See [two of the same sensor, and the values are wrong](../i2c-same-address/README.md).
- **Nobody answers at `0x70`.** The pins A0 to A2 set the switch's address, `0x70` to `0x77`. Its RESET pin has to be high.
- **The switch answers, a sensor behind it does not.** Each channel's own bus needs pull-up resistors too.
- **There is another `0x44` in front of the switch.** It answers whatever the channel, together with the one behind.
