# I2C: a clock, a sensor and a small OLED display on one bus

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: a clock, a sensor and a small OLED display on one bus](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-parts/i2c-parts.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-parts/i2c-parts.wireskein) ・ [i2c-parts.wireskein](i2c-parts.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

Three common parts share the two wires: a clock (DS3231), a temperature and humidity sensor (SHT40) and a 0.96 inch OLED display (SSD1306). A program sets the display up, reads the time, measures, and draws `21.4` on the display. This is how it should look.

## What to look at

[![The time read from the clock](zoom.svg)](zoom.svg)

- **Who is being talked to is the first byte.** `0x3C` is the display, `0x68` the clock, `0x44` the sensor.
- **What was said has a row for each part**, under the bus: `read the time: 2026-12-27 15:31:05`, `temperature 21.40 °C, humidity 47.36 %RH`, `display on`. Compare it with what your program prints.
- **The clock has its numbers in decimal, one digit to each four bits.** `15` read from it is fifteen, not twenty-one. The picture is where they are read.
- **The gap of about 8 ms** is the sensor measuring. It does not answer in that time.
- The display takes two kinds of bytes. After `00` come commands, after `40` the dots, eight in a column to each byte.

## When something is wrong

- **The time is `2000-01-01`, or starts again at each power up.** The clock's battery is empty or missing ([the clock goes back to 2000](../rtc-lost/)).
- **The hour or the minute is a little too large** (`21` for 15 o'clock). The program does not turn the clock's decimal digits into a number.
- **The sensor is asked and does not answer.** If it is asked within the gap, wait longer. If it never answers ([nobody answers the address](../i2c-nak/)), look at its address: the SHT4x is made with `0x44`, `0x45` and `0x46`.
- **The display stays dark, though it answers.** See whether `charge pump on` and `display on` are among the commands. WireSkein marks a display that is never turned on ([other parts that are dark until turned on](../max7219-dark/#other-parts-that-are-dark-until-turned-on)).
- **The picture is two dots to the side, with a strip of noise at the edge.** The display is an SH1106 (common at 1.3 inch), not an SSD1306. Choose it in the library.
- **A part is not named here.** WireSkein names a part by what it answers: its identity, a check, or a time. An address alone could be many parts.
