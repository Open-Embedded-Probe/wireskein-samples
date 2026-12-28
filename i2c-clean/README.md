# I2C: a normal read

[All samples](../README.md) ・ [日本語](README.ja.md)

[![I2C: a normal read](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-clean/i2c-clean.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-clean/i2c-clean.wireskein) ・ [i2c-clean.wireskein](i2c-clean.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

An LM75 temperature sensor (address 0x48) is asked for its temperature at 100 kHz. Most of the other I2C samples are this same exchange with one thing wrong, so compare them with this one.

## First: how I2C works

I2C **connects many parts by two wires**.

| Line | What it does |
|---|---|
| SCL | The clock. It says when to read a bit |
| SDA | The data, in both directions |

- The side that makes the clock and calls is the **master** (also controller; usually the microcontroller). The part that is called answers.
- Each part has an **address**, a number. The master sends the address first, and only the part with that number answers. The `0x` in `0x48` marks a hexadecimal number.
- Inside a part is a row of numbered boxes called **registers**. The data sheet says what is in each, such as "register 0: temperature".
- Every part only pulls a line low. **Pull-up resistors** to the supply bring it back to high. So outputs never fight, however many parts there are ([what a signal is](../signal/#what-moves-the-charge-sets-the-speed)).
- A bit on SDA is **read while SCL is high**. The data therefore has to change while SCL is low.

On the waveform, `S` is a start, `P` a stop, `W` a write, `R` a read, `ACK` means "received" and `NAK` "no answer".

## What to look at

- **S** (start): SDA falls while SCL is high. **P** (stop): SDA rises while SCL is high. At any other time SDA changes only while SCL is low.
- Each byte is 8 bits and a ninth, the acknowledge. The receiver pulls SDA low (0) in the ninth to say "received".
- `W 0x48`, `0x00`: the master chooses register 0, the temperature.
- The second S, with no P before it, is a *repeated start*: the direction changes to read without letting go of the bus.
- `R 0x48`, `0x19`, `0x80`: the sensor answers 0x1980, which is 25.5 °C.
- The **NAK** after the last byte is normal: the master says "no more, thank you".
- On the voltage lines, the falls are sharp and the rises are rounded. A transistor pulls the line down; only the pull-up resistor (4.7 kΩ here) brings it up.

## To measure your own bus

- Connect **three wires: SCL, SDA and GND**, at a chip's pins or a board's connector. The bus can go on working: you only listen, and neither the controller nor the parts act differently. If the bus runs on 5 V, make sure first that your inputs stand 5 V ([connecting the instrument](../connecting/)).
- Take 1 MS/s or more for a bus at 100 kHz, about 8 MS/s for 400 kHz ([sampling speed](../sampling-speed/)). To see how round the rises are, use an oscilloscope.
- If nothing shows up, check first that the program uses the I2C at all. Some parts are talked to only once, just after power-on: start the recording, then reset the microcontroller.
- If it is right most of the time and fails now and then, record for longer ([catching a fault that happens only now and then](../rare-fault/)).
