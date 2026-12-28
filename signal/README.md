# What a signal is: a digital line is analog inside

[All samples](../README.md) ・ [日本語](README.ja.md)

A logic capture shows only high and low, but what is on the wire is a voltage. It cannot change in an instant, and the circuit decides how it changes. Once you know this, the shape of a waveform tells you where noise and misread bits come from.

## High and low are charging and discharging

A wire's voltage depends on how much **charge** sits on it. It is the same thing as static electricity, only far less of it.

- **Driving high**: charge flows from the supply onto the wire, and the voltage rises.
- **Driving low**: charge flows from the wire to ground, and the voltage falls.

Wires and input pins act as small capacitors (their **capacitance**). To drive a line high or low is to charge or discharge that capacitor. The longer the wire and the more parts on it, the larger it is. As a rough guide, 10 cm of wire has 5 to 10 pF, and so has each input pin.

The receiver reads a voltage above its **threshold** as high and one below it as low. So a signal changes for the receiver when the voltage crosses the threshold, not when the output switches.

## What moves the charge sets the speed

[![One signal from a strong output and through two pull-ups](zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/signal.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/signal.wireskein) ・ [signal.wireskein](signal.wireskein) ・ [SVG, all of it](picture.svg) ・ [SVG, for print](print.svg)

All three lines carry the same signal and have the same 70 pF. They differ only in how the charge gets in on the way up.

| Line | What pulls it high | Time to half the voltage |
|---|---|---|
| `OUTPUT` | An ordinary output pin (a transistor, some tens of ohms) | 0.05 µs or less |
| `PULLUP 4.7k` | A pull-up resistor of 4.7 kΩ | about 0.2 µs |
| `PULLUP 47k` | A pull-up resistor of 47 kΩ | about 2.3 µs |

- The time is proportional to **resistance × capacitance**: ten times the resistance takes ten times as long, twice the capacitance twice as long.
- All three fall fast, because a transistor pulls the line low even where a resistor pulls it up. This is why I2C rises slowly and falls steeply.

## Too slow: the timing shifts

In the picture, "└ digital" under each voltage is what the threshold makes of it. `PULLUP 47k` goes high more than 2 µs late, and its high lasts about 8 µs instead of 10. A logic analyzer shows only this line, so there **a rounded edge looks like shifted timing**.

With a faster signal, the line is pulled low again before it reaches the threshold, and the high disappears.

- The samples: [I2C: the pull-up is too weak](../i2c-weak-pullup/), [UART: the rise is too slow](../uart-slow-rise/).

## Too fast: the edge reflects and rings

[![A clock that swings after each edge](../spi-ringing/zoom.svg)](../spi-ringing/)

A change of voltage travels along the wire like a wave. At the far end, part of it bounces back (a **reflection**). While it runs back and forth, the voltage overshoots and falls back again and again (**ringing**). Where a swing crosses the threshold, it is read as an extra pulse.

What matters is **how steep the edge is and how long the wire is**, not the signal's frequency. An output that rises in a few nanoseconds can ring on 20 to 30 cm of wire. A slower clock does not help while its edges are as steep as before.

- The sample: [SPI: the clock rings on a long wire](../spi-ringing/).

## Setting the speed

| What you want | How | Watch out for |
|---|---|---|
| Gentler edges (less ringing) | A **damping resistor** (22 to 47 Ω) in series, close to the output. Or a lower drive strength in the microcontroller's settings | Too large, and the edge becomes too slow |
| A faster rise | A **smaller pull-up resistor**. A shorter wire and fewer parts, for less capacitance | Too small, and the parts cannot pull the line low |

## Noise from the surroundings

[![A spike on a clock that is high](../i2c-spikes/zoom.svg)](../i2c-spikes/)

Two wires side by side have capacitance between them too. When one changes steeply, charge moves through it, and the other's voltage jumps for a moment (**crosstalk**). A line held high only by a pull-up suffers most, because little pulls it back.

- **Put a ground wire in between**, or move the wires apart. Running them side by side for a shorter distance helps too.
- **Hold the line more firmly.** With a smaller pull-up, the voltage recovers sooner.
- **Remove it at the input**, with a filter of a resistor and a capacitor, or with a Schmitt trigger (an input whose thresholds for high and low differ). A filter slows the signal's own edges as well, so choose it to suit the signal's speed.
- The sample: [I2C: spikes from a neighbouring wire](../i2c-spikes/).

## Floating: a line nobody drives

[![The voltage of a pin that is let go drifts around the middle](floating.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/floating.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/floating.wireskein) ・ [floating.wireskein](floating.wireskein) ・ [SVG](floating.svg)

A line connected to neither high nor low is **floating**. The pin in the picture is an output at first and becomes an input at `let go`. Nothing else is connected to it.

- **At first the old voltage stays**, because the charge has almost no way out. A pin with nothing on it may read back the value it last put out.
- **Then the voltage tends to drift to somewhere in the middle, and its surroundings move it.** Here it is the 50 Hz of the wiring in the house. Moving a hand closer is enough to change it.
- **Read as digital, it flips between high and low.** It is only wandering across the threshold; there is no signal.

**The cure** is to make sure that something always sets the voltage. Give an input that is in use a pull-up or a pull-down resistor (the microcontroller's own will often do). Make an unused pin an output, or turn on its internal pull-up.

Take care when you measure, too. There is so little charge that touching the wire with a probe changes the voltage. If a circuit **works while you touch it or measure it**, suspect a floating line.

## Where to go next

If you see thin lines or odd shapes in a waveform, [Which noise is it?](../noise/) finds the cause from the shape.

Both recordings on this page are **synthetic**, worked out from the circuit.
