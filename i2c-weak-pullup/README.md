# I2C: the pull-up is too weak

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: the pull-up is too weak](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-weak-pullup/i2c-weak-pullup.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-weak-pullup/i2c-weak-pullup.wireskein) ・ [i2c-weak-pullup.wireskein](i2c-weak-pullup.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The same exchange as [a normal read](../i2c-clean/), with 47 kΩ pull-ups where 4.7 kΩ would be right. It still works here, with little to spare.

**Why it is slow**: an I2C part only pulls the line low. The pull-up resistor to the supply brings it back to high. The wires and inputs act as a small capacitor, and the voltage rises only as fast as the current through the resistor fills it. Ten times the resistance takes ten times as long. More in [the rise is too slow](../noise/#the-rise-is-too-slow).

## What to look at

- The voltage lines rise as a slow curve, like a shark's fin. SCL is pulled down again before it reaches 3.3 V.
- On the digital line made of it (*└ digital* under SCL), SCL is high for about 2.5 µs, half of the 5 µs it should be. **A logic analyzer shows this line alone, and it looks clean**: only the short high time gives it away.
- The rise (30 % to 70 %) takes about 2.8 µs. I2C allows 1 µs at 100 kHz and 0.3 µs at 400 kHz.
- At 400 kHz the same circuit would fail: the line would be pulled down before it is ever read as high.

## Usual causes and what to do

- Only the microcontroller's internal pull-ups are on (often 20 to 50 kΩ). Add resistors: 4.7 kΩ to 3.3 V is a usual start, 2.2 kΩ for 400 kHz or long wires. What each resistor is good for, and what it costs in current: [choosing a pull-up resistor](../signal/README.md#choosing-a-pull-up-resistor-i2c).
- Too much wire or too many devices: each adds capacitance, and the rise takes longer in proportion.
- No time to change the circuit? Lower the clock.
- Do not go too small either: the devices must be able to pull the line low (3 mA at least; about 1 kΩ is the limit at 3.3 V). What happens below that: [too small](../signal/README.md#too-small-the-low-does-not-get-low).
