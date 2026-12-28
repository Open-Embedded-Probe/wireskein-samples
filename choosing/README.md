# Choosing an instrument: logic analyzer or oscilloscope

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [Sample rate](../sampling-speed/README.md)

[![One row of pulses four times: all different on an oscilloscope, almost the same on a logic analyzer](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/choosing.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/choosing.wireskein) ・ [choosing.wireskein](choosing.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

Instruments for looking at waveforms come in many kinds and at many prices. This page first compares, on real shapes, **what each kind shows and what it hides**. Then it goes through the choice in order: how many lines, how fast, and for how long.

If you are in a hurry:

- **Your first instrument**, for a microcontroller and its sensors: a logic analyzer. We suggest an **ESP32-P4** board with the OEP firmware.
- **More than 8 lines, or signals above 10 MHz**: a USB 3 instrument, such as **WeAct's CH32H417 board** or a **Sipeed SLogic**.
- **The voltage or the shape is wrong**: you need an oscilloscope. A logic analyzer cannot stand in for it.

## First: the two keep different things

What is on a line is a voltage.

- **An oscilloscope** measures the voltage itself.
- **A logic analyzer** keeps only whether the voltage is above or below a **threshold**, the border between high and low. Each measurement is a single bit, so it can record many lines for a long time.

The picture at the top shows one row of pulses, put out in four ways. For each, the upper line is the voltage as an oscilloscope shows it, and the lower one (LOGIC) is what a logic analyzer has. Its threshold is 1.5 V (dashed).

| Signal | On an oscilloscope | On a logic analyzer |
|---|---|---|
| GOOD | normal | normal |
| SLOW RISE | rises very slowly | a little late, nothing more |
| HIGH ONLY 2.0V | the high is only 2.0 V, too low for a 5 V part | **the same as the good one** |
| LOW ONLY 1.0V | the low stays at 1.0 V: perhaps two outputs against each other | **the same as the good one** |

Three of the four are faulty, yet every line of the logic analyzer looks clean. When "the logic analyzer shows it is right, but it does not work", look at the voltage.

## Which one to use

| | Logic analyzer | Oscilloscope |
|---|---|---|
| Keeps | high and low only | the shape of the voltage |
| Lines | 8 to 32 | 2 or 4 |
| Length | seconds to minutes, on some much longer | short; at a high rate, often less than a second |
| Good at | reading the data, showing the order of things, waiting for a rare fault | voltage, rise time, ringing, noise, the supply |
| Bad at | anything wrong with the voltage | many lines; reading long exchanges |

By symptom:

| Symptom | Start with |
|---|---|
| A sensor does not answer, values are wrong, text is garbled | the logic analyzer |
| It fails only now and then | the logic analyzer: record for long, then look for the place |
| It stopped working when 3.3 V was connected to 5 V | the oscilloscope |
| It stopped working with longer wires | the oscilloscope |
| The microcontroller restarts by itself | the oscilloscope, on the supply |
| You want to know which part of the program is slow | the logic analyzer |

### Instruments that take both at once

A **mixed signal oscilloscope** (MSO) is an oscilloscope with 8 or 16 inputs of a logic analyzer added.

**Saleae's** Logic series is the other way round: a logic analyzer that also measures voltage. It records the voltage and the high/low of one line at the same time.

- The benefit is that you see the voltage at the very moment the data went wrong, without lining up two recordings.
- The analog side is much slower than the digital one. The highest published rates are 100 MS/s digital and 10 MS/s analog for the Logic 8, and 500 MS/s digital and 50 MS/s analog for the Logic Pro 8 and Pro 16. At 10 MS/s you cannot see a swing faster than a few MHz. For that you need an oscilloscope.
- Analog data is large, so using more lines slows everything down.

The recordings of this collection go the opposite way. They hold voltages only; WireSkein makes the high/low lines from them and reads the bus. It can do the same with a recording from an oscilloscope, if it has all the lines of the bus ([open a saved CSV and read what is in it](../scope-csv/README.md)).

## Using both together

1. **Record all the lines for a long time with the logic analyzer.** Find which exchange failed, and where.
2. **Pick one or two lines at that place**: SDA if nobody answers an address, CLK if there is an extra clock.
3. **Connect the oscilloscope to those lines**, right at the pins of the part that receives.
4. **Set the trigger.** Use something you found with the logic analyzer, such as CS going low. Better still, let your program set a spare pin high when it fails, and trigger on that. This is the surest way.

To record one moment with both, **connect one line to both**, CS for example. Its edges let you line up the two recordings afterwards. Connect the ground of both.

On many oscilloscopes the ground clip of the probe is connected to the earth of the mains socket. **Connect it to the ground of the circuit and nothing else.** On a supply line it makes a short circuit.

## How many lines do you need?

Count the lines of the buses you want to see.

| Bus | Lines |
|---|---|
| UART | 1 (one direction) or 2 |
| I2C | 2 |
| SPI | 4, and one more CS for each further part |
| SPI with four data lines | 6 |
| I2S | 3 or 4 |
| SPI display + touch + SD card | about 8 |
| Display with an 8-bit parallel bus | 11 to 13 |

Add interrupt and reset lines, and pins that your program uses as signs. **Allow one or two for such signs; they are worth it.**

For most hobby projects 8 lines are enough. You need 16 for parallel buses, or to see several buses at once.

## Lines × rate = data to carry

The box of a logic analyzer says something like "16 channels, 200 MS/s". That does **not always mean all the lines, at that rate, for a long time**. The limit is how much data can be carried to the computer.

One measurement of one line is one bit, so the sum is easy:

> data (MB/s) = lines × rate (MS/s) ÷ 8

8 lines at 40 MS/s are 40 MB a second. With 16 lines, 20 MS/s make the same 40 MB.

| USB | Nominal speed | What it really carries, roughly | Rate with 8 lines | Rate with 16 lines |
|---|---|---|---|---|
| USB 1.1 (Full Speed) | 12 Mbps | under 1 MB/s | under 1 MS/s | under 0.5 MS/s |
| USB 2.0 (High Speed) | 480 Mbps | 40 MB/s | 40 MS/s | 20 MS/s |
| USB 3 (5 Gbps) | 5 Gbps | 400 MB/s | 400 MS/s | 200 MS/s |
| USB 3.2 Gen 2 (10 Gbps) | 10 Gbps | 800 MB/s | 800 MS/s | 400 MS/s |

The two columns on the right are the limits set by USB alone. An instrument may reach the limit of its own sampling first.

The point to remember: **USB 2.0 instruments all stream at nearly the same speed, whatever they cost.** The limit is USB, not the instrument.

### How fast a signal can you see at 10 times?

Aim for 10 times the signal, as the page on the [sample rate](../sampling-speed/README.md) explains. At 5 times you can read signals twice as fast as these.

| Streaming instrument | 4 lines (one SPI bus) | 8 lines |
|---|---|---|
| USB 2.0 (40 MB/s) | 80 MS/s: up to 8 MHz | 40 MS/s: up to 4 MHz |
| CH32H417 (5 Gbps, 200 MS/s at most) | 200 MS/s: up to 20 MHz | 200 MS/s: up to 20 MHz |
| SLogic32U3 (10 Gbps, 1400 MS/s on 4 lines) | 1400 MS/s: up to 140 MHz | 800 MS/s: up to 80 MHz |

For I2C, UART, CAN, and SPI up to a few MHz, USB 2.0 is enough.

## Streaming, or a memory of its own

There are two ways to record.

- **Streaming**: the data goes to the computer while it is measured. You can record for as long as there is room on the disk, but USB limits the rate.
- **Memory**: the data goes into the instrument's own memory, and to the computer afterwards. This can be faster than USB, but it ends when the memory is full.

How long does a memory last?

| Memory | Recording | Lasts |
|---|---|---|
| 200 KB (inside a microcontroller) | 8 lines at 100 MS/s | **2 ms** |
| 50 million measurements a line (Kingst LA2016) | 16 lines at 200 MS/s | **0.25 s** |
| Streaming | 8 lines at 40 MS/s | 2.4 GB a minute, until the disk is full |

Some instruments compress lines that seldom change, and last longer.

A memory is fast, but **there are not many uses for it**.

- **Good for** things whose moment you know: just after power-on, or one exchange after CS goes low. A trigger starts the recording there.
- **Bad for** things that may happen at any time. A fault that comes about once a minute is hard to catch in 0.25 seconds. And as long as you do not know what the fault looks like, you cannot set a trigger for it.

In hobby projects the trouble is mostly of the second kind. **When in doubt, take an instrument that streams.**

## What does a more expensive one do better?

Besides rate and number of lines, its input circuit is different.

### Can you set the threshold?

[![A 1.8 V signal taken with thresholds of 1.5 V and 0.9 V](threshold.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/threshold.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/threshold.wireskein) ・ [threshold.wireskein](threshold.wireskein)

This is the signal of a 1.8 V part, with a little noise on it.

- **Threshold at 1.5 V** (an instrument fixed to suit 3.3 V signals): the high of 1.8 V is only 0.3 V above it. The noise crosses the border, and **thin pulses appear that are not there**.
- **Threshold at 0.9 V** (set to half of the signal): the same signal is recorded cleanly.

On cheap instruments the threshold is fixed. That is fine for signals of 3.3 V and 5 V. If you look at parts of 1.8 V or less, choose one where you can set it.

### Does it stand up to noise?

[![A line beside a clock, taken over short wires and over long ones](loose-wires.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/loose-wires.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/choosing/loose-wires.wireskein) ・ [loose-wires.wireskein](loose-wires.wireskein)

This is a line that changes slowly, beside a clock. SHORT was measured over short wires with a ground close by, LONG over long wires in a bundle. In LONG, each edge of the clock leaks in from the wire beside it and makes an extra pulse.

**This noise did not come from the circuit. It came in through the wires used for measuring.**

This is where the money goes in a more expensive instrument:

- a ground wire for each line, or shielded wires
- an input that ignores small swings (hysteresis), or parts that clean up the signal
- protection against high voltage and static, and a wider range of voltages it accepts
- less difference in time between the lines

With some care, a cheap one comes quite close:

- **Keep the wires short**, 10 cm or less if you can.
- **Connect the ground right beside the signals.** For fast signals use two ground wires or more.
- **Do not bundle the clock's wire with the others.**
- For fast signals, put a resistor of about 100 Ω in series near the point you measure.

The reverse holds too: with long wires in a bundle, an expensive instrument picks up the same noise. See [the circuit, or the analyzer?](../noise/README.md#the-circuit-or-the-analyzer)

### What voltage may you connect?

Some instruments use the pins of a microcontroller directly as inputs: ESP32-P4, CH32H417, Raspberry Pi Pico. **They take 3.3 V at most, and a 5 V signal connected directly may destroy them.** Bring a 5 V line down with [two resistors](../signal/README.md#too-high-and-it-destroys-the-part), or put a level shifter in between.

## Choosing for real

These are the figures the makers publish, as of December 2026; every rate is a maximum. Those of the ESP32-P4 and the CH32H417 were measured with the OEP firmware. Kingst, SLogic and Saleae were not measured for this page.

| Instrument | Connection | Streams | Memory | Threshold | Good for |
|---|---|---|---|---|---|
| Raspberry Pi Pico | USB 1.1 | under 1 MB/s | about 200 KB | fixed | trying it out if you have one; short recordings only |
| FX2 board, 8 channels | USB 2.0 | 8 lines at 24 MS/s | none | fixed | better than nothing |
| **ESP32-P4 (OEP)** | USB 2.0 | 8 lines at 40, 4 at 80, 2 at 160 MS/s | short recordings of 16 lines at 160 MS/s | fixed | **a first instrument** |
| Kingst LA1010 | USB 2.0 | 16 lines at 16, 6 at 50, 3 at 100 MS/s | none | -4 to +4 V | 1.8 V signals; less noise |
| Kingst LA2016 | USB 2.0 | — | 16 lines at 200 MS/s, 50 million measurements a line | -4 to +4 V | short recordings of fast signals |
| **WeAct CH32H417 (OEP)** | USB 3, 5 Gbps | 8 lines at 200, 16 at 160 MS/s | none | depends on the board's supply setting | **16 lines for long, at a low price** |
| Sipeed SLogic16U3 | USB 3, 5 Gbps | 16 lines at 200, 8 at 400, 4 at 800 MS/s | — | 0 to 6 V | fast signals; 5 V directly |
| Sipeed SLogic32U3 | USB 3.2, 10 Gbps | 32 lines at 200, 16 at 400, 8 at 800 MS/s | — | 0 to 6 V | many lines, and fast |
| Saleae Logic Pro 8 / 16 | USB 3 | 500 MS/s digital, 50 MS/s analog | — | can be chosen | seeing voltage and data together |

### ESP32-P4: a first instrument

With the firmware of [OEP (Open Embedded Probe)](https://github.com/Open-Embedded-Probe/oep-probe-arduino), WireSkein uses it directly.

- It streams 8 lines at 40 MS/s. That is all USB 2.0 can carry, so **a more expensive USB 2.0 instrument does not stream any faster**.
- With fewer lines it goes faster: for UART or I2C, 2 lines at 160 MS/s.
- The pins are chosen in software, so you can look at other lines without moving a wire.
- It also works with [WireSkein in the browser](https://open-embedded-probe.github.io/wireskein/), with nothing to install (in Chrome or Edge, which have WebUSB).
- Choose **a board that brings out the High Speed USB port**. Through a USB-to-serial chip alone it is very slow.
- Its inputs take 3.3 V at most, and the threshold is fixed.

### WeAct's CH32H417: for 16 lines, or faster signals

For a USB 3 board it is very cheap. It takes the OEP firmware too.

- It streams 16 lines at 160 MS/s, or 8 lines at 200 MS/s: 5 to 8 times the data of the ESP32-P4.
- You can also ask for 16 lines at 200 MS/s. That is 400 MB a second, **right at the limit** of 5 Gbps USB. If the computer is late even for a moment, a piece may be missing.
- One line is measured at 200 MS/s at most. That is **not much more** than the 160 MS/s of the ESP32-P4. What you gain is the number of lines you can record at that rate.
- It has no trigger. You stream, and search afterwards.
- It needs a USB 3 port and a cable made for USB 3. On a USB 2.0 port you do not get these rates.
- A minute can take more than 10 GB. You need a fast SSD.

### SLogic32U3: when you want room to spare

Its USB runs at 10 Gbps, so it carries twice as much as the CH32H417. With 16 lines at 400 MS/s, it records even SPI at 40 MHz at 10 times. You can set the threshold too. But the computer also needs a 10 Gbps port. On a 5 Gbps port you get half the rate or less.

### Kingst and other USB 2.0 instruments

You can set the threshold, and the input circuit is a proper one, so there is less noise. For 1.8 V signals that is a clear advantage.

Streaming, though, is still limited by USB 2.0. The LA1010's 3 lines at 100 MS/s are 37.5 MB a second. **If you replace an ESP32-P4 with one for the sake of rate or length, you gain nothing.**

Models with a memory, such as the LA2016, record faster, but for a short time.

### FX2 boards: better than nothing

These are the little boxes sold as "USB logic analyzer 24MHz 8CH". They have been around for long, and there is plenty of information about them.

They are good enough for I2C, UART, and SPI up to about 2 MHz. The threshold is fixed and the input circuit is simple. If you have one, start with it. **If you are going to buy one, we suggest an ESP32-P4 instead.**

### Raspberry Pi Pico: if you have one

The OEP firmware makes it a logic analyzer with 8 lines. But its USB runs at only 12 Mbps, so it takes only short recordings that fit in its memory. It is useful for something like **looking at I2C just after power-on**. It is not suited to long recordings.

## Using it with WireSkein

| Instrument | How |
|---|---|
| OEP probes (ESP32-P4, CH32H417, Pico and others) | connect it by USB, and it is in the list of devices |
| FX2 boards, Kingst LA2016, DSLogic and others | with `sigrok-cli` of [sigrok](https://sigrok.org/) installed, it is in the list of devices |
| Instruments whose maker offers its own sigrok-cli | tell WireSkein where that program is |
| Anything else (Saleae, oscilloscopes) | record and save with the maker's software, then open the file |

sigrok-cli is a command-line program that records from many instruments. Some makers offer a version of it with their own instrument added. For a WeAct board with the firmware it came with, that is `u3logicanalyzer-cli`. The name does not matter: if it is used in the same way as sigrok-cli, add its path in WireSkein under Settings, Devices. Section 5 of [WireSkein's page on devices](https://github.com/open-embedded-probe/wireskein/blob/main/docs/devices.md) has the details.

- Through sigrok-cli you make **one recording of a set length**. You cannot watch it as it runs.
- Which instruments work depends on sigrok-cli and the versions made from it. Before you buy, check that the maker mentions sigrok or PulseView.
- Without sigrok, a VCD or CSV file saved by the maker's software can still be opened in WireSkein.

## In short: the order to decide in

1. **Is it the voltage, or the data?** Voltage: an oscilloscope. Data: a logic analyzer.
2. **How many lines?** Up to 8: an ESP32-P4. More: a CH32H417 or an SLogic.
3. **How many MHz is the fastest signal?** Check that you get 5 to 10 times that with your number of lines.
4. **Do you know when it happens?** If not, take an instrument that streams.
5. **How many volts?** At 1.8 V or less, one with a threshold you can set. At 5 V, one that accepts 5 V, or something to bring it down.

## Where to go next

- [Sample rate: one signal, recorded at different speeds](../sampling-speed/README.md)
- [What a signal is](../signal/README.md): thresholds, voltages, edges
- [Which noise is it?](../noise/README.md): where odd waveforms come from

### Where the figures come from

[Kingst's products](http://www.qdkingst.com/en/products) ・ [Sipeed SLogic16U3](https://wiki.sipeed.com/hardware/en/logic_analyzer/slogic16u3/Introduction) (with a table that compares it to the SLogic32U3) ・ [Saleae's comparison](https://saleae.com/compare-logic) ・ [the WeAct board at CNX Software](https://www.cnx-software.com/2026/11/12/weact-logic-analyzer-v2-a-10-usb-3-0-logic-analyzer-board-compatible-with-sigrok-pulseview/) ・ [capturing with OEP probes](https://github.com/Open-Embedded-Probe/oep-probe-arduino/blob/main/docs/guide/capture.md)
