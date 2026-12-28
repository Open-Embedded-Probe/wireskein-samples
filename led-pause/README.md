# RGB LED: the data stops in the middle

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How the signal of RGB LEDs works](../led-order/#first-how-the-signal-of-these-leds-works)

[![RGB LED: the data stops in the middle](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-pause/led-pause.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-pause/led-pause.wireskein) ・ [led-pause.wireskein](led-pause.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

Four addressable LEDs (WS2812B, "NeoPixel") are sent red, green, blue and a dim white, over and over. The colours never change, yet now and then the first LED flashes blue and the second white. The third and the fourth are fine.

The recording holds three sendings. The first and the last are right; the picture shows the second.

## What to look at

- After two LEDs' worth of data the line stays low for 80 µs. The rest follows then.
- WireSkein finds the place by itself and frames it: `Paused 80 µs at LED 3`. The other sendings are 96 bits long, and this one is in two pieces of 48.
- Every byte sent is right. None is missing and none is extra.
- An LED takes a line that stays low for a while as the end of the data. What comes next goes to **the first LED again**.

| LED | Meant to be | Before the pause | After it |
|---|---|---|---|
| 1 | red | red | **blue**, meant for the third |
| 2 | green | green | **white**, meant for the fourth |
| 3 | blue | as it was | as it was |
| 4 | white | as it was | as it was |

The next sending puts the colours right, so all there is to see is a flash. With a moving pattern, the LEDs further down also lag one step behind.

## Usual causes and what to do

- **An interrupt.** The program sends bit by bit, and Wi-Fi, a timer or the serial port gets in between. Let DMA or a peripheral do the sending: the RMT of an ESP32, a PIO of an RP2040.
- An RMT that is refilled by an interrupt, a piece at a time, pauses too when the refill comes late. Use DMA, or a larger buffer.
- Turning interrupts off while sending works as well. It takes 30 µs per LED, so 9 ms for 300 of them, and in that time received data can be lost, clocks fall behind, and [a servo may twitch](../servo-twitch/).
- How long a pause counts as the end depends on the LED. The older WS2812B data sheets say 50 µs or more, some parts take 10 µs or so, and newer ones ask for 280 µs. That can be why **another strip cured it, or brought it on**.
- The wrong LEDs are all over the strip and the line never pauses: look at the voltage. [A 3.3 V signal into a 5 V strip](../led-level/README.md) is the usual case.

## To catch it on your own lines

Nobody knows when the next flicker comes. [Catching a fault that happens only now and then](../rare-fault/) explains two ways: a long recording, and waiting with a trigger.
