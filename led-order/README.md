# RGB LED: red and green are swapped

[All samples](../README.md) ・ [日本語](README.ja.md)

[![RGB LED: red and green are swapped](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-order/led-order.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/led-order/led-order.wireskein) ・ [led-order.wireskein](led-order.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

A strip of addressable LEDs (WS2812B, "NeoPixel") lights up, but red comes out green and green comes out red. Blue and white are right. The program sends four LEDs: red, green, blue and a dim white.

## First: how the signal of these LEDs works

A strip such as WS2812B **gets the colours of all its LEDs over one wire**, passed on from one LED to the next.

- Each bit is one pulse. **A short high is a 0, a long high is a 1.** The line goes high once for either.
- Eight bits are the brightness of one colour (`00` to `FF`). Each LED takes three bytes, one for each colour.
- The first LED uses the first three bytes and sends the rest on to the second, which does the same. The order alone decides who gets what; no LED needs a number.
- When the line stays low for a while, the message is over, and the next one starts at the first LED again.

## What to look at

Each LED takes three bytes. The order is the chip's own, and a WS2812B wants **green first**, then red, then blue:

| Meant | On the wire | The LED takes it as | It lights |
|---|---|---|---|
| red | `FF 00 00` | green FF, red 00, blue 00 | **green** |
| green | `00 FF 00` | green 00, red FF, blue 00 | **red** |
| blue | `00 00 FF` | green 00, red 00, blue FF | blue |
| white | `40 40 40` | 40 each | white |

- The first box should say `00 FF 00` for red. It says `FF 00 00`: the program sent red, green, blue.
- The signal itself is good. **A bit is one pulse**: a short high (0.4 µs) is a 0, a long one (0.8 µs) a 1, every 1.25 µs. The first byte of the first LED, all ones, turning to zeros:

[![The end of the first byte](zoom.svg)](zoom.svg)

- After the last LED the line stays low. That pause (0.3 ms here) tells the LEDs to show what they have taken.

## Usual causes and what to do

- Set the order in the library: `NEO_GRB` (Adafruit NeoPixel), `GRB` (FastLED), `color_order` in many others. WS2812B and SK6812 take green, red, blue; WS2811 mostly red, green, blue. There are strips with other orders, so test with one colour at a time.
- **The first LED is right and every following one is off by a colour**: the strip is an RGBW one (SK6812 RGBW) and takes *four* bytes an LED.
- The colours flicker or change by themselves although the bytes here are right: the voltage. See [A 3.3 V signal into a 5 V strip](../led-level/README.md).
- Only the first LEDs change, or the picture seems to run along the strip: a pause between the bytes, long enough to be taken for the end. Interrupts are the usual reason; see [the data stops in the middle](../led-pause/README.md).
