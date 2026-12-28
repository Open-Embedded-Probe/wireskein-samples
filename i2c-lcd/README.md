# I2C: writing on a character display

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: writing on a character display](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-lcd/i2c-lcd.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-lcd/i2c-lcd.wireskein) ・ [i2c-lcd.wireskein](i2c-lcd.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A display of two rows of 16 characters (HD44780) with an I2C board (PCF8574) on its back. `25.5°C` is written on the first row and `48 %` on the second. This is how it should look.

A PCF8574 only puts each byte it receives out on its eight pins. The display's pins are behind them, so the text cannot be seen in the bytes on the I2C bus.

**The display's pins**: besides the data lines there are three control lines. **RS** says whether it is a character or a command, **RW** whether to read or to write, and **E** tells the display to take the data. It takes it as E falls from high to low.

## What to look at

[![One character written](letter.svg)](letter.svg)

- **One character takes six writes.** It goes in two halves of four bits, and each half takes three writes: the value, E high, E low. The picture is a `2` (`0x32`): `39 3D 39` is the upper half, `3`, and `29 2D 29` the lower, `2`.
- In each byte the upper four bits are the data. Below them are the backlight, E, RW and RS. RS is 1 for a character and 0 for a command.
- WireSkein puts the six together and writes the text the display received: `"25.5°C"` and `"48 %"`.
- The first four groups, with gaps between them, are the fixed steps that switch the display to four bits at a time. The gap of about 1.6 ms later on waits for the display to clear itself.

## When the display is wrong

- **The backlight is on, but there is nothing, or a row of blocks.** If the text can be read here, the sender is right. Turn the contrast trimmer on the back.
- **Nothing answers at the address.** A PCF8574 is at `0x20` to `0x27`, a PCF8574A at `0x38` to `0x3F`. The boards look the same.
- **Two odd characters instead of `°`.** The display's character codes are not UTF-8. On a display with katakana, `°` is the single byte `0xDF`.
- **Everything is garbled from some point on.** When one half is lost, all the halves after it are paired wrongly. Suspect noise on the supply, or waits that are too short in the first steps.
- **The screen is slow to change.** At 100 kHz a character takes about 1.2 ms, and all 32 take about 40 ms. Write only the characters that changed.
