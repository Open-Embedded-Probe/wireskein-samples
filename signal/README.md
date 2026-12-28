# What a signal is: a digital line is analog inside

[All samples](../README.md) ・ [日本語](README.ja.md)

A logic capture shows only high and low, but what is on the wire is a voltage. It cannot change in an instant, and the circuit decides how it changes. Once you know this, the shape of a waveform tells you where noise and misread bits come from.

## High and low are charging and discharging

A wire's voltage depends on how much **charge** sits on it. It is the same thing as static electricity, only far less of it.

- **Driving high**: charge flows from the supply onto the wire, and the voltage rises.
- **Driving low**: charge flows from the wire to ground, and the voltage falls.

Wires and input pins act as small capacitors (their **capacitance**). To drive a line high or low is to charge or discharge that capacitor. The longer the wire and the more parts on it, the larger it is. As a rough guide, 10 cm of wire has 5 to 10 pF, and so has each input pin.

The receiver reads a voltage above its **threshold** as high and one below it as low. So a signal changes for the receiver when the voltage crosses the threshold, not when the output switches.

## 3.3 V and 5 V: a voltage that gets there, one that destroys

The threshold depends on **the part that receives and on its supply voltage**. So when two parts have different supplies, a signal of the right shape may be too low, or too high.

### Too low, and it does not get there

[![A 3.3 V signal reaches a 3.3 V input, but not one that needs 3.5 V](level-short.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-short.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-short.wireskein) ・ [level-short.wireskein](level-short.wireskein) ・ [SVG](level-short.svg)

This is the output of a 3.3 V microcontroller. The dashed lines are the thresholds of the three inputs below.

- **`3.3V INPUT`**: 3.3 V logic reads high from 2.0 V. The signal gets there easily.
- **`WS2812B: 3.5V`**: an LED on 5 V. It needs 0.7 times its supply, 5 × 0.7 = 3.5 V. The signal does not get there, and **the line stays low**.
- **`WS2812B V5: 2.7V`**: a later version of the same LED. It needs only 2.7 V, so the signal gets there.

**Parts of the same name may have different thresholds, by the exact part number and by the revision.** Look for V<sub>IH</sub> (the voltage that always reads high) in the data sheet of the very part you use. If you cannot find out, design for the strictest, 3.5 V, and add a level-shifter chip.

The number in a data sheet is a promise; the real limit is usually a little lower. A voltage that is too low may therefore **happen to work**, and then fail on a hot day or with another power supply.

### Too high, and it destroys the part

[![Wired directly to a 5 V output, a 3.3 V pin goes above its limit of 3.6 V](level-over.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-over.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-over.wireskein) ・ [level-over.wireskein](level-over.wireskein) ・ [SVG](level-over.svg)

A 5 V output is wired to a 3.3 V part. The dashed 3.6 V is the most that may be put on a pin of this part (its **absolute maximum rating**). The digital lines below are high only while the voltage is above it.

- **`3.3V PIN`**: wired directly, the pin is at 4.1 V, above the limit at each high. It does not reach 5 V because a protection diode inside the pin opens and lets current (about 22 mA here) into the part's supply. In time the pin burns out, or the whole part gets hot and dies. It may also fail much later.
- **`WITH 1k + 2k`**: divided by 1 kΩ and 2 kΩ, it is 3.3 V and stays below the limit.

**If it works, that does not mean it is safe.** A voltage that is too high looks like a clean high on the screen too. Measure the output with a multimeter before you connect it.

- More on both, and the cures: [the voltage is too low](../noise/#the-voltage-is-too-low), [the voltage is too high](../noise/#the-voltage-is-too-high)
- The samples: [RGB LED: a 3.3 V signal into a 5 V strip](../led-level/), [UART: the voltage is too low for the input](../uart-low-voltage/)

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

A change of voltage travels along the wire like a wave. At the far end, part of it bounces back (a **reflection**). While it runs back and forth, the voltage overshoots and falls back again and again (**ringing**).

What matters is **how steep the edge is and how long the wire is**, not the signal's frequency. An output that rises in a few nanoseconds can ring on 20 to 30 cm of wire. A slower clock does not help while its edges are as steep as before.

### The worst case: a swing crosses the threshold

Small swings do no harm as long as they stay away from the threshold. **The trouble starts when a swing crosses it**: a single edge is then read as several highs and lows.

[![Without a resistor, every edge puts an extra pulse on the digital line](crossing.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/crossing.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/crossing.wireskein) ・ [crossing.wireskein](crossing.wireskein) ・ [SVG](crossing.svg) ・ [SVG, one edge](crossing-zoom.svg)

The same clock goes down the same long wire, once with no resistor and once with 33 Ω.

- **After a rise**, the voltage overshoots 3.3 V, then drops to about 1 V, and is read as low for a moment.
- **After a fall**, it undershoots 0 V, then jumps to more than 2 V, and is read as high for a moment.
- Eight clocks were sent, but the digital line rises **24 times**.
- With 33 Ω the line still swings a little, but never as far as the threshold, so eight stay eight.

What goes wrong depends on the signal:

| Signal | What happens |
|---|---|
| A clock (SPI's CLK, I2S's BCLK) | Extra bits, and everything after them is shifted |
| An interrupt or a counter's input | One event is counted several times |
| CS, reset | A transfer is cut short, or the part resets by itself |
| A data line read by a clock | No harm, if it has settled by the time it is read |

The extra pulses last only some 10 to 20 ns, so a logic analyzer that samples slowly may not show them. If **the waveform looks clean and only the part misreads it**, suspect this.

- The sample: [SPI: the clock rings on a long wire](../spi-ringing/).

### A look-alike: a button that bounces

[![One press goes back to high several times within 3 ms](../button-bounce/zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/button-bounce/button-bounce.wireskein)

When you press a button or a switch, its metal contacts bounce for some milliseconds, closing and opening again (**bounce**, or chatter). As in the worst case of ringing, one change is read as several. But the cause and the time scale are different, and so is the cure.

| | Ringing | Bounce |
|---|---|---|
| Cause | Reflections on the wire (electrical) | Contacts that spring back (mechanical) |
| How long | Tens to hundreds of nanoseconds | 1 to 20 ms, more than 10,000 times as long |
| The voltage | Swings that die away | All the way between high and low |
| Where | Steep edges on long wires | Buttons, switches, relays, rotary encoders |
| The cure | A damping resistor, a shorter wire, a ground wire beside it | Wait 10 to 20 ms and read again, or smooth it with a resistor and a capacitor |

A damping resistor does not cure bounce. And waiting in software is no use for a fast signal such as an SPI clock.

- The samples: [A push button: one press is counted several times](../button-bounce/), [A rotary encoder: the count is wrong, or goes the other way](../rotary-encoder/).

## Setting the speed

| What you want | How | Watch out for |
|---|---|---|
| Gentler edges (less ringing) | A **damping resistor** (22 to 47 Ω) in series, close to the output. Or a lower drive strength in the microcontroller's settings | Too large, and the edge becomes too slow |
| A faster rise | A **smaller pull-up resistor**. A shorter wire and fewer parts, for less capacitance | The smaller the resistor, the more current flows while the line is low. Too small, and the parts cannot pull it low ([how to choose](#choosing-a-pull-up-resistor-i2c)) |

## Choosing a pull-up resistor (I2C)

A pull-up resistor is a **trade-off** between speed and current.

- **A large one is slow.** The line takes long to rise, and with a fast clock the next low comes before it is high.
- **A small one costs current.** While the line is low, current flows from the supply through the resistor to ground. It does nothing for the signal, and it counts on a battery. While the line rests high, next to none flows.

The I2C standard allows a rise (from 30 % to 70 % of the voltage) of 1 µs at 100 kHz, 0.3 µs at 400 kHz and 0.12 µs at 1 MHz. At 3.3 V, that gives these rough figures:

| Pull-up | Current while low (each line) | Rise at 50 pF | Rise at 100 pF | Good for about |
|---|---|---|---|---|
| 1 kΩ | 3.3 mA | 0.04 µs | 0.08 µs | 1 MHz (near the limit of what parts can pull low) |
| 2.2 kΩ | 1.5 mA | 0.09 µs | 0.19 µs | 400 kHz; 1 MHz on short wires |
| 4.7 kΩ | 0.7 mA | 0.20 µs | 0.40 µs | 100 kHz; 400 kHz on short wires |
| 10 kΩ | 0.33 mA | 0.42 µs | 0.85 µs | 100 kHz |
| 45 kΩ (inside an ESP32) | 0.07 mA | 1.9 µs | 3.8 µs | Outside the standard even at 100 kHz |

Reckon with 50 pF for one or two parts on a board or on short wires, and 100 pF for a few parts on 20 to 30 cm of wire. Long wires with many parts may reach 200 pF, and the rise then takes twice as long as at 100 pF.

- **The internal pull-ups are often not enough.** A microcontroller's own are tens of kilohms (about 45 kΩ in an ESP32, some 20 to 80 kΩ in others). That is fine for a button or against floating, but too much for I2C. At 100 kHz on short wires it may seem to work, with no margin, and it fails with a faster clock or one more part. Add resistors outside.
- **When in doubt, take 4.7 kΩ**, or start from 2.2 kΩ for 400 kHz. Looking at the rise on the waveform settles it.
- **About 1 kΩ is the lower limit** at 3.3 V. Ordinary I2C parts are only guaranteed to pull 3 mA, so with less resistance [the low does not get low enough](#too-small-the-low-does-not-get-low).
- **Resistors on modules are in parallel.** Many sensor modules carry pull-ups of their own. Three with 4.7 kΩ each make about 1.6 kΩ. If you connect many, remove some so that the total does not get too small.

- The sample: [I2C: the pull-up is too weak](../i2c-weak-pullup/) (47 kΩ: it just works at 100 kHz, and not at 400 kHz).

### Too small: the low does not get low

[![The smaller the pull-up, the higher the low](too-strong.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/too-strong.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/too-strong.wireskein) ・ [too-strong.wireskein](too-strong.wireskein) ・ [SVG](too-strong.svg)

The same part pulls the line low in the same way each time. Only the pull-up gets smaller from left to right. The transistor that pulls low has a resistance of its own (about 130 Ω here, a weak I2C part that is guaranteed for 3 mA and no more). The pull-up and this resistance divide the 3.3 V, so **the smaller the pull-up, the further the low rises above 0 V**.

| Pull-up | Voltage of the low | Current while low | Result |
|---|---|---|---|
| 4.7 kΩ | 0.09 V | 0.7 mA | Fine |
| 1 kΩ | 0.38 V | 2.9 mA | Just under the standard's limit (0.4 V) |
| 470 Ω | 0.72 V | 5.5 mA | Outside the standard. It may be read, but with no margin for noise |
| 220 Ω | 1.2 V | 9.4 mA | Above what an I2C input must read as low (30 % of the supply, about 1.0 V). The low is gone from `I2C INPUT` in the picture |
| 100 Ω | 1.9 V | 14 mA | Nearer to a high. It is not read as low either |

- **`I2C INPUT` in the picture is the line as an I2C part takes it** (low below 1.0 V, high above 2.3 V; the dashed lines). A logic analyzer with a threshold of 1.5 V still shows a clean low at 220 Ω, although the part does not read it. Look at the voltage of the low, with an oscilloscope for instance.
- **It tends to happen with many modules on one bus.** Each pull-up is right by itself, but in parallel they get too small.
- A small pull-up is not the only cause of a high low. When two outputs fight over a line, the low stops halfway too: [UART: TX wired to TX](../uart-tx-tx/).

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

The six recordings on this page are **synthetic**, worked out from the circuit.
