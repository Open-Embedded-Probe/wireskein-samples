# Connecting the instrument: good and bad ways

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [Choosing an instrument](../choosing/)

[![Connecting the instrument: good and bad ways](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/connecting/connecting.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/connecting/connecting.wireskein) ・ [connecting.wireskein](connecting.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

At the top is a clock. The three lines below it are **one and the same line**, measured with the ground connected in three different ways. The circuit works well in all of them.

When a waveform looks wrong, the cause is often the way it was measured, not the circuit. This page first shows what the connection does to the waveform, and then gives the steps to follow.

## First: a voltage is a difference between two points

A voltage is always the difference between two points. "This line is at 3.3 V" means 3.3 V **seen from GND**.

An instrument measures voltages from its own GND. Connecting only the signal is not enough: a wire has to join the instrument's GND to the GND of the circuit, so that both are at the same height. That wire matters as much as the signal's.

## GND: near and short

- **GND NEAR**: a short ground wire, connected close to the signal. The line goes low once, and the logic below it is right.
- **GND FAR**: a long ground wire, connected far away. A thin pulse appears each time the clock moves. When a signal changes, its current returns through the ground wire. A long wire resists a sudden change of current, so the instrument's GND jumps for a moment, and lines that did not move seem to move.
- **NO GND**: the ground wire was forgotten. The instrument's GND is dragged along by the lines connected to it. Something like the clock upside down appears on another line. It is nonsense, but it looks like a signal, and that is the trap.

**If something strange shows on several lines at once, suspect GND first.**

## A 5 V signal on a 3.3 V input

An instrument that uses a microcontroller's pins as inputs takes 3.3 V at most. Two resistors bring a 5 V line down to 3.3 V: the first between the signal and the input, the second, twice as large, between the input and GND. Does it matter how large they are?

[![A 5 V signal brought down by 1k + 2k and by 10k + 20k](divider.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/connecting/divider.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/connecting/divider.wireskein) ・ [divider.wireskein](divider.wireskein)

A 4 MHz signal goes through two pairs of resistors. When it is slow, both give 3.3 V, as the long high on the right shows.

- **1k + 2k**: a little rounded, but all 8 pulses arrive.
- **10k + 20k**: the voltage neither gets all the way up nor all the way down. Four pulses **merge into one**.

The input and its wire have a capacitance of about 30 pF. To change the voltage, it has to be charged through the resistors. The time this takes is about the two resistors in parallel times the capacitance: 667 Ω × 30 pF = 20 ns for 1k + 2k, and 200 ns for 10k + 20k. At 4 MHz a high lasts only 125 ns, too short for 10k + 20k.

- 1k + 2k is good for a few MHz. It draws 5 ÷ 3k ≈ 1.7 mA.
- For slow signals, such as a UART or a button, 10k + 20k will do.
- **Do not use it on I2C.** Together with the pull-up resistors it changes the voltages of the bus. Use a level shifter, or an instrument that takes 5 V.
- For faster signals use a chip that runs at 3.3 V and accepts 5 V, such as a 74LVC245.

## Connecting changes the signal

[![An I2C clock with no probe, a x10 probe and a x1 probe on it](probe-load.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/connecting/probe-load.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/connecting/probe-load.wireskein) ・ [probe-load.wireskein](probe-load.wireskein)

This is an I2C clock of 400 kHz, with a pull-up of 4.7 kΩ.

- **NO PROBE**: nothing connected.
- **x10 PROBE**: an oscilloscope probe set to ×10. It adds about 12 pF, and hardly anything changes. The input of a logic analyzer with a short wire is much the same.
- **x1 PROBE**: the same probe set to ×1. The full capacitance of the cable is now on the line, 100 pF more. The rise gets slower, and the high that the chips see shrinks from 0.9 µs to **a little under 0.4 µs**. I2C at 400 kHz requires 0.6 µs or more, so **the measurement itself can make the bus fail**.

Lines that a pull-up brings high (I2C, 1-Wire, reset) suffer most.

- Use an oscilloscope probe at **×10**, and set the oscilloscope to match.
- If the circuit stops working when you connect the probe, or **starts working when you do**, suspect this capacitance.

## The order to connect things

1. **Switch the circuit off**, so that a slip onto the next pin does not short anything.
2. **Connect GND**, at a point close to the signals.
3. **Connect the signals.** Keep the wires to about 10 cm, and do not bundle the clock with the others. If you can, measure **at the receiving chip**: that shows the voltage the chip really gets.
4. If you do not know a line's voltage, measure it with a multimeter first, and compare it with the limit of the instrument's inputs.
5. Switch on the instrument first, then the circuit. Current can flow from the signal lines into an instrument that has no power.
6. **Check.** Do the lines that should move do so? Are the high and low voltages sensible? If nothing moves at all, suspect the channel numbers or the contacts.

Write down which line goes to which channel as you connect them. In WireSkein you can name the channels, `SCL` or `TX` for example.

## Dangerous connections

- **Never measure a circuit connected to the mains directly**, such as the inside of a dimmer or a power adapter. It can kill you or start a fire.
- **The ground clip of a benchtop oscilloscope is connected to the earth of the mains socket**, and the ground clips of all channels are connected to each other inside. Clipped to anything but GND, it is a short circuit.
- **Do not put the ground clips of two channels on points of different voltage**, for the same reason. To see the difference between two points that are not GND, measure each with its own channel and subtract.
- **A PC's USB ground is often connected to earth too.** With USB instruments as well, connect the ground wire only to the GND of the circuit.
- **Do not exceed the input's limit**: 5 V on a 3.3 V input, the 12 V of a motor, the ±12 V of RS-232.

## When it does not look right

| What you see | What to suspect |
|---|---|
| Thin pulses on several lines at once | GND far away or come off |
| Thin pulses on one line, together with its neighbour's edges | Wires bundled together ([A neighbouring wire leaks in](../noise/#a-neighbouring-wire-leaks-in)) |
| Slow waves while nothing happens | The wire has come off ([Nothing drives the line](../noise/#nothing-drives-the-line)) |
| Always high, or always low | The wrong channel or a bad contact. Or the line really does not move |
| Pulses merged, corners rounded | Resistors too large, a ×1 probe |
| The circuit behaves differently once connected | The instrument's capacitance: shorter wires, ×10 |

## Where to go next

- [Which noise is it?](../noise/): when the cause is in the circuit.
- [Catching a fault that happens only now and then](../rare-fault/): how to record once it is connected.
- [Sample rate](../sampling-speed/): how fast to record.

These three recordings were computed.
