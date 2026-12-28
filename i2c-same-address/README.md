# I2C: two of the same sensor, and the values are wrong

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How I2C works](../i2c-clean/README.md#first-how-i2c-works)

[![I2C: two of the same sensor, and the values are wrong](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-same-address/i2c-same-address.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-same-address/i2c-same-address.wireskein) ・ [i2c-same-address.wireskein](i2c-same-address.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

One temperature and humidity sensor (an SHT40) reads correctly. To measure indoors and outdoors, you connect a second one to the same wires. Now reading fails, or gives a value that neither sensor measured.

The two sensors have **the same address**, so both answer at the same time.

## First: an address says which part is meant

I2C puts many parts on two wires, SCL and SDA. The microcontroller picks one by the **address** it sends first. An SHT40's address is `0x44`. Parts of the same type all leave the factory with the same address.

With two parts at one address, both think they are being called. Both take the command, both measure, and **both answer at the same moment**.

## What happens on the wire when both answer

An I2C part does one of two things: it pulls the wire low, or it lets go. A pull-up resistor makes the wire high. So two parts that answer at once do not damage each other.

Instead, their bits mix. **If either one pulls low, the wire is low.** It is high only where both let go.

| | The bits it means to send (first byte of the temperature) | Value |
|---|---|---|
| Sensor 1 | `0110 0001` | `61` |
| Sensor 2 | `0110 1010` | `6a` |
| On the wire | `0110 0000` | `60` |

The mixed value is not the average, and not one of the two. It is **never larger than either**. In this recording the real temperatures are 21.40 °C and 27.80 °C. The number on the wire works out to 20.63 °C. That looks perfectly reasonable, which is what makes this hard to notice.

## What to look at: a clean waveform, and checksums that do not fit

- The address and the command are acknowledged. The voltages and the rises are fine. **From its shape alone, nothing is wrong with this waveform.**
- **Not one checksum (CRC) in the answers fits.** An SHT40 sends one check byte after every two bytes. A mixed value no longer fits a mixed checksum.
- WireSkein marks each such answer with `wrong CRC`. If two or more answers come and none ever fits, it suggests that two parts may share the address.

[![An answer close up: its checksum does not fit](zoom.svg)](zoom.svg)

Noise makes a checksum fail **now and then**. If it fails **every time**, suspect two parts at one address.

## Compare: one sensor only

[![With one sensor, the temperature and the humidity are read](one-sensor.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-same-address/one-sensor.wireskein)

The same program with sensor 2 taken off ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/i2c-same-address/one-sensor.wireskein) ・ [one-sensor.wireskein](one-sensor.wireskein)). The checksums fit, and it reads 21.40 °C.

## How to make sure

1. **Take one off, then the other.** If each reads correctly alone and they go wrong together, they share an address.
2. **An I2C scanner does not tell you.** It lists the addresses that answer. Two parts that answer together show up as a single `0x44`. If it lists fewer addresses than you have parts, some of them share one.

Parts of different types can share an address, too. `0x44`, for example, is used by the SHT30, the SHT40 and, depending on its setting, the INA219 current sensor.

## How to fix it

1. **Change one address**: look for a pin or a solder jumper marked `ADDR`, `A0` or `SDO`, and change it on one of the two. An SHT30 goes to `0x45` with `ADDR` high. A BME280 has `0x76` or `0x77`, set by `SDO`. Change the address in the program as well.
2. **Buy the version with another address**: an SHT40 has no address pin. A letter in the part number sets its address (`SHT40-AD1B` is `0x44`, `SHT40-BD1B` is `0x45`), so make the second one the other version.
3. **Use two I2C buses**: with a microcontroller that has two (an ESP32, an RP2040), connect one sensor to each.
4. **Use an I2C switch**: a TCA9548A lets you switch between up to eight parts of the same address. See it at work in [two sensors of one address, behind a switch](../i2c-switch/README.md).

## Some parts have no checksum

Many temperature sensors, the LM75 for one, send no checksum. Then the mixed value is simply shown as a temperature, with no error. When you use two of the same part, check their addresses first, even if the values look right.
