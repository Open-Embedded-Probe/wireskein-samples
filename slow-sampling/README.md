# Recorded too slowly: the signal looks like something else

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [Sample rate](../sampling-speed/README.md)

[![Recorded too slowly: the pulses of the clock are all of different widths](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/slow-sampling.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/slow-sampling.wireskein) ・ [slow-sampling.wireskein](slow-sampling.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

You record an SPI bus with a logic analyzer. The pulses of the clock (CLK) are all of different widths, and no bus is found. It looks like bad wiring, but **the circuit is fine**. It was only measured too seldom.

## First: a waveform is dots joined together

Neither a logic analyzer nor an oscilloscope watches a line all the time. It measures the voltage at regular intervals and joins the dots. How often it measures in a second is the **sample rate**, in S/s (samples per second). At 1 MS/s it measures a million times a second, once every 1 µs.

**What happens between two dots is not recorded.** A pulse that goes high and comes back low in between is as if it never happened.

## What to look at: one signal, recorded at three rates

All three show the same exchange, reading the identity of a flash memory. The clock runs at 4 MHz, so one cycle takes 0.25 µs.

### 5 MS/s: 1.25 measurements a cycle

This is the picture at the top. During the first command there are really 32 clock pulses. This recording shows **9**.

- It measures every 0.2 µs. Many of the highs and lows, 0.125 µs each, fall in between.
- Only what happened to be measured is joined up, so you see **a clock that is slower than the real one, with uneven pulses**. A waveform like this, which does not really exist, is called an **alias**.
- MOSI and MISO are the wrong shape as well. The data cannot be read from this.

### 10 MS/s: 2.5 measurements a cycle

[![10 MS/s: as many clock pulses as there are, but of uneven widths](just-enough.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/just-enough.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/just-enough.wireskein) ・ [just-enough.wireskein](just-enough.wireskein)

All 32 clock pulses are there, and the data is read. But each high or low is measured only once or twice, so the widths are uneven, and **there is no margin at all**. If the clock's highs and lows differed a little in length, some pulse would be lost. WireSkein reads a recording like this, but warns `CLK too fast for 10 MS/s` and says what rate you need.

### 50 MS/s: 12.5 measurements a cycle

[![50 MS/s: clock pulses of even width](fast-enough.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/fast-enough.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/slow-sampling/fast-enough.wireskein) ・ [fast-enough.wireskein](fast-enough.wireskein)

The widths are even, and close to what they really are. You can also see at which point of the clock the data changes.

## How fast is fast enough?

Record at **5 to 10 times the signal you want to see**. 5 times is the least, 10 times is comfortable. For a signal without a clock, measure 5 to 10 times within one bit.

| Signal | Least (5 times) | Better (10 times) |
|---|---|---|
| UART, 115200 bps | 0.6 MS/s | 1.2 MS/s |
| I2C, 100 kHz | 0.5 MS/s | 1 MS/s |
| I2C, 400 kHz (faster, as its highs are short) | 8 MS/s | 16 MS/s |
| SPI, 1 MHz | 5 MS/s | 10 MS/s |
| SPI, 8 MHz | 40 MS/s | 80 MS/s |
| CAN, 500 kbps | 2.5 MS/s | 5 MS/s |
| RGB LEDs (WS2812B; faster, as its highs are short) | 15 MS/s | 30 MS/s |

[Sample rate: one signal, recorded at different speeds](../sampling-speed/README.md) shows one clock at five rates, from 1.25 to 25 times, one below the other.

This is enough to read the data. To look for thin noise, or at the time between data and clock, go faster.

## Why not always the fastest?

The faster you record, the more data there is.

- An instrument that records into its own memory **records for a shorter time**: ten times the rate, a tenth of the time.
- One that sends the data to the computer as it goes may not keep up, and stops halfway.

To record for longer, lower the rate to suit the signal you want to see. For the lines of a slow sensor, 1 MS/s is plenty. Leaving out channels you do not need lets some instruments go faster. [Choosing an instrument](../choosing/README.md) explains how they differ.

## How to tell that it is too slow

- **Double the rate and record again.** If the shape, or the number of clock pulses, changes, the first recording was too slow. If it does not, the rate is fine. This is the surest way.
- **Only two or three widths ever occur.** Zoom in, and every pulse is one, two or three times the measuring interval wide.
- **See what WireSkein says.** For a line it cannot read, it says `too fast for the sampling rate`. If it can read the bus but the margin is small, it warns you.

Oscilloscopes have one more trap: when the screen shows a longer time, the sample rate goes down by itself. Check the rate shown in a corner of the screen.

## What looks similar

- **Recorded faster, the widths are still uneven**: they really are. A microcontroller that is interrupted halfway leaves a gap in its clock. SPI and I2C do not mind.
- **Recorded faster, new thin pulses appear**: these may be noise. See [which noise is it?](../noise/README.md).
