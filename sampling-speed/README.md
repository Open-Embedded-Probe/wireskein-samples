# Sample rate: one signal, recorded at different speeds

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [Choosing an instrument](../choosing/README.md)

[![A 4 MHz clock, and the same clock recorded at 5 to 100 MS/s](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/sampling-speed.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/sampling-speed.wireskein) ・ [sampling-speed.wireskein](sampling-speed.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The top line is the real signal. The five below are the same signal recorded at different rates. They share one time scale, so you can compare them straight down.

The short answer: record at **5 to 10 times the signal you want to see**. This page shows why.

## First: what happens between two measurements is lost

Neither a logic analyzer nor an oscilloscope watches a line all the time. It measures at regular intervals and joins the dots. How often it measures is the **sample rate**, in MS/s. At 1 MS/s it measures a million times a second, once every 1 µs.

Whatever happens between two dots is not recorded. On a logic analyzer, even the time of an edge (where high and low change) is not the real one. It is **the time of the first measurement after the change**. The coarser the interval, the further off the edge is.

## What to look at: a clock at five rates

The signal is a 4 MHz clock. One cycle takes 0.25 µs, and there are 16 of them.

| Rate | Times the clock | What you see |
|---|---|---|
| 5 MS/s | 1.25 | Only **5** pulses: a slower clock that does not exist |
| 10 MS/s | 2.5 | All 16, but some twice as wide as others; about to lose one |
| 20 MS/s | **5** | All 16, of nearly even width; the data can be read |
| 40 MS/s | **10** | Highs and lows as long as they really are |
| 100 MS/s | 25 | Hardly different from 40 MS/s |

- **Up to 2.5 times is dangerous.** Seen by itself, the 5 MS/s line looks like a slow clock that works. The waveform alone does not tell you that the rate is too low.
- **5 times** is the least. Each high or low is measured two or three times. If they differ a little in length, none is lost.
- **10 times** is comfortable. Each high and low is measured five times, and you can measure times as well.
- Going faster gains almost nothing if you only want to count clocks and read the data. There is just more of it.

WireSkein works the same way. It reads an SPI bus recorded at 5 times its clock, and warns that the rate is low. At 10 times there is no warning.

## The signal you want to see may not be the bus

[![Spikes of 30 ns on a 100 kHz signal, recorded at 1, 10 and 50 MS/s](spike-speed.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/spike-speed.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/spike-speed.wireskein) ・ [spike-speed.wireskein](spike-speed.wireskein)

This is a slow signal of 100 kHz, with three spikes (thin pulses of noise) on it, each 30 ns wide.

- **1 MS/s** is 10 times the signal, and the signal itself is recorded correctly. But **not one spike** shows.
- **10 MS/s** is 100 times the signal. Still only **one of the three** shows. Which one is a matter of luck: record again, and it may be another.
- **50 MS/s** measures every 20 ns, so a spike of 30 ns **always shows**.

If you are hunting for spikes, the signal you want to see is not the 100 kHz bus. It is the 30 ns spike.

[![The first spike, zoomed in](spike-zoom.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/spike-speed.wireskein)

This is the first spike, zoomed in. It shows at 50 MS/s, but looks 20 ns wide. Seeing a pulse and measuring its width are two different things. For the width, measure at least five times within those 30 ns: 170 MS/s or more.

## To see the shape of the voltage, you need more

[![A ringing edge at 500, 100, 50 and 20 MS/s](shape-speed.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/shape-speed.wireskein)

[Open it in the browser](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/sampling-speed/shape-speed.wireskein) ・ [shape-speed.wireskein](shape-speed.wireskein)

Here the voltage itself is measured, as an oscilloscope does it. A long wire makes the line swing at 25 MHz after each edge (ringing).

- **500 MS/s** (20 times the swing): the swing is a smooth curve.
- **100 MS/s** (4 times): you can tell that it swings, but it has corners, and the peaks are not the right height.
- **50 MS/s** (2 times): a zigzag. Measured at other moments, the swing could look much smaller.
- **20 MS/s** (less than once): the swing **is gone**. It looks like another signal, one that merely rises slowly.

To see a shape, use **10 times the swing or more**. An oscilloscope also has a **bandwidth**, the highest frequency it can show (50 MHz, 100 MHz and so on). A faster swing looks too small, whatever the sample rate.

## Working out the rate you need

It depends on what you want to see.

- **A signal with a clock** (SPI, I2C, I2S): 5 to 10 times the frequency of the clock.
- **A signal without a clock** (UART, CAN, RGB LEDs): 5 to 10 measurements within one bit.
- **Noise or a thin pulse**: to see that it is there, an interval shorter than the pulse. To measure its width, 5 to 10 measurements within it.

| Signal | Based on | Least (5 times) | Better (10 times) |
|---|---|---|---|
| UART, 115200 bps | one bit, 8.7 µs | 0.6 MS/s | 1.2 MS/s |
| UART, 921600 bps | one bit, 1.1 µs | 5 MS/s | 10 MS/s |
| CAN, 500 kbps | one bit, 2 µs | 2.5 MS/s | 5 MS/s |
| RGB LEDs (WS2812B) | the short high, 0.35 µs (*) | 15 MS/s | 30 MS/s |
| I2C, 100 kHz | the clock, 100 kHz | 0.5 MS/s | 1 MS/s |
| I2C, 400 kHz | a high of about 0.6 µs (*) | 8 MS/s | 16 MS/s |
| SPI, 1 MHz | the clock, 1 MHz | 5 MS/s | 10 MS/s |
| SPI, 8 MHz | the clock, 8 MHz | 40 MS/s | 80 MS/s |
| SPI, 20 MHz | the clock, 20 MHz | 100 MS/s | 200 MS/s |
| The width of a 50 ns spike | its width, 50 ns | 100 MS/s | 200 MS/s |

(*) These are high for less than half of a cycle. The rates suit the short part, and are higher than the frequency alone would give.

If you cannot choose exactly that rate, take the next one up.

There is a simple check. **Double the rate and record again.** If the shape, or the number of pulses, changes, the first rate was too low.

## Faster is not always better

Twice the rate is twice the data.

- An instrument that records into its own memory records for half the time.
- One that sends the data to the computer as it goes runs out of USB. With fewer lines, the same instrument can go faster.

How many lines, how fast, and for how long: that depends on the instrument. See [choosing an instrument](../choosing/README.md).

## Where to go next

- **What a recording that is too slow looks like as a fault**: [the signal looks like something else](../slow-sampling/README.md), with a bus that cannot be read.
- **The same with the CSV of an oscilloscope**: [open a saved CSV and read what is in it](../scope-csv/README.md).
- **Where a spike you found comes from**: [which noise is it?](../noise/README.md)

In these three recordings one voltage was calculated, and the lines below it are that voltage measured again at fixed intervals. In the first two they keep only high or low, as a logic analyzer does.
