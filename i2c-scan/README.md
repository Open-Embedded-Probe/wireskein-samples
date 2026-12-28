# I2C: finding the connected parts with a scanner

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/README.md#first-how-i2c-works)

[![I2C: finding the connected parts with a scanner](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-scan/i2c-scan.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-scan/i2c-scan.wireskein) ・ [i2c-scan.wireskein](i2c-scan.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The first thing to run after connecting I2C parts is an "I2C scanner", a short program found among the Arduino examples and elsewhere. It lists the addresses of the parts. This recording shows the wires while a scanner runs, and how it should look.

## First: what a scanner does

An I2C address is a number of 7 bits. The scanner calls all 112 usable ones in turn, from `0x08` to `0x77`. It sends no data. It only looks at **whether anyone answers the call**.

- **An answer (ACK)**: there is a part with that number.
- **No answer (NAK)**: there is none. During a scan, many NAKs are normal.

In everyday communication a NAK is bad news: the part was not found. During a scan you can ignore them.

## What to look at

- The same short exchange, 112 times in a row. WireSkein sums it up as an **address scan**, and does not count each NAK as a problem.
- Three answered: a small display (OLED) at `0x3c`, the memory on a clock module at `0x57`, and the clock itself at `0x68`.

[![Around 0x3c, close up: only there is SDA low at the ninth bit](zoom.svg)](zoom.svg)

- Close up, SDA stays high at the ninth bit of `0x3b` and `0x3d`, and is low at that of `0x3c`. It is the part that pulls it low, not the microcontroller.

**Two things are connected, but three addresses were found.** The clock module carries a clock chip and a memory chip. Modules with more than one part on them are common.

## Reading the result

### Nothing is found

Every call ends in NAK. Check these in order.

1. Are the part's supply and GND connected?
2. Are SDA and SCL the wrong way round?
3. Do the pin numbers in the program match the wiring? The default SDA and SCL pins differ from board to board.
4. Are there pull-up resistors? If the highs do not get all the way up, see [the pull-up is too weak](../i2c-weak-pullup/README.md).

If there is no waveform at all, it is number 3. If there is one, with nothing but NAKs, suspect number 1 or 2.

### Every address is found

SDA is stuck low. No part is answering: the line is always low, so every call looks acknowledged. Some libraries report an error instead. See [SDA stays low and the bus is stuck](../i2c-stuck/README.md).

### It stops halfway and never ends

SCL is stuck low, or there is no pull-up resistor. The microcontroller waits for SCL to go high, for ever.

### The number is not the one in the data sheet

- **It is exactly half** (the data sheet says `0x90`, the scanner `0x48`): nothing is wrong. The data sheet writes the address with 8 bits, including the one that says read or write. In your program, use the number the scanner shows.
- **It is off by one or two**: a pin or a solder jumper on the module has changed the address. The scanner is right, so use its number.

### Fewer than you connected

Two parts with the same address show up as one. See [two of the same sensor, and the values are wrong](../i2c-same-address/README.md).

## What a scanner cannot tell you

- **Which part it is.** Many parts share a number. `0x68` is used by the DS3231 clock, and by the MPU-6050 motion sensor as well.
- **Whether it works.** The part answered its call, but nothing was read or written. If a scan finds the part but you cannot read its values, record a real read and look at that.
