# What a signal is: a digital line is analog inside

[All samples](../README.md) ・ [日本語](README.ja.md)

A logic capture shows only high and low, but what is on the wire is a voltage. It cannot change in an instant, and the circuit decides how it changes. Once you know this, the shape of a waveform tells you where noise and misread bits come from.

This page is meant to be read from top to bottom:

1. **How the voltage on a wire moves**: charging and discharging, speed, ringing, and what the surroundings do to it
2. **How the receiver reads it**: thresholds, 3.3 V and 5 V, voltages that destroy, and how to read a data sheet
3. **How to use this**: choosing a pull-up resistor

## Four words first

Electricity is easier to picture as water. Think of a wire as a bucket that holds it.

| Word | Unit | As water |
|---|---|---|
| **Voltage** | V (volt) | How high the water stands in the bucket, always measured from ground (0 V) |
| **Current** | A (ampere), or mA when small | How much water flows in a second |
| **Resistance** | Ω (ohm), or kΩ when large | How narrow the pipe is. The larger it is, the less flows |
| **Capacitance** | F (farad), here in pF, which is very small | How wide the bucket is. The larger it is, the more water it takes to reach the same height |

The water itself is **charge**. It is the same thing as static electricity, only far less of it.

## High and low are charging and discharging

A wire's voltage depends on how much charge sits on it.

- **Driving high**: charge flows from the supply onto the wire, and the voltage rises (charging).
- **Driving low**: charge flows from the wire to ground, and the voltage falls (discharging).

Even without a capacitor in the circuit, wires and input pins act as small ones. This is the line's **capacitance**. The longer the wire and the more parts on it, the larger it is. As a rough guide, 10 cm of wire has 5 to 10 pF, and so has each input pin.

So each change between high and low means filling or emptying this bucket. **That is why a voltage always takes time to change.**

## What moves the charge sets the speed

There are two common ways to drive a line high and low.

- **An ordinary output pin** (push-pull) has one transistor for high and one for low. It drives hard in both directions. UART and SPI work this way.
- **A line with a pull-up resistor** (open drain) has outputs that can only pull it low. When they let go, a resistor to the supply (the **pull-up**) brings the line slowly back to high. I2C works this way. However many parts share the line, it is low if any of them pulls and high if all let go, so outputs never fight each other.

Here is one signal, sent by an ordinary output and through two pull-ups.

[![One signal from a strong output and through two pull-ups](zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/signal.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/signal.wireskein) ・ [signal.wireskein](signal.wireskein) ・ [SVG, all of it](picture.svg) ・ [SVG, for print](print.svg)

There are three voltage lines ("└ digital" right below each is for the next section). All have the same 70 pF. They differ only in how the charge gets in on the way up.

| Line | What pulls it high | Time to half the voltage |
|---|---|---|
| `OUTPUT` | An ordinary output pin (a transistor, some tens of ohms) | 0.05 µs or less |
| `PULLUP 4.7k` | A pull-up resistor of 4.7 kΩ | about 0.2 µs |
| `PULLUP 47k` | A pull-up resistor of 47 kΩ | about 2.3 µs |

- The time is proportional to **resistance × capacitance**. A pipe ten times as narrow takes ten times as long, and a bucket twice as wide takes twice as long.
- You can work it out: the time to half the voltage is about 0.7 × resistance × capacitance. For 4.7 kΩ and 70 pF that is 0.7 × 4700 × 70 ÷ 1,000,000 ≈ 0.23 µs.
- The rise is a curve because less and less current flows in as the voltage gets closer to the supply.
- All three fall fast, because a transistor pulls the line low even where a resistor pulls it up. This is why I2C rises slowly and falls steeply.

## Too slow: the timing shifts

The receiving part reads a voltage above a certain level as high and one below it as low. That level is the **threshold** ([more on it below](#the-threshold-how-a-voltage-becomes-high-or-low)). For the part, a signal changes **when the voltage crosses the threshold**, not when the output switches.

Look at the picture above once more. "└ digital" is what the threshold makes of each voltage. `PULLUP 47k` goes high more than 2 µs late, and its high lasts about 8 µs instead of 10. A logic analyzer shows only this line, so there **a rounded edge looks like shifted timing**.

With a faster signal, the line is pulled low again before it reaches the threshold, and the high disappears.

- The samples: [I2C: the pull-up is too weak](../i2c-weak-pullup/), [UART: the rise is too slow](../uart-slow-rise/).

## Too fast: the edge reflects and rings

Is faster always better, then? No.

[![A clock that swings after each edge](../spi-ringing/zoom.svg)](../spi-ringing/)

The place where a line changes between high and low is an **edge**. After a steep one, the voltage goes too far, comes back, and goes too far again. This is **ringing**.

A change of voltage travels along the wire like a wave, about 20 cm in 1 ns (0.001 µs). At the end of the wire it has nowhere to go and bounces back (a **reflection**), as a wave does at the edge of a pool. The returning wave adds to the voltage that is already there, and that makes the overshoot.

- With a gentle edge, the reflection returns while the voltage is still changing. It blends in, and you hardly see it.
- With a steep edge, the change is over before the reflection returns, and you see it as a swing.

So what matters is **how steep the edge is and how long the wire is**, not the signal's frequency. An output that rises in a few nanoseconds can ring on 20 to 30 cm of wire. A slower clock does not help while its edges are as steep as before.

### The worst case: a swing crosses the threshold

Small swings do no harm as long as they stay away from the threshold. **The trouble starts when a swing crosses it**: a single edge is then read as several highs and lows.

[![Without a resistor, every edge puts an extra pulse on the digital line](crossing.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/crossing.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/crossing.wireskein) ・ [crossing.wireskein](crossing.wireskein) ・ [SVG](crossing.svg) ・ [SVG, one edge](crossing-zoom.svg)

The same clock goes down the same long wire, once with no resistor and once with 33 Ω.

- **After a rise**, the voltage overshoots 3.3 V, then drops to about 1 V, and is read as low for a moment.
- **After a fall**, it undershoots 0 V, then jumps to more than 2 V, and is read as high for a moment.
- Eight clocks were sent, but the digital line rises **24 times**.
- With 33 Ω the line still swings a little, but never as far as the threshold, so eight stay eight. The resistor absorbs the returning wave.

What goes wrong depends on the signal:

| Signal | What happens |
|---|---|
| A clock, which counts the bits (SPI's CLK, I2S's BCLK) | Extra bits, and everything after them is shifted |
| An interrupt or a counter's input | One event is counted several times |
| CS (which selects a part), reset | A transfer is cut short, or the part resets by itself |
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

Too slow is bad and too fast is bad, so you set the speed in between. Each of these changes the pipe (the resistance) or the bucket (the capacitance).

| What you want | How | Watch out for |
|---|---|---|
| Gentler edges (less ringing) | 22 to 47 Ω in series, close to the output (a **damping resistor**). Or a lower drive strength in the microcontroller's settings | Too large, and the edge becomes too slow |
| A faster rise | A **smaller pull-up resistor**. A shorter wire and fewer parts, for less capacitance | Too small, and it wastes current and the low does not get low ([how to choose](#choosing-a-pull-up-resistor-i2c)) |

## Noise from the surroundings

[![A spike on a clock that is high](../i2c-spikes/zoom.svg)](../i2c-spikes/)

So far this was about what a line's own output does to it. **The wire next to it** moves its voltage too.

Two wires side by side have capacitance between them. When one changes steeply, charge moves through it, and the other's voltage jumps for a moment (**crosstalk**).

Whatever holds the line brings it back. An ordinary output does so at once, and you hardly see anything. A line held high only by a pull-up is pulled back weakly, so a thin, pointed **spike** remains.

- **Put a ground wire in between**, or move the wires apart. Running them side by side for a shorter distance helps too.
- **Hold the line more firmly.** With a smaller pull-up, the voltage recovers sooner.
- **Remove it at the input**, with a filter of a resistor and a capacitor that smooths thin pulses. It slows the signal's own edges as well, so choose it to suit the signal's speed.
- The sample: [I2C: spikes from a neighbouring wire](../i2c-spikes/).

## Floating: a line nobody drives

And what if **nothing at all** holds the line?

[![The voltage of a pin that is let go drifts around the middle](floating.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/floating.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/floating.wireskein) ・ [floating.wireskein](floating.wireskein) ・ [SVG](floating.svg)

A line connected to neither high nor low is **floating**. The pin in the picture is an output at first and becomes an input at `let go`. Nothing else is connected to it.

- **At first the old voltage stays.** An input takes almost no current, so the charge has no way out. A pin with nothing on it may read back the value it last put out.
- **Then the voltage tends to drift to somewhere in the middle, and its surroundings move it.** Here it is the 50 Hz of the wiring in the house. Moving a hand closer is enough to change it.
- **Read as digital, it flips between high and low.** It is only wandering across the threshold; there is no signal.

**The cure** is to make sure that something always sets the voltage. Give an input that is in use a **pull-up** (a resistor to the supply) or a **pull-down** (a resistor to ground). Either one settles the voltage while nobody drives the line. Speed does not matter here, so the microcontroller's own (tens of kilohms) will do. Make an unused pin an output, or turn on its internal pull-up.

Take care when you measure, too. There is so little charge that touching the wire with a probe changes the voltage. If a circuit **works while you touch it or measure it**, suspect a floating line.

## The threshold: how a voltage becomes high or low

From here on it is about the receiver.

"High above the threshold, low below it" was a simplification. In a real part the limit is not one line but **a range**. A data sheet gives it as two numbers:

- **V<sub>IL</sub>**: at or below this, the input always reads low
- **V<sub>IH</sub>**: at or above this, the input always reads high

Between the two, **nothing is promised**. The result differs from one part to the next, and with temperature and supply voltage.

Both numbers belong to **the receiving part and its supply voltage**, not to the sender. For many parts they are a share of the supply.

| Receiver | Always low (V<sub>IL</sub>) | Always high (V<sub>IH</sub>) |
|---|---|---|
| Common 3.3 V logic | 0.8 V or less | 2.0 V or more |
| ESP32 (3.3 V supply) | 0.8 V or less (0.25 × supply) | 2.5 V or more (0.75 × supply) |
| An I2C input (3.3 V supply) | 1.0 V or less (0.3 × supply) | 2.3 V or more (0.7 × supply) |
| Arduino Uno (ATmega328P, 5 V supply) | 1.5 V or less (0.3 × supply) | 3.0 V or more (0.6 × supply) |
| A 74HC part (5 V supply) | 1.5 V or less | 3.5 V or more (0.7 × supply) |
| A 74HCT or 74AHCT part (5 V supply) | 0.8 V or less | 2.0 V or more |

### More margin, less trouble with noise

How far the signal's high is above V<sub>IH</sub>, and its low below V<sub>IL</sub>, is the **margin**. With a margin of 1 V, noise of 0.5 V is not misread. With 0.1 V, a little noise is enough to fail.

### Two thresholds against flicker

Many inputs go high at one level and back to low at a lower one (a **Schmitt trigger**, or hysteresis). Once such an input is high, a small dip does not make it low. This keeps small noise and slow edges from flipping it to and fro. WireSkein does the same, which is why its pictures show two dashed lines on one voltage.

### The threshold on the screen is not the part's

A logic analyzer uses its own threshold to show high and low. WireSkein picks one that suits the signal. Neither is **the threshold of the part at the other end**. A line may look clean on the screen and still not reach the part. The pictures in the next section therefore show the line as the receiving part reads it.

## 3.3 V and 5 V: a voltage that gets there, one that destroys

The receiver's supply sets the threshold. So **when two parts have different supplies**, a signal of the right shape may be too low, or too high.

### Too low, and it does not get there

[![A 3.3 V signal reaches a 3.3 V input, but not one that needs 3.5 V](level-short.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-short.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-short.wireskein) ・ [level-short.wireskein](level-short.wireskein) ・ [SVG](level-short.svg)

This is the output of a 3.3 V microcontroller. The dashed lines are the thresholds of the three inputs below.

- **`3.3V INPUT`**: 3.3 V logic reads high from 2.0 V. The signal gets there with a margin of 1.3 V.
- **`WS2812B: 3.5V`**: an LED on 5 V. It needs 0.7 times its supply, 5 × 0.7 = 3.5 V. The signal does not get there, and **the line stays low**.
- **`WS2812B V5: 2.7V`**: a later version of the same LED. It needs only 2.7 V, so the signal gets there.

**Parts of the same name may have different thresholds, by the exact part number and by the revision.** Look for V<sub>IH</sub> in the data sheet of the very part you use. If you cannot find out, design for the strictest, 3.5 V, and add a level-shifter chip.

The number in a data sheet is a promise for every single part; the real limit is usually a little lower. A voltage that is too low may therefore **happen to work**, and then fail on a hot day or with another power supply.

### Too high, and it destroys the part

[![Wired directly to a 5 V output, a 3.3 V pin goes above its limit of 3.6 V](level-over.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-over.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-over.wireskein) ・ [level-over.wireskein](level-over.wireskein) ・ [SVG](level-over.svg)

Now the other way round: a 5 V output wired to a 3.3 V part. The dashed 3.6 V is the most that may be put on a pin of this part (its **absolute maximum rating**). The digital lines below are high only while the voltage is above it.

- **`3.3V PIN`**: wired directly, the pin is at 4.1 V, above the limit at each high.
- **`WITH 1k + 2k`**: divided by 1 kΩ and 2 kΩ, it is 3.3 V and stays below the limit.

`3.3V PIN` does not stop short of 5 V because it is safe. An ordinary pin has a **protection diode** from the pin to the supply, to lead away static electricity. A diode lets current through one way only, and this one opens when the pin is about 0.6 V above the supply. Current (about 22 mA here) then flows from the pin into the part's supply, and that is what holds the voltage there.

A component made for a brief spark now carries current all the time. In time the pin burns out, or the whole part gets hot and dies. It may also fail much later.

**If it works, that does not mean it is safe.** A voltage that is too high looks like a clean high on the screen too. Measure the output with a multimeter before you connect it.

### The exception: pins that accept 5 V

Some parts that run on 3.3 V have **pins you may connect to 5 V**. They are called **5 V tolerant**. Such a pin has no protection diode to the supply and is protected in another way, so no current flows in when its voltage is above the supply.

This is an exception. **It depends on the part and on the pin, and there are conditions.** Here is what some data sheets say:

| Part (on 3.3 V) | May you connect 5 V? | What the data sheet says |
|---|---|---|
| ESP32 | **No, to no pin** | Inputs go up to "VDD + 0.3 V". It does not mention tolerant pins |
| STM32F103C8 | **Only to the marked pins** | `FT` in the pin table: PB6, PB7, PA9, PA10 and others have it; PA0, PA4, PB0, PB1 and others do not |
| RP2040 (Raspberry Pi Pico) | **No** | The pins are of type `Digital IO (FT)`, but the limit is "IOVDD + 0.5 V", which is 3.8 V |
| RP2350 (Raspberry Pi Pico 2) | **To the `FT` pins, while it has power** | The limit of the `FT` pins is 5.5 V, and 3.63 V without power |
| 74LVC245A (a chip used as a level shifter) | Yes | "Inputs accept voltages to 5.5V" |

**The same `FT` does not mean the same thing.** The note under the STM32F103's table says "FT = 5 V tolerant". On the RP2040, FT stands for "Fault Tolerant": hardly any current flows into the pin up to 3.63 V while the chip has no power. You may not connect 5 V to it. Do not go by the mark alone; look up the number of the limit.

Pins that accept 5 V often come with conditions:

- **Only while the part has power.** Then they do not suit a circuit where the 5 V may come first
- **With the internal pull-up and pull-down switched off.** The STM32F103 asks for this above "VDD + 0.3 V"
- **Not the pins that are also analog inputs (ADC)**, in many parts
- **The output is still 3.3 V.** The pin accepts 5 V; it does not put out 5 V

### Where to look in a data sheet

A data sheet may have hundreds of pages, but what you need about voltages is always in the same few places.

| What you want to know | Which table | What to look for |
|---|---|---|
| The most a pin may get | **Absolute Maximum Ratings** | Max of Input voltage, V<sub>IN</sub>, V<sub>I</sub> |
| What is fine for normal use | Recommended Operating Conditions | Max of V<sub>I</sub>, V<sub>IN</sub> |
| What always reads high or low | DC Characteristics, Electrical Characteristics | **Min of V<sub>IH</sub>**, **Max of V<sub>IL</sub>** |
| What an output gives | The same table | **Min of V<sub>OH</sub>**, **Max of V<sub>OL</sub>** |
| Whether this pin accepts 5 V | Pin definitions, Pin descriptions | 5 V tolerant, FT, and **the notes below the table** |

To find out **whether you may connect 5 V**, go in this order:

1. Open the PDF and search for `tolerant`. If it is not there, the answer is usually no.
2. In the pin table, look for the mark at **the very pin you use**. The pin next to it may differ.
3. Read what the mark means, in the notes below the table or in the list of symbols.
4. In **Absolute Maximum Ratings**, find the limit for that kind of pin. The STM32F103, for one, has two rows:

   | Row | Limit |
   |---|---|
   | Input voltage on 5 V tolerant pin | V<sub>DD</sub> + 4.0 V |
   | Input voltage on any other pin | 4.0 V |

5. Read the notes to that number (the small figures beside it). Conditions about the supply and the pull-ups are usually there.

To find out **whether a signal gets there**, compare two data sheets. It does if the sender's V<sub>OH</sub> (what it always gives for a high) is above the receiver's V<sub>IH</sub>, and the sender's V<sub>OL</sub> is below the receiver's V<sub>IL</sub>. The differences are your margins.

An absolute maximum rating does not say "fine up to here". It says "**beyond this it may be destroyed, even in a moment**". For normal use, stay within the recommended operating conditions. Where the table gives a formula such as "VDD + 0.3", put in **your own circuit's supply voltage**.

- With the cures in full: [the voltage is too low](../noise/#the-voltage-is-too-low), [the voltage is too high](../noise/#the-voltage-is-too-high)
- The samples: [RGB LED: a 3.3 V signal into a 5 V strip](../led-level/), [UART: the voltage is too low for the input](../uart-low-voltage/), [the ultrasonic sensor](../distance/) (its ECHO is at 5 V)

## Choosing a pull-up resistor (I2C)

Finally, let us use all of this to choose the pull-up resistors of an I2C bus. It is a **trade-off** between speed, current and the voltage of the low.

- **A large one is slow.** The line takes long to rise, and with a fast clock the next low comes before it is high.
- **A small one costs current.** While the line is low, current flows from the supply through the resistor to ground. It does nothing for the signal, and it counts on a battery. While the line rests high, next to none flows.
- **With one that is too small, the low does not get low.** The resistor pulls harder than the part.

The I2C standard allows a rise (from 30 % to 70 % of the voltage) of 1 µs at 100 kHz, 0.3 µs at 400 kHz and 0.12 µs at 1 MHz. The 30 % and 70 % are V<sub>IL</sub> and V<sub>IH</sub> of I2C. At 3.3 V, that gives these rough figures:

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

## Where to go next

If you see thin lines or odd shapes in a waveform, [Which noise is it?](../noise/) finds the cause from the shape.

The six recordings on this page are **synthetic**, worked out from the circuit.
