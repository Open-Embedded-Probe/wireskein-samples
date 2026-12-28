# I2C: SDA stays low and the bus is stuck

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/#first-how-i2c-works)

[![I2C: SDA stays low and the bus is stuck](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-stuck/i2c-stuck.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-stuck/i2c-stuck.wireskein) ・ [i2c-stuck.wireskein](i2c-stuck.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The microcontroller starts again in the middle of a read, and from then on every I2C call fails (*bus busy*, a timeout). Starting it once more does not help; taking the power away does.

## What to look at

- The read (`0x48`, R) stops in its third bit. SCL goes high and stays there: the microcontroller has let go of the bus.
- **SDA stays low** (the frame WireSkein puts there by itself). The chip was sending a 0 when the clock stopped, and it waits for the next clock before it goes on. It is not broken; it does not know that the other side started again.
- While SDA is low nobody can make a start, which is SDA *falling* while SCL is high. So the microcontroller's I2C hardware says that the bus is busy.
- Then the cure (marked *9 clocks* on SCL): the master clocks SCL without touching SDA. The chip sends the rest of its byte (`19`), finds no ACK in the ninth bit, and lets go. A stop (P), and the same read works again.
- How far the chip had got is not known, but nine clocks are always enough: a byte and its ACK.

(The bus is held for 0.25 ms here to fit in the picture. In truth it lasts until somebody does something.)

## Usual causes and what to do

- The microcontroller was reset and the chip was not: a watchdog, a debugger, a new program loaded, the reset button, a short dip of the supply. Do the nine clocks and a stop **every time the program starts**, before the I2C hardware is set up: SCL as an open-drain output, SDA left as an input.
- Many libraries have it as a function: *bus recovery*, *bus clear* or *unstick*. The I2C specification describes it under *Bus clear*.
- Give the chip's reset pin, or a switch for its supply, to the microcontroller, for the chips that nine clocks do not free.
- A spike on SCL can do the same without any reset: the chip counts one clock more than the master ([spikes](../i2c-spikes/)).
- If it is **SCL** that stays low, clocks cannot help: a chip is stretching the clock without end, or something is shorted. Take the chips off one by one.
- If SDA is low from the moment the power comes, look for a short, for a chip without its supply, and for the pull-up.
