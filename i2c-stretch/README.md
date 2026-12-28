# I2C: the chip holds the clock

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: the chip holds the clock](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-stretch/i2c-stretch.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-stretch/i2c-stretch.wireskein) ・ [i2c-stretch.wireskein](i2c-stretch.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

**This is a working bus.** A humidity sensor (`0x40`, an SHT21 and its kind) is told to measure (`E5`) and is read at once. The value is not ready yet, so the sensor holds SCL low until it is. This is called *clock stretching*, and I2C allows it.

## What to look at

- The write (`E5`) and the address of the read go at 100 kHz. Then SCL stays low (WireSkein says so by itself: the *Clock stretch* frame, with how long).
- **The hold comes after an ACK**, between two bytes. The sensor has answered to its address, so it is there and it has understood.
- When the sensor lets go, the clock goes on as if nothing had been, and the three bytes come: `68 3A`, the humidity (44.9 %), and `7C`, their checksum.
- Nothing on the wire says *who* holds the clock. Only the place tells: a master has no reason to wait there.

(The hold is 0.6 ms here to fit in the picture. This sensor's lasts up to 29 ms.)

## When it is a problem

- **The read times out, though the sensor works.** The master's driver gives up too early. Give it more time: `Wire.setTimeOut()` on an ESP32, `Wire.setClockStretchLimit()` on an ESP8266, `Wire.setWireTimeout()` on an AVR.
- **The first byte after the hold is wrong.** Some masters do not wait as they should. The I2C hardware of the Raspberry Pi's BCM283x chips is known for it, and so are simple I2C routines written in software that never look at SCL. Use a slower clock, a software I2C that does wait, or a command that does not stretch.
- **Everything else on the bus waits, too.** A display on the same two wires stands still for those 29 ms.
- Many sensors have a second command that does not stretch (`F5` for this one, *no hold master*). The master asks again and again, and the sensor does not answer to its address until it is ready. Such a NAK is no fault either.
- If SCL **never** comes back, it is no stretching any more: the chip hangs, or something is shorted. Take the chips off one by one ([a stuck bus](../i2c-stuck/)).
