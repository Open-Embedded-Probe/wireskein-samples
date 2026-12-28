# SPI: a sensor goes wrong once an SD card is connected

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How SPI works](../spi-clean/README.md)

[![SPI: a sensor goes wrong once an SD card is connected](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-shared-miso/spi-shared-miso.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-shared-miso/spi-shared-miso.wireskein) ・ [spi-shared-miso.wireskein](spi-shared-miso.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

An SPI pressure sensor (a BME280) works on its own. Connect an SD card module to the same wires, and the sensor is no longer found, or its values make no sense. The SD card itself works.

The program is right. **The SD card module keeps driving MISO while nobody is talking to it.**

## First: SPI wires can be shared

Several parts can share three of SPI's wires: CLK, MOSI and MISO. Each part has a CS of its own, and that says which one is being spoken to.

| Wire | How many | Who drives it |
|---|---|---|
| CLK, MOSI | one each, for all the parts | always the microcontroller |
| CS | one for each part | always the microcontroller |
| MISO | one, for all the parts | **only the part whose CS is low** |

MISO is the only one whose driver changes. So there is a rule: a part whose CS is high **lets go of MISO**. It puts out neither high nor low, as if it were not connected at all. Data sheets call this *high impedance*, *Hi-Z* or *tri-state*.

If a single part breaks this rule, it collides with the answers of all the others.

## What to look at: lows that do not come down

In this recording the microcontroller first talks to the SD card (`CS_SD` is low) and then to the sensor (`CS_BME` is low). Compare how low MISO gets.

- **While the SD card answers**, its lows reach 0 V.
- **While the sensor answers**, its lows stop at 1.26 V.

[![While the sensor answers, the lows of MISO stop at 1.26 V](zoom.svg)](zoom.svg)

The sensor pulls the wire low while the SD card module goes on driving it high. The two outputs pull against each other, and the voltage stops in between. WireSkein finds these lows by itself and puts a frame around them. The rows of what it read say which part they are of, by the name of its CS (`SPI MISO · CS_BME`).

For a 3.3 V part, 1.26 V is neither low nor high. Most microcontrollers promise to read up to 0.3 times the supply (about 1.0 V) as low, and from 0.7 times the supply (about 2.3 V) as high. Nothing is promised in between. With the very same wiring it **may work or not, depending on the board and the temperature**.

WireSkein reads with a threshold it works out from the voltages, so it does read the sensor's values here. That does not mean a microcontroller will.

## Compare: a module that lets go

[![The lows reach 0 V with both parts](spi-shared-good.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-shared-miso/spi-shared-good.wireskein)

The same exchange, with a module that lets go of MISO ([open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/spi-shared-miso/spi-shared-good.wireskein) ・ [spi-shared-good.wireskein](spi-shared-good.wireskein)). The lows reach 0 V while the sensor answers, too.

## Why it does not let go

The SD card itself lets go when its CS goes high. The trouble is a chip in front of the card.

Modules that also work with 5 V microcontrollers carry a chip that adapts the voltages (a 74LVC125, for example). It has a pin that switches its output off. On some cheap modules this pin is simply **tied to GND**, so the chip drives MISO all the time, whatever CS says.

With the SD card alone you never notice. The trouble starts when you add another part.

## How to make sure

1. **Take off only the MISO wire** of the SD card module. If the sensor now reads correctly, the module is the cause.
2. To see it in the waveform, connect MISO to GND through 10 kΩ while both CS lines are high. **If MISO stays high, some part has not let go.** If all have, it falls close to 0 V. With a pull-up resistor for MISO on a module, it ends somewhere in between.

## How to fix it

The easiest and surest come first.

1. **Use two SPI buses**: if the microcontroller has two (an ESP32, an RP2040), give the SD card one of its own. Then nothing can collide.
2. **Use another module**: on a 3.3 V only module, which just brings out the card's contacts, the card lets go by itself. A 3.3 V microcontroller does not need the chip that adapts the voltages. Do not connect such a module straight to a 5 V microcontroller.
3. **Put a resistor into MISO**: 1 kΩ in series, between the module's MISO pin and the shared wire. It weakens the module's output, so the sensor wins when it pulls low, and the lows come down to about 0.1 V. In exchange the card's answers rise more slowly, so keep the card's clock to a few MHz.
4. **Rewire the chip**: cut the pin that switches the output off from GND, and connect it to the card's CS. This takes fine soldering.

**Do not leave it like this.** While the two outputs collide, about 50 mA flows, and that harms the parts.

## What looks similar

- **The sensor fails only right after start-up**: the SD card's CS was not high before the sensor was read. Just after start-up the CS pins are not outputs yet, and the card may think it is being spoken to. At the start of the program, **set every CS high first**, and only then use SPI.
- **Only the first read after talking to the SD card is wrong**: an SD card does not let go when CS goes high, but at the next clock after it. Send one byte of `ff` after CS goes high. Most libraries do this for you.
- **The SD card does not even start**: see [SD card: it is not recognized](../sd-no-answer/README.md).
- **The lows are always too high, and there is only one part**: two outputs are wired together, as in [UART: TX wired to TX](../uart-tx-tx/README.md).
