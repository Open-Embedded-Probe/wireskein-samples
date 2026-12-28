# Thin lines and odd shapes: which noise is it?

[All samples](../README.md) ・ [日本語](README.ja.md)

Noise is cured at its cause, and the cause shows in the shape. Look first at **where the thin lines are**: a logic capture is enough for that. The voltage, if you have it, then settles it. Why each of these happens is in [what a signal is](../signal/).

| Where the thin lines are | What it is |
|---|---|
| Anywhere, also where the line should be at rest | [A neighbouring wire leaks in](#a-neighbouring-wire-leaks-in) |
| Right after a steep edge, always as far from it | [The edge rings](#the-edge-rings) |
| In the middle of a slow edge | [The line passes the threshold slowly](#the-line-passes-the-threshold-slowly) |
| None, but the highs are shorter than they should be | [The rise is too slow](#the-rise-is-too-slow) |
| None, and the line is flat | [The voltage does not reach the threshold](#the-voltage-does-not-reach-the-threshold) |

## A neighbouring wire leaks in

[![A spike on a clock that is high](../i2c-spikes/zoom.svg)](../i2c-spikes/)

- **The shape**: a sudden jump and a quick return, with no relation to the bus's own clock. It has one to the neighbour's: capture that wire too, and each spike lies on one of its edges.
- **The cure**: move the two wires apart, or put a ground wire between them.
- The sample: [I2C: spikes from a neighbouring wire](../i2c-spikes/).

## The edge rings

[![A clock that swings after each edge](../spi-ringing/zoom.svg)](../spi-ringing/)

- **The shape**: the voltage overshoots, then swings around its level, less each time. Only the first swings cross the threshold, so the thin line is always at the same place after the edge.
- **The cure**: 22 to 47 Ω in series at the sender's end, a shorter wire, a ground wire next to it. A slower clock does not help.
- The sample: [SPI: the clock rings on a long wire](../spi-ringing/).

## The line passes the threshold slowly

[![A slow rise that crosses the threshold several times](../i2c-bouncing-edges/zoom.svg)](../i2c-bouncing-edges/)

- **The shape**: one to three very thin pulses at a rise, none at a fall (a bus with pull-ups falls fast). A little noise is enough while the line is near the threshold.
- **The cure**: a faster rise, so a smaller pull-up. Often only the analyzer sees these pulses and the bus works: then a slower capture is enough.
- The sample, from real hardware: [I2C: bouncing edges show clocks that are not there](../i2c-bouncing-edges/).

## The rise is too slow

[![Rises like a shark's fin](../i2c-weak-pullup/picture.svg)](../i2c-weak-pullup/)

- **The shape**: the voltage rises in a curve and is pulled down again before it is at the top. On a logic analyzer the line looks clean. Only its highs are too short.
- **The cure**: a smaller pull-up (4.7 kΩ, or 2.2 kΩ at 400 kHz), fewer devices, a shorter wire, or a slower clock.
- The sample: [I2C: the pull-up is too weak](../i2c-weak-pullup/).

## The voltage does not reach the threshold

[![A good signal of 1.8 V](../uart-low-voltage/picture.svg)](../uart-low-voltage/)

- **The shape**: a good signal, but its high is too low for the input. A logic analyzer shows a flat line, as if nothing were sent.
- **The cure**: a level shifter between parts of different supplies; for the analyzer, a lower threshold.
- The sample: [UART: the voltage is too low for the input](../uart-low-voltage/). And [RGB LED: a 3.3 V signal into a 5 V strip](../led-level/), where the input is an LED.
- When it is **the low that stops halfway**, two outputs drive the same line: [UART: TX wired to TX](../uart-tx-tx/).

## Is it the bus, or the analyzer?

- **Thin lines on several channels at the same moment** point to the analyzer's ground. Connect its ground next to the signals, with a short lead, and capture again.
- **A pulse of a single sample** may be thinner than it looks, and others are missed altogether. Capture faster to see what is there.
- **Does the bus mind?** The inputs of 400 kHz I2C devices ignore up to 50 ns. An SPI clock input ignores next to nothing. So the same thin line can be harmless on the one and fatal on the other.
- WireSkein leaves out pulses too short for the bus when it reads, and still shows them on the line. **What it reads well may fail in the circuit**, so look at the line too.
