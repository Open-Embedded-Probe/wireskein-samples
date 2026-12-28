# Which noise is it? From an odd waveform to its cause

[All samples](../README.md) ・ [日本語](README.ja.md)

It fails now and then. There are thin lines. Nothing arrives. The cause usually shows in the shape of the waveform. This page begins with the basics, finds the cause from the shape, and explains for each case **why it happens, what it breaks and how to cure it**.

Each section can be read by itself. Some explanations therefore come more than once; read only the part you need. In a hurry? Go to [the table of shapes](#start-from-the-shape). If you would rather read about voltage and charge from the beginning, start with [what a signal is](../signal/).

## What to know first

### What is on the line is a voltage

A digital line carries a voltage. The part that receives it reads high above a certain level and low below it. That level is the **threshold**.

Noise matters only **when the voltage crosses the threshold**. If the line shakes without crossing it, the part notices nothing. If it crosses, even for a moment, the part may take it for a change.

### Two things that drive a line high

The same noise looks different depending on what drives the line.

- **An ordinary output pin**: a transistor pulls hard, both to high and to low (tens of ohms). The line changes fast, and recovers at once when something disturbs it. Lines of UART and SPI are like this.
- **A pull-up resistor**: the output only pulls low. A resistor to the supply (kilohms to tens of kilohms) brings the line back to high. It rises slowly and is easily disturbed. SCL and SDA of I2C are like this, and so is the line of a button.

A voltage needs time to change because wires and input pins act as **small capacitors** that hold charge. Their size is the **capacitance**, given in pF (picofarads). The longer the wire and the more parts on it, the larger it is.

### The receiving part sets the threshold

The threshold belongs to the part that **receives**, and to its supply voltage. It does not belong to the sender. A data sheet gives it as two numbers:

- **V<sub>IL</sub>**: at or below this, the input always reads low
- **V<sub>IH</sub>**: at or above this, the input always reads high

Between the two, **nothing is promised**. The result differs from one part to the next, and with temperature and supply voltage.

| Receiver | Always low (V<sub>IL</sub>) | Always high (V<sub>IH</sub>) |
|---|---|---|
| Common 3.3 V logic | 0.8 V or less | 2.0 V or more |
| ESP32 (3.3 V supply) | 0.8 V or less (0.25 × supply) | 2.5 V or more (0.75 × supply) |
| An I2C input (3.3 V supply) | 1.0 V or less (0.3 × supply) | 2.3 V or more (0.7 × supply) |
| Arduino Uno (ATmega328P, 5 V supply) | 1.5 V or less (0.3 × supply) | 3.0 V or more (0.6 × supply) |
| A 74HC part (5 V supply) | 1.5 V or less | 3.5 V or more (0.7 × supply) |
| A 74HCT or 74AHCT part (5 V supply) | 0.8 V or less | 2.0 V or more |

How far the signal's high is above V<sub>IH</sub>, and its low below V<sub>IL</sub>, is the **margin**. With a margin of 1 V, noise of 0.5 V does no harm. With 0.1 V, a little noise is enough to fail.

### A clean waveform may still not reach the part

A logic analyzer uses its own threshold to show high and low. WireSkein, when it makes a digital line of a voltage, picks a threshold that suits the signal. Neither of them is **the threshold of the part at the other end**.

So a signal that is too low, or too high, looks clean on the screen. Where voltage matters, the pictures on this page also show the line as the receiving part takes it.

## Start from the shape

| What you see | What tends to go wrong | Cause |
|---|---|---|
| No thin lines, but the highs are shorter than they should be | It works slowly and fails fast | [The rise is too slow](#the-rise-is-too-slow) |
| Thin lines in the middle of slow edges | There are clocks too many | [The line passes the threshold slowly](#the-line-passes-the-threshold-slowly) |
| Thin lines anywhere, also where the line should be at rest | It fails now and then | [A neighbouring wire leaks in](#a-neighbouring-wire-leaks-in) |
| Thin lines right after steep edges, always as far from the edge | It fails with a slower clock too | [The edge rings](#the-edge-rings) |
| High and low many times within a few ms, from one press | One press counts as many | [A button bounces](#a-button-bounces) |
| A clean shape whose high is too low for the receiver | Nothing arrives, LEDs flicker | [The voltage is too low](#the-voltage-is-too-low) |
| A clean shape whose high is above the receiver's supply | It worked and then died, or gets hot | [The voltage is too high](#the-voltage-is-too-high) |
| A low that stops before it reaches 0 V | Nothing arrives, or it fails with more parts | [The low does not get low](#the-low-does-not-get-low) |
| A voltage that wanders around the middle and changes when touched | It reacts to nothing | [Nothing drives the line](#nothing-drives-the-line) |
| Many lines that move together | It fails when a motor runs | [The ground moves or is missing](#the-ground-moves-or-is-missing) |

## The rise is too slow

[![A rise like a shark's fin](../i2c-weak-pullup/picture.svg)](../i2c-weak-pullup/)

The voltage rises in a curve like a shark's fin. Before it is all the way up, the next low has come.

**Why it happens**

A wire acts as a small capacitor, and so does the input of each part. Reckon with 5 to 10 pF for 10 cm of wire and 5 to 10 pF for each input pin. To make the line high, this capacitor has to be filled with charge.

Think of filling a bucket with water. The size of the bucket is the **capacitance**, the narrowness of the tap is the **resistance**, and the height of the water is the **voltage**. A larger bucket or a narrower tap takes longer. The same is true here: the time grows with **resistance × capacitance**. To a threshold at half the supply it takes about 0.7 × resistance × capacitance.

An ordinary output is a wide tap (tens of ohms) and fills the line at once. A line such as I2C leaves the high to a pull-up resistor of thousands of ohms, a tap a hundred times narrower.

On a line of 100 pF, this is how long it takes to reach a threshold at half the supply:

| What raises the line | Time |
|---|---|
| An ordinary output (about 40 Ω) | About 0.003 µs |
| A 4.7 kΩ pull-up | About 0.33 µs |
| A 45 kΩ pull-up (inside an ESP32) | About 3.1 µs |

At 100 kHz, a high of I2C lasts only about 5 µs. If the rise takes 3 µs of it, 2 µs are left. At 400 kHz a high lasts about 1 µs, so **the next low comes before the line reads high, and the clock vanishes**.

**How to recognize it**

- On the voltage, the rounded rises are plain to see.
- On a logic analyzer **the line looks perfectly square**. The only clue is that the highs are shorter than they should be, and the lows longer.
- It works with a slow clock and fails with a fast one. It may also begin when you add a part or a longer wire.

**The cure**

1. **Add a pull-up resistor, or a smaller one.** A microcontroller's internal pull-ups are tens of kilohms, which is rarely enough for I2C. Add resistors outside. At 3.3 V, reckon with:

   | Pull-up | Good for about | Current while low (each line) |
   |---|---|---|
   | 45 kΩ (internal) | Outside the standard even at 100 kHz | 0.07 mA |
   | 10 kΩ | 100 kHz | 0.33 mA |
   | 4.7 kΩ | 100 kHz; 400 kHz on short wires | 0.7 mA |
   | 2.2 kΩ | 400 kHz | 1.5 mA |
   | 1 kΩ | 1 MHz; do not go below this | 3.3 mA |

   A smaller one is faster, but wastes current while the line is low. If it is too small, [the low does not get low](#the-low-does-not-get-low).
2. **Shorten the wires and connect fewer parts.** That makes the bucket smaller.
3. **Slow the clock down.** This always works when you cannot change the circuit at once.

- The samples: [I2C: the pull-up is too weak](../i2c-weak-pullup/), [UART: a slow rise](../uart-slow-rise/)

## The line passes the threshold slowly

[![A slow rise that crosses the threshold several times](../i2c-bouncing-edges/zoom.svg)](../i2c-bouncing-edges/)

Where the line should rise once, there are one to three very thin pulses. This one is a real recording from a logic analyzer.

**Why it happens**

It happens on the slow lines of the section before. Where only a pull-up resistor brings the line back to high, the voltage rises slowly, in a curve.

There is always a little noise on a voltage. Usually it is too small to matter.

But a voltage that rises slowly spends a long time **close to the threshold**. During that time, a little noise is enough to take it above the threshold and back below. One rise is then read as high, low, high, low, high.

Compare the time spent within 0.1 V of the threshold (on a line of 100 pF):

| What raises the line | Time spent near the threshold |
|---|---|
| An ordinary output | Less than 1 ns |
| A 4.7 kΩ pull-up | About 0.06 µs |
| A 47 kΩ pull-up | About 0.6 µs |

**How to recognize it**

- It is **on the rises only, not on the falls**. On a bus with pull-ups, a resistor makes the slow rise and a transistor makes the fast fall.
- The pulses sit together in the middle of the edge. There are none after it is over.

**What it breaks**

Many inputs use two thresholds, one for going high and a lower one for going low again (a **Schmitt trigger**, or hysteresis). A little movement does not change them, so the bus often works although the analyzer shows thin lines. An input without this counts extra clocks.

**The cure**

1. **Make the rise faster** with a smaller pull-up resistor.
2. **Shorten the wire and connect fewer parts.** Less capacitance means a faster rise.
3. **Pass the line through a part with a Schmitt-trigger input** (74HC14, 74LVC1G17).
4. If only the analyzer sees them and the parts work, capture more slowly, or use software that leaves out thin pulses, as WireSkein does.

- The sample (a real recording): [I2C: bouncing edges make extra clocks](../i2c-bouncing-edges/)

## A neighbouring wire leaks in

[![A spike on a clock that is high](../i2c-spikes/zoom.svg)](../i2c-spikes/)

SCL rests high, jumps down and comes straight back. This is a **spike**. It is a change on another wire next to this one, and the effect is called **crosstalk**.

**Why it happens**

Two wires side by side are not connected, but the space between them acts as a small capacitor. When the voltage on one side of a capacitor changes suddenly, it pulls the other side along. When the neighbour jumps from 0 V to 3.3 V, part of that jump reaches this wire.

How much depends on the capacitance between the wires compared with that from this wire to ground. With 20 pF between them and 50 pF to ground, a neighbour that moves by 3.3 V moves this wire by up to 3.3 × 20 ÷ (20 + 50) ≈ 0.9 V.

Whatever holds the line then brings it back, as fast as it is strong:

- A line driven by an ordinary output (tens of ohms) is back within nanoseconds. You hardly see it.
- A line held high only by a 4.7 kΩ pull-up takes about 0.3 µs. You see it clearly.
- A line with nothing on it takes very long.

This is why spikes are so common on SCL and SDA of I2C: only a pull-up resistor holds them high.

**How to recognize it**

- A sudden jump and a quick return. The return is rounded, like the line's other rises.
- The spikes have no relation to this bus's own clock. **They have one to the neighbour**: capture that wire too, and each spike lies on one of its edges.

**What it breaks**

- On a clock, one more bit is counted, and every bit after it is off by one.
- On SDA of I2C, a change while SCL is high reads as a start or a stop and cuts the transfer short.
- On an interrupt line, an interrupt comes for no reason.

**The cure**

1. **Move the two wires apart.** The wider the gap, the smaller the capacitance.
2. **Put a ground wire between them.** It takes up the neighbour's changes. In a ribbon cable, alternate signals and grounds.
3. **Let them run side by side for a shorter distance.**
4. **Hold the line more firmly.** For I2C, go from a 10 kΩ pull-up to 4.7 kΩ or 2.2 kΩ.

- The sample: [I2C: spikes from a neighbouring wire](../i2c-spikes/)

## The edge rings

[![A clock that swings after each edge](../spi-ringing/zoom.svg)](../spi-ringing/)

Right after a change, the voltage goes too far, comes back, goes too far again, and settles while it swings. This is **ringing**.

**Why it happens**

A change of voltage travels along the wire as a wave, about 20 cm in 1 ns. At the end of the wire it has nowhere to go and is thrown back (**reflection**), as a wave is at the edge of a pool.

The returning wave adds to the voltage already there. That makes the overshoot, which gets weaker as the wave runs to and fro.

- **With a slow edge**, the reflection returns while the voltage is still changing. It blends in, and there is little to see.
- **With a steep edge**, the change is over before the reflection returns. You see it as a swing.

The important point is that **the steepness of the edge and the length of the wire decide this, not the clock rate**. Go from 10 MHz down to 100 kHz, and each edge is as steep as before, so it rings as before. Today's microcontrollers have outputs that rise in a few nanoseconds, and 20 to 30 cm of wire is enough.

**What it breaks**

A small swing that stays clear of the threshold does no harm. The trouble starts **when the swing crosses the threshold**.

[![Without a resistor, each edge puts extra pulses on the digital line](../signal/crossing.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/crossing.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/crossing.wireskein) ・ [One clock, enlarged](../signal/crossing-zoom.svg)

The upper line has no resistor, the lower one has 33 Ω. Both are sent the same 8 clocks, but the upper one counts 24. After each rise it falls so far back that it reads low for a moment, and after each fall it jumps up and reads high.

- **On a clock** (CLK of SPI and the like) there are bits too many, and everything after them is shifted. This is the worst place.
- **On CS, reset or an interrupt**, a transfer is cut short or the part resets.
- **On a data line** it does no harm if the line has settled by the time it is read.

**How to recognize it**

- The thin lines are **always at the same distance from an edge**.
- There are none where the line is at rest.
- The pulses are only some 10 to 20 ns wide, so a slow logic analyzer may miss them. If the waveform is clean and only the part misreads it, capture faster or use an oscilloscope.

**The cure**

1. **Put 22 to 47 Ω in series, right at the sender** (a damping resistor). It absorbs the returning wave and keeps it from bouncing again. At the receiver it does little.
2. **Shorten the wire.**
3. **Run a ground wire right next to the signal.** A single ground far away makes it worse.
4. **Make the output weaker** in the microcontroller's settings: `gpio_set_drive_capability` on an ESP32, `OSPEEDR` on an STM32. The edges get gentler.

- The sample: [SPI: the clock rings on a long wire](../spi-ringing/)

## A button bounces

[![One press goes back to high many times within about 3 ms](../button-bounce/zoom.svg)](../button-bounce/)

**Why it happens**

In a button or a switch, two pieces of metal hit each other to make contact. Like a ball dropped on the floor, they bounce a few times, open and close. This is **bounce** (or chatter). To you it is one press. A microcontroller is fast enough to see every one.

It looks a little like ringing, but it is something else:

| | Ringing | Bounce |
|---|---|---|
| Cause | Reflection on the wire (electrical) | Contacts that bounce (mechanical) |
| How long | Tens to hundreds of ns | 1 to 20 ms, over ten thousand times longer |
| Shape | A swing that gets smaller | All the way from high to low and back |

**The cure**

- **Wait in software.** When you see a change, wait 10 to 20 ms and read again. Nobody notices the delay.
- **Smooth it with a capacitor.** A 10 kΩ pull-up and 0.1 µF smooth it over about 1 ms. The line then passes the threshold slowly, so use a Schmitt-trigger input.

- The samples: [A push button: one press counts as many](../button-bounce/), [A rotary encoder: it miscounts or goes backwards](../rotary-encoder/)

## The voltage is too low

[![A 3.3 V signal reaches a 3.3 V input, but not one that needs 3.5 V](../signal/level-short.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-short.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-short.wireskein)

This is the output of a 3.3 V microcontroller, and how three inputs read it. The voltage is on top, with each input's threshold as a dashed line.

| Line in the picture | Needed for a high | The 3.3 V signal |
|---|---|---|
| `3.3V INPUT`: 3.3 V logic | 2.0 V | Gets there, with a margin of 1.3 V |
| `WS2812B: 3.5V`: an LED on 5 V that asks for 0.7 × its supply | 3.5 V | **Does not get there. The line stays low** |
| `WS2812B V5: 2.7V`: a later version of the same LED | 2.7 V | Gets there, with a margin of 0.6 V |

**It is the same signal each time.** Its shape and its widths are perfect. Only the receiver differs.

**Why it happens**

Many parts have a threshold that is **a share of their own supply**. For 0.7 times the supply:

- On 3.3 V: 3.3 × 0.7 = 2.3 V or more is high. A 3.3 V signal is enough
- On 5 V: 5 × 0.7 = **3.5 V or more** is high. A 3.3 V signal is 0.2 V short, even at its best

So the same part stops hearing a 3.3 V signal **just because its supply is 5 V**.

### The usual case is a WS2812B strip

An ESP32 or a Raspberry Pi (3.3 V both) lights a WS2812B strip ("NeoPixel") on 5 V. If the strip's data sheet asks for 3.5 V, connecting them directly is **outside the specification**.

The awkward part is that **it may work**. The 3.5 V is a promise: every single one of these LEDs reads high from there. Most switch at a lower voltage. So it lights up on the desk, and flickers when:

- you make the LEDs brighter (more current moves the ground and the supply),
- you change the power supply: at 5.2 V it asks for 3.64 V,
- it gets hot or cold,
- you use a strip from another batch.

[![A 1 comes out as a 0](../led-level/zoom.svg)](../led-level/)

`DIN` is the signal sent. `DOUT` is what the first LED understood and sent on. The signal is about 3.3 V, just at the limit, and the second long pulse (a 1) is read as a short one (a 0).

### One name, several thresholds

**The threshold changes with the part number and the revision.** The WS2812B is a good example. On 5 V, the maker's own data sheets say:

| Data sheet | Needed for a high | A 3.3 V signal |
|---|---|---|
| WS2812B, the older one | 0.7 × supply = 3.5 V | Too low |
| WS2812B-V5, with the changes up to April 2018 | 0.63 × supply = 3.15 V | A margin of only 0.15 V |
| WS2812B V5, with the change of August 2018 | 2.7 V | Enough, with a margin of 0.6 V |

The number changed between two revisions of the data sheet of the same "V5". The data sheet also says that no version number is attached to the part number. If a strip is sold just as "WS2812B", **you cannot tell which it is**. There are many compatible parts as well.

- Read the data sheet that matches **the part number to its last letter**. Old copies stay on the web for years, so check the date of the revision too.
- If you cannot find out, design for **the strictest number** (3.5 V here), and any of them will work.
- "It worked without a level shifter last time" or "the project on the web had none" promises nothing for the next one.

It is the same with other parts. 74HC245 and 74HC**T**245 differ by one letter, and on 5 V one needs 3.5 V and the other 2.0 V.

### How to recognize it

- **The waveform alone does not tell.** On a logic analyzer, every 3.3 V signal looks clean.
- Compare two numbers: **the voltage of the signal's high** (with an oscilloscope, or a multimeter if the line rests high) and **V<sub>IH</sub> of the receiving part** (from its data sheet).
- Suspect it when every byte you send is right but the other side does not react, or gets it wrong now and then.

### The cure

| What to do | Where it fits |
|---|---|
| **Pass the signal through a 74AHCT125 or 74HCT245 on 5 V.** Its input takes 2.0 V as high, its output gives 5 V | Fast signals in one direction: WS2812B, 5 V displays. The safest way |
| A two-way level-shifter module with MOSFETs (BSS138 and the like) | Slow buses with pull-ups, such as I2C. Its rise is slow, so it does not suit a WS2812B |
| Run the receiver on 3.3 V | The simplest, if the part works at 3.3 V |
| Supply the first LED through a silicon diode | A quick fix for a WS2812B. Its supply drops to about 4.3 V, and what it needs to 3.0 V |

A 74**HC** or 74**AHC** part (without the T) on 5 V does not help, because its own input needs 3.5 V.

- The samples: [RGB LED: a 3.3 V signal into a 5 V strip](../led-level/), [UART: the voltage is too low for the input](../uart-low-voltage/)

## The voltage is too high

[![Wired directly to a 5 V output, a 3.3 V pin goes above its limit of 3.6 V](../signal/level-over.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-over.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/level-over.wireskein)

Now the other way round: a 5 V output wired to a part that runs on 3.3 V. The dashed line is 3.6 V, the most that may be put on a pin of this part. The digital lines below are high **while the voltage is above that limit**.

| Line in the picture | Voltage | |
|---|---|---|
| `5V OUTPUT`: the output with nothing on it | 5.0 V | |
| `3.3V PIN`: wired directly to a pin of the 3.3 V part | 4.1 V | **Above the limit of 3.6 V at each high** |
| `WITH 1k + 2k`: divided by two resistors first | 3.3 V | Stays below it |

A voltage that is too low only fails to work. **One that is too high destroys parts.**

**Why it destroys them**

A data sheet has a table of **absolute maximum ratings**: voltages that must not be exceeded even for a moment. For an input pin it often says "supply + 0.3 V" or "supply + 0.5 V", which is 3.6 V or 3.8 V on a 3.3 V supply.

Inside, an ordinary pin has a **protection diode** against static electricity, from the pin to the supply. A diode lets current through one way only. This one opens when the pin is about 0.6 V above the supply, and current flows from the pin into the part's supply. That is why `3.3V PIN` stops at 4.1 V in the picture and does not reach 5 V. **It does not stop there because it is safe. It stops because current keeps flowing**, about 22 mA in this example.

The diode is there to lead away a brief spark, not to carry current all the time. If it has to, this can happen:

1. **The pin dies.** The diode or the input burns out, and that pin stays high or low for good.
2. **The whole part dies.** The current can trigger a large one from supply to ground (**latch-up**). The part suddenly gets hot, and it does not stop until you cut the power. If you are late, it burns.
3. **It ages.** Nothing happens at once, and days or months later it fails for no visible reason.
4. **The 3.3 V supply is pushed up.** The current raises the 3.3 V line, and other parts on it go above their limits too.

**"I connected it and it worked" does not prove that it is safe.** The waveform looks like a clean high and low, too.

**Usual ways to get there**

- An output of a 5 V Arduino Uno goes to an ESP32, a Raspberry Pi or a 3.3 V sensor
- ECHO of an HC-SR04 ultrasonic sensor (5 V) goes to a 3.3 V microcontroller
- TX of a 5 V USB serial adapter goes to RX of a 3.3 V microcontroller
- An I2C module has its pull-ups connected to 5 V, which puts 5 V on the 3.3 V parts as well

**Even higher, or lower**

- **12 V or 24 V** by mistake usually destroys a pin at once. Take signals from cars and machines through an optocoupler or a part made for it.
- **RS-232** (the serial port of old computers) uses +3 to +15 V and −3 to −15 V. It is "serial" like a microcontroller's UART, but a direct connection destroys the pin. Use a converter such as a MAX3232.
- **A negative voltage** is just as bad. At 0.3 V below ground you are at the limit, and beyond it the diode on the ground side opens.
- **Motors, relays and solenoids** give many times their supply voltage at the moment they are switched off. Always put a reversed diode across the coil.
- **A signal into a part without power** is wrong as well. Its supply is 0 V, so the limit is 0.3 V, and a 3.3 V signal is far above it. Current flows through the protection diode into the part's supply. If a board that is switched off seems half alive, this is why.

### Some pins do accept 5 V

Even on a part that runs on 3.3 V, a pin that is called **5 V tolerant** may be connected directly to 5 V. It has no protection diode to the supply and is protected in another way, so no current flows in.

This is an exception, and **it depends on the part and on the pin**. Some examples, from their data sheets:

| Part (on 3.3 V) | May you connect 5 V? |
|---|---|
| ESP32 | No, to no pin. The limit is 3.6 V |
| STM32F103C8 | Only to pins with `FT` in the pin table (PB6, PB7, PA9, PA10 and others). PA0 and PB0, for two, do not have it |
| RP2040 (Raspberry Pi Pico) | No. The limit is 3.8 V. Its pins are of a type called `FT`, but that does not mean 5 V tolerant |
| RP2350 (Raspberry Pi Pico 2) | Only to `FT` pins: up to 5.5 V with power, and 3.63 V without |

**Where to look in the data sheet:**

1. Search the PDF for `tolerant`. If it is not there, the answer is usually no.
2. In the pin table (Pin definitions, Pin descriptions), look for a mark such as `FT` at **the very pin you use**.
3. Read what the mark means in the notes below the table. As the RP2040 and the RP2350 show, the same `FT` can mean different things.
4. In the table **Absolute Maximum Ratings**, find the Max of Input voltage for that kind of pin. If it is above 5 V, you may connect it.
5. Read the notes to that row. Conditions such as "only with power" or "with the internal pull-up switched off" are there.

A pin that accepts 5 V **still puts out 3.3 V**. In the direction towards the 5 V part, [the voltage is too low](#the-voltage-is-too-low) as before.

### How to recognize and cure it

**How to recognize it**

- Measure the voltage. On a logic analyzer, 3.3 V and 5 V look the same.
- Best of all, **measure before you connect**. Measure the high of the output with a multimeter and compare it with the receiver's limit.
- If the voltage drops as soon as you connect the pin, and stops at 0.6 to 0.8 V above the supply, current is flowing through the protection diode. Disconnect it at once.
- **Your logic analyzer has a limit too.** Look in its manual before you connect 5 V.

**The cure**

| What to do | Where it fits |
|---|---|
| **Divide it with two resistors**: 1 kΩ from the signal to the pin, 2 kΩ from the pin to ground. 5 × 2 ÷ (1 + 2) = 3.3 V | Signals in one direction: UART, ECHO, buttons. The easiest way. Above a few MHz, use smaller resistors or a chip |
| A 3.3 V part that accepts 5 V on its inputs (74LVC245, 74LVC1G17) | Fast signals in one direction, such as SPI |
| A two-way level-shifter module with MOSFETs | I2C |
| A pin that accepts 5 V | Where the data sheet confirms it ([see above](#some-pins-do-accept-5-v)). It needs no extra parts, but keep to the conditions |

A single resistor in series lowers the current, but the pin is still above its limit. Do not rely on it unless the data sheet says how much current the pin may take.

## The low does not get low

[![The smaller the pull-up, the higher the low](../signal/too-strong.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/too-strong.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/too-strong.wireskein)

The low of an I2C line rises further above 0 V towards the right. Only the pull-up resistor changes. `I2C INPUT` below it is the line as an I2C part takes it. **From 220 Ω on, no low is read at all.**

**Why it happens**

To make a low, a transistor in the part connects the line to ground. That transistor has a resistance of its own (about 130 Ω here). It is a tug of war: **the pull-up pulls the line to the supply**, and **the transistor pulls it to ground**.

A 4.7 kΩ pull-up is by far the weaker side, and the line goes down to almost 0 V. The smaller the pull-up, the harder it pulls, and the low rises.

| Pull-up | Voltage of the low | Result |
|---|---|---|
| 4.7 kΩ | 0.09 V | Fine |
| 1 kΩ | 0.38 V | Just under the I2C standard's limit (0.4 V) |
| 470 Ω | 0.72 V | Outside the standard. It may be read, with a margin of less than 0.3 V |
| 220 Ω | 1.2 V | Above what reads as low (about 1.0 V): not read |
| 100 Ω | 1.9 V | Nearer to a high |

Few people fit 220 Ω on purpose, but **many modules that each have a pull-up** come to the same thing, because the resistors are in parallel. Ten with 4.7 kΩ make 470 Ω.

**The cure**: remove pull-ups from modules that do not need them, until the whole bus has about 2.2 to 4.7 kΩ.

### Two outputs against each other

[![With TX wired to TX, the low stops at 1.3 V](../uart-tx-tx/picture.svg)](../uart-tx-tx/)

The other side of the tug of war may be **another output** instead of a resistor. If one puts out low and the other high, the line stops halfway. In the picture, two TX pins of a UART are wired together, and the low only gets down to 1.26 V. WireSkein reads the text, but `3.3V INPUT` at the bottom, which needs 0.8 V or less for a low, **stays high all the time**.

This does more than spoil the signal. **It harms the parts**, because current flows from the supply through both outputs to ground, almost a short circuit. Here it is about 50 mA, more than most pins are made for.

**How to recognize it**

- Look at the voltage of the low. A good one is 0.4 V or less.
- If every low is equally high, the pull-up is too small, or the other output is high all the time.
- If only **some** are, two outputs fight at those times: two SPI parts are selected at once, or an I2C pin is driven as an ordinary (push-pull) output.

**The cure**

- On a UART, connect TX to the other side's RX, and RX to its TX.
- While you try out the wiring, put 1 kΩ in series with the outputs. A mistake then draws 3.3 mA and destroys nothing.

- The sample: [UART: TX wired to TX](../uart-tx-tx/)

## Nothing drives the line

[![The voltage of a pin that is let go drifts around the middle](../signal/floating.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/floating.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/signal/floating.wireskein)

At `let go` the pin stops being an output. After that, nothing sets the voltage of the line. It is **floating**.

**Why it happens**

A microcontroller's input takes almost no current. An input with nothing on it is a very small bucket with no way in or out.

- **At first the old voltage stays**, because the charge cannot leave. You may read back the value you last put out.
- **Then very little charge moves it a lot.** The wiring in the house (50 or 60 Hz), a wire nearby, or the static electricity of a hand are all enough.

When the voltage wanders across the threshold, the digital line shows highs and lows without any meaning.

**How to recognize it**

- **It changes when you touch it or bring a hand near, and it works while you measure it.** A probe is enough to give the charge a way out.
- The changes repeat every 20 ms (50 Hz) or 16.7 ms (60 Hz). WireSkein frames such a stretch of a recorded voltage: *Floating? Moves at 50 Hz*.
- The result differs from board to board and from day to day.

**The cure**

- Give an input that is in use **a pull-up or a pull-down resistor**. For buttons and switches the microcontroller's own (`INPUT_PULLUP`) will do. An example: [A push button: pressed though nobody touches it](../button-floating/README.md).
- Look for a wire that has come out or a bad solder joint. A line that only seems to be connected floats too.
- Make unused pins outputs, or turn on their internal pull-ups. An input left at a middle voltage draws extra current.

## The ground moves or is missing

**Why it happens**

A voltage is always **the difference between two points**. "A 3.3 V signal" means 3.3 V above the sender's ground. The receiver measures it from **its own ground**. If the two grounds are not at the same height, the two parts see different voltages on the same wire.

A ground wire has a little resistance. When the large current of a motor or of LEDs flows through it, its ends are no longer at the same height. If thin jumper wires and connectors add up to 0.2 Ω and 2 A flow through them, that is 0.2 × 2 = 0.4 V. With a margin of 0.3 V, this alone makes the signal fail.

**With no ground wire at all** it gets worse. The current has no way back, so the voltage between the two boards is not defined. It may not work at all, or it may work now and then, with a signal wire as the way back.

**How to recognize it**

- **Many lines move together in the same way.** One line alone points to a neighbour or to ringing. All of them at once point to the ground or the supply.
- It fails **when a large current flows**: a motor starts, a relay switches, a radio transmits.
- Measure between the grounds of the two boards with a multimeter. If it is not 0 V, there is your cause.
- If the analyzer's own ground wire has come off, there are thin lines on every channel too. Check this first.

**The cure**

1. **Always connect the grounds of the two boards with a thick, short wire**, even if each has its own supply. (Circuits that are isolated on purpose, or connected directly to the mains, are another matter.)
2. **Keep the way back of large currents apart from the ground of the signals.** Take each back to the power supply by its own wire.
3. Put a **0.1 µF capacitor** right between supply and ground of each part, and 10 to 1000 µF as well for those that need much current. They give a sudden current from close by, so supply and ground move less.

## The circuit, or the analyzer?

An odd waveform does not always mean a bad circuit. The way you measure may cause it. Check this before you start to repair.

- **Thin lines on many channels at once**: suspect the analyzer's ground. Connect it by a short wire to a ground near the signals, and capture again ([good and bad ways to connect](../connecting/README.md)).
- **Pulses of one sample**: they may really be thinner still, and there are probably others that were missed. Capture faster ([what the rate changes](../sampling-speed/README.md)).
- **The fault changes when you connect it**: the analyzer's wire and input add about 10 pF. That may slow a rise, or calm a swing so that the fault seems cured.
- **The bus may not mind**: the inputs of 400 kHz I2C parts have to ignore pulses up to 50 ns. The clock input of an SPI part ignores almost none. The same thin line means nothing on I2C and is fatal on SPI.

The reverse is true too: **what reads well here may still fail in the circuit**. WireSkein leaves out pulses that are too short for the bus and picks a threshold to suit the signal, so that it can tell what was meant even from a damaged one. Do not rely on the text alone. Look at the line and at its voltage.
